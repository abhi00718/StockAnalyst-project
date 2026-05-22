import yfinance as yf
import pandas as pd
import requests
from datetime import datetime, timedelta
import time
import json


class StockDataFetcher:
    def __init__(self, ticker):
        self.ticker = ticker.upper()
        self.end_date = datetime.now()
        self.start_date = self.end_date - timedelta(days=365)
        self.last_request_time = 0
        self.min_request_interval = 2
        self.is_indian_stock = self.ticker.endswith('.NS') or self.ticker.endswith('.BO')

    def _rate_limit(self):
        """Implement rate limiting between requests"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()

    def fetch_from_yfinance_direct(self):
        """Direct fetch from yfinance with proper headers"""
        try:
            self._rate_limit()
            print(f"   Attempting direct yfinance fetch...")

            # List of user agents to rotate
            user_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            ]

            headers = {
                'User-Agent': user_agents[0],
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }

            # Download using yfinance with retry
            try:
                stock = yf.Ticker(self.ticker)
                # Force download with specific parameters
                hist = stock.history(start=self.start_date, end=self.end_date, progress=False)

                if not hist.empty:
                    print(f"   ✓ Direct fetch successful")
                    return hist
            except Exception as e:
                print(f"   ⚠ Direct fetch attempt failed: {str(e)[:60]}")

            return None

        except Exception as e:
            print(f"   Error: {str(e)[:80]}")
            return None

    def fetch_from_alternative_source(self):
        """Fetch from alternative data source"""
        try:
            print(f"   Trying alternative data source...")

            # Try using pandas-datareader if installed
            try:
                from pandas_datareader import data as pdr

                df = pdr.get_data_yahoo(self.ticker, start=self.start_date, end=self.end_date)
                if not df.empty:
                    print(f"   ✓ Alternative source successful")
                    return df
            except:
                pass

            return None
        except Exception as e:
            print(f"   Alternative source error: {str(e)[:60]}")
            return None

    def fetch_stock_data(self, period="1y"):
        """Fetch historical stock price data with multiple retry logic"""
        try:
            print(f"   Fetching {self.ticker} price data...")

            # Try 1: Direct yfinance
            data = self.fetch_from_yfinance_direct()
            if data is not None and not data.empty:
                print(f"   ✓ Retrieved {len(data)} days of price data")
                return data

            # Try 2: Alternative source
            data = self.fetch_from_alternative_source()
            if data is not None and not data.empty:
                print(f"   ✓ Retrieved {len(data)} days of price data")
                return data

            # Try 3: Basic yfinance
            self._rate_limit()
            stock = yf.Ticker(self.ticker)
            data = stock.history(period=period)

            if not data.empty:
                print(f"   ✓ Retrieved {len(data)} days of price data")
                return data

            print(f"   ⚠ No price data found for {self.ticker}")
            return None

        except requests.exceptions.RequestException as e:
            if "429" in str(e) or "401" in str(e):
                print(f"   ⚠ Rate limited/Unauthorized. Waiting 5 seconds...")
                time.sleep(5)
                return self.fetch_stock_data(period)
            print(f"   ✗ Request error: {str(e)[:100]}")
            return None
        except Exception as e:
            print(f"   ✗ Error: {str(e)[:100]}")
            return None

    def fetch_financials(self):
        """Fetch fundamental financial data"""
        try:
            self._rate_limit()
            print(f"   Fetching {self.ticker} financial data...")

            stock = yf.Ticker(self.ticker)

            try:
                info = stock.info
            except:
                info = {}

            # Extract key metrics
            financials_data = {
                'market_cap': self._safe_get(info, 'marketCap'),
                'pe_ratio': self._safe_get(info, 'trailingPE'),
                'forward_pe': self._safe_get(info, 'forwardPE'),
                'dividend_yield': self._safe_get(info, 'dividendYield'),
                'revenue': self._safe_get(info, 'totalRevenue'),
                'net_income': self._safe_get(info, 'netIncomeToCommon'),
                'debt_to_equity': self._safe_get(info, 'debtToEquity'),
                'current_ratio': self._safe_get(info, 'currentRatio'),
                'roe': self._safe_get(info, 'returnOnEquity'),
                'roa': self._safe_get(info, 'returnOnAssets'),
                'eps': self._safe_get(info, 'trailingEps'),
                'beta': self._safe_get(info, 'beta'),
                '52_week_high': self._safe_get(info, 'fiftyTwoWeekHigh'),
                '52_week_low': self._safe_get(info, 'fiftyTwoWeekLow'),
                'current_price': self._safe_get(info, 'currentPrice') or self._safe_get(info, 'regularMarketPrice'),
                'country': self._safe_get(info, 'country'),
                'sector': self._safe_get(info, 'sector'),
                'industry': self._safe_get(info, 'industry'),
                'name': self._safe_get(info, 'longName'),
            }

            print(f"   ✓ Retrieved financial data")
            return financials_data

        except Exception as e:
            print(f"   ⚠ Some financial data unavailable: {str(e)[:60]}")
            return {}

    def _safe_get(self, dictionary, key):
        """Safely get value from dictionary"""
        try:
            value = dictionary.get(key, 'N/A')
            return value if value not in [None, 'N/A'] else 'N/A'
        except:
            return 'N/A'

    def fetch_news(self):
        """Fetch recent news about the stock"""
        try:
            self._rate_limit()
            print(f"   Fetching {self.ticker} news...")

            stock = yf.Ticker(self.ticker)
            news = []

            try:
                news_data = stock.news if hasattr(stock, 'news') else []
                if news_data:
                    for item in news_data[:10]:
                        news.append({
                            'title': item.get('title', ''),
                            'summary': item.get('summary', ''),
                            'link': item.get('link', ''),
                            'published': item.get('providerPublishTime', '')
                        })
            except:
                pass

            if news:
                print(f"   ✓ Retrieved {len(news)} news articles")
            else:
                print(f"   ⚠ No news found")
                news = [{'title': f'{self.ticker} - Analyzing based on price data',
                         'summary': 'Technical & Fundamental Analysis'}]

            return news

        except Exception as e:
            print(f"   ⚠ Could not fetch news: {str(e)[:60]}")
            return [{'title': 'No news data', 'summary': 'Analysis based on technical data'}]