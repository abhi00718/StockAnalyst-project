import pandas as pd
from dataFecher import StockDataFetcher
from FundamentalAnalyzer import FundamentalAnalyzer
from TechnicalAnalyzer import TechnicalAnalyzer
from SentimentAnalyzer import SentimentAnalyzer
from MarketAnalyzer import MarketAnalyzer
from Visualizer import StockVisualizer
import sys
import time


class StockAnalyzerApp:
    def __init__(self, ticker):
        self.ticker = ticker.upper()
        self.fetcher = StockDataFetcher(self.ticker)
        self.visual = StockVisualizer(self.ticker)

    def run_full_analysis(self):
        """Run complete analysis for the stock"""
        print(f"\n{'=' * 60}")
        print(f"COMPREHENSIVE STOCK ANALYSIS: {self.ticker}")
        print(f"{'=' * 60}\n")

        # Fetch data first (don't validate, just try to fetch)
        print("📥 FETCHING DATA...\n")
        stock_data = self.fetcher.fetch_stock_data()

        if stock_data is None or stock_data.empty:
            print(f"\n❌ Fatal Error: Could not fetch price data for '{self.ticker}'")
            print("\n📝 Troubleshooting:")
            print("   1. Verify the ticker symbol is correct")
            print("   2. For Indian stocks: Use format VEDL.NS or VEDL.BO")
            print("   3. Try a different ticker to test (e.g., AAPL, TCS.NS)")
            print("   4. Check internet connection")
            print("\n💡 Common Indian tickers:")
            print("   - TCS.NS (Tata Consultancy Services)")
            print("   - INFY.NS (Infosys)")
            print("   - RELIANCE.NS (Reliance Industries)")
            print("   - HDFC.NS (HDFC Bank)")
            return

        print("\n📊 FETCHING ADDITIONAL DATA...\n")
        financials = self.fetcher.fetch_financials()
        news = self.fetcher.fetch_news()

        # Fundamental Analysis
        print("\n" + "=" * 60)
        print("📊 FUNDAMENTAL ANALYSIS")
        print("=" * 60)
        fundamental = FundamentalAnalyzer(financials)
        fund_report = fundamental.analyze()
        print(self._format_report(fund_report))

        # Technical Analysis
        print("\n" + "=" * 60)
        print("📈 TECHNICAL ANALYSIS")
        print("=" * 60)
        technical = TechnicalAnalyzer(stock_data)
        tech_report = technical.analyze()
        print(self._format_report(tech_report))

        # Sentiment Analysis
        print("\n" + "=" * 60)
        print("💬 SENTIMENT & NEWS ANALYSIS")
        print("=" * 60)
        sentiment = SentimentAnalyzer(news)
        sentiment_report = sentiment.analyze()
        print(self._format_report(sentiment_report))

        # Market Analysis
        print("\n" + "=" * 60)
        print("🌍 MARKET CONDITIONS")
        print("=" * 60)
        market = MarketAnalyzer(stock_data)
        market_report = market.analyze()
        print(self._format_report(market_report))

        # Generate visualizations
        print("\n📊 GENERATING CHARTS...\n")
        try:
            self.visual.plot_price_and_ma(stock_data)
            self.visual.plot_rsi_macd(technical.rsi, technical.macd, technical.signal_line)
            self.visual.plot_bollinger_bands(technical.bollinger_upper, technical.bollinger_middle,
                                             technical.bollinger_lower)
            print("✓ All charts generated successfully!")
        except Exception as e:
            print(f"⚠ Warning: Could not generate all charts: {str(e)[:100]}")

        # Final recommendation
        print("\n" + "=" * 60)
        self._generate_recommendation(fund_report, tech_report, sentiment_report, market_report)
        print("=" * 60 + "\n")

    def _format_report(self, report):
        """Format report dictionary nicely"""
        output = ""
        for key, value in report.items():
            output += f"  {key}: {value}\n"
        return output

    def _generate_recommendation(self, fund, tech, sentiment, market):
        """Generate buy/sell/hold recommendation"""
        score = 0
        reasons = []

        # Scoring based on analysis
        if "Strong Buy" in fund.get("Recommendation", ""):
            score += 2
            reasons.append("✓ Strong fundamentals")
        elif "Buy" in fund.get("Recommendation", ""):
            score += 1
            reasons.append("✓ Good fundamentals")

        if "Bullish" in tech.get("Overall Signal", ""):
            score += 2
            reasons.append("✓ Bullish technical signals")
        elif "Neutral" in tech.get("Overall Signal", ""):
            score += 1
            reasons.append("✓ Neutral technical signals")
        else:
            score -= 1
            reasons.append("✗ Bearish technical signals")

        if "Positive" in sentiment.get("Overall Sentiment", ""):
            score += 1
            reasons.append("✓ Positive market sentiment")
        elif "Negative" in sentiment.get("Overall Sentiment", ""):
            score -= 1
            reasons.append("✗ Negative market sentiment")

        if "Strong Uptrend" in market.get("Trend", ""):
            score += 2
            reasons.append("✓ Market in strong uptrend")
        elif "Uptrend" in market.get("Trend", ""):
            score += 1
            reasons.append("✓ Market in uptrend")
        else:
            score -= 1

        print("🎯 FINAL RECOMMENDATION\n")

        if score >= 5:
            print("🟢 RECOMMENDATION: STRONG BUY ⬆️")
        elif score >= 3:
            print("🟢 RECOMMENDATION: BUY ⬆️")
        elif score >= 1:
            print("🟡 RECOMMENDATION: HOLD ➡️")
        else:
            print("🔴 RECOMMENDATION: SELL ⬇️")

        print("\n📌 Reasoning:")
        for reason in reasons:
            print(f"  {reason}")

        print(f"\n📊 Confidence Score: {score}/7")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 STOCK PRICE ANALYZER - FUNDAMENTAL & TECHNICAL")
    print("=" * 60)

    if len(sys.argv) < 2:
        print("\nEnter stock ticker examples:")
        print("  - US: AAPL, GOOGL, MSFT, TSLA")
        print("  - India NSE: VEDL.NS, TCS.NS, INFY.NS, RELIANCE.NS")
        print("  - India BSE: VEDL.BO")
        ticker = input("\nEnter stock ticker: ").strip()
    else:
        ticker = sys.argv[1]

    if not ticker:
        print("No ticker provided.")
        sys.exit(1)

    app = StockAnalyzerApp(ticker)
    app.run_full_analysis()