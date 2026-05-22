from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
from dataFecher import StockDataFetcher
from FundamentalAnalyzer import FundamentalAnalyzer
from TechnicalAnalyzer import TechnicalAnalyzer
from SentimentAnalyzer import SentimentAnalyzer
from MarketAnalyzer import MarketAnalyzer
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

app = Flask(__name__)
CORS(app)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze_stock():
    try:
        data = request.json
        ticker = data.get('ticker', '').upper()

        if not ticker:
            return jsonify({'error': 'Ticker is required'}), 400

        # Fetch data
        fetcher = StockDataFetcher(ticker)
        stock_data = fetcher.fetch_stock_data()

        if stock_data is None or stock_data.empty:
            return jsonify({'error': f'Could not fetch data for {ticker}'}), 404

        financials = fetcher.fetch_financials()
        news = fetcher.fetch_news()

        # Analyze
        fundamental = FundamentalAnalyzer(financials)
        fund_report = fundamental.analyze()

        technical = TechnicalAnalyzer(stock_data)
        tech_report = technical.analyze()

        sentiment = SentimentAnalyzer(news)
        sentiment_report = sentiment.analyze()

        market = MarketAnalyzer(stock_data)
        market_report = market.analyze()

        # Generate charts
        charts = {
            'price_chart': generate_price_chart(stock_data, technical),
            'rsi_macd': generate_rsi_macd(technical),
            'bollinger': generate_bollinger_bands(technical),
            'volume': generate_volume_chart(stock_data)
        }

        # Calculate recommendation
        recommendation = calculate_recommendation(fund_report, tech_report, sentiment_report, market_report)

        return jsonify({
            'ticker': ticker,
            'fundamental': fund_report,
            'technical': tech_report,
            'sentiment': sentiment_report,
            'market': market_report,
            'charts': charts,
            'recommendation': recommendation,
            'news': news[:5]
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


def generate_price_chart(data, technical):
    """Generate price and MA chart"""
    try:
        ma50 = data['Close'].rolling(window=50).mean()
        ma200 = data['Close'].rolling(window=200).mean()

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=data.index, y=data['Close'],
            name='Close Price',
            line=dict(color='#1f77b4', width=2),
            hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Price: $%{y:.2f}<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=data.index, y=ma50,
            name='50-Day MA',
            line=dict(color='#ff7f0e', width=1.5, dash='dash'),
            hovertemplate='<b>50-Day MA</b><br>$%{y:.2f}<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=data.index, y=ma200,
            name='200-Day MA',
            line=dict(color='#d62728', width=1.5, dash='dash'),
            hovertemplate='<b>200-Day MA</b><br>$%{y:.2f}<extra></extra>'
        ))

        fig.update_layout(
            title='Stock Price & Moving Averages',
            xaxis_title='Date',
            yaxis_title='Price (USD)',
            hovermode='x unified',
            template='plotly_white',
            height=450,
            margin=dict(l=50, r=50, t=80, b=50)
        )

        return fig.to_json()
    except Exception as e:
        return None


def generate_rsi_macd(technical):
    """Generate RSI and MACD chart"""
    try:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            vertical_spacing=0.1,
                            row_heights=[0.5, 0.5])

        # RSI
        fig.add_trace(
            go.Scatter(
                x=technical.rsi.index, y=technical.rsi,
                name='RSI(14)',
                line=dict(color='#9467bd', width=2),
                hovertemplate='<b>RSI</b><br>%{y:.2f}<extra></extra>'
            ),
            row=1, col=1
        )

        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought", row=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold", row=1)

        # MACD
        fig.add_trace(
            go.Scatter(
                x=technical.macd.index, y=technical.macd,
                name='MACD',
                line=dict(color='#1f77b4', width=2),
                hovertemplate='<b>MACD</b><br>%{y:.4f}<extra></extra>'
            ),
            row=2, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=technical.signal_line.index, y=technical.signal_line,
                name='Signal Line',
                line=dict(color='#ff7f0e', width=2),
                hovertemplate='<b>Signal</b><br>%{y:.4f}<extra></extra>'
            ),
            row=2, col=1
        )

        fig.update_yaxes(title_text="RSI", row=1, col=1)
        fig.update_yaxes(title_text="MACD", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)

        fig.update_layout(
            title='RSI & MACD Indicators',
            hovermode='x unified',
            template='plotly_white',
            height=500,
            margin=dict(l=50, r=50, t=80, b=50)
        )

        return fig.to_json()
    except Exception as e:
        return None


def generate_bollinger_bands(technical):
    """Generate Bollinger Bands chart"""
    try:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=technical.bollinger_upper.index,
            y=technical.bollinger_upper,
            fill=None,
            mode='lines',
            line_color='rgba(0,100,80,0)',
            name='Upper Band',
            hovertemplate='<b>Upper Band</b><br>$%{y:.2f}<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=technical.bollinger_lower.index,
            y=technical.bollinger_lower,
            fill='tonexty',
            mode='lines',
            line_color='rgba(0,100,80,0)',
            name='Lower Band',
            fillcolor='rgba(0,100,80,0.2)',
            hovertemplate='<b>Lower Band</b><br>$%{y:.2f}<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=technical.bollinger_middle.index,
            y=technical.bollinger_middle,
            name='Middle Band (20-MA)',
            line=dict(color='#1f77b4', width=2),
            hovertemplate='<b>Middle Band</b><br>$%{y:.2f}<extra></extra>'
        ))

        fig.update_layout(
            title='Bollinger Bands',
            xaxis_title='Date',
            yaxis_title='Price (USD)',
            hovermode='x unified',
            template='plotly_white',
            height=450,
            margin=dict(l=50, r=50, t=80, b=50)
        )

        return fig.to_json()
    except Exception as e:
        return None


def generate_volume_chart(data):
    """Generate volume chart"""
    try:
        colors = ['green' if data['Close'].iloc[i] >= data['Close'].iloc[i - 1] else 'red'
                  for i in range(1, len(data))]
        colors.insert(0, 'gray')

        fig = go.Figure(data=[go.Bar(
            x=data.index,
            y=data['Volume'],
            marker_color=colors,
            name='Volume',
            hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Volume: %{y:,.0f}<extra></extra>'
        )])

        fig.update_layout(
            title='Trading Volume',
            xaxis_title='Date',
            yaxis_title='Volume',
            hovermode='x unified',
            template='plotly_white',
            height=350,
            margin=dict(l=50, r=50, t=80, b=50),
            showlegend=False
        )

        return fig.to_json()
    except Exception as e:
        return None


def calculate_recommendation(fund, tech, sentiment, market):
    """Calculate overall recommendation"""
    score = 0

    if "Strong Buy" in fund.get("Recommendation", ""):
        score += 2
    elif "Buy" in fund.get("Recommendation", ""):
        score += 1

    if "Bullish" in tech.get("Overall Signal", ""):
        score += 2
    elif "Neutral" in tech.get("Overall Signal", ""):
        score += 1
    else:
        score -= 1

    if "Positive" in sentiment.get("Overall Sentiment", ""):
        score += 1
    elif "Negative" in sentiment.get("Overall Sentiment", ""):
        score -= 1

    if "Strong Uptrend" in market.get("Trend", ""):
        score += 2
    elif "Uptrend" in market.get("Trend", ""):
        score += 1
    else:
        score -= 1

    if score >= 5:
        return {'signal': 'STRONG BUY', 'color': 'success', 'score': score}
    elif score >= 3:
        return {'signal': 'BUY', 'color': 'success', 'score': score}
    elif score >= 1:
        return {'signal': 'HOLD', 'color': 'warning', 'score': score}
    else:
        return {'signal': 'SELL', 'color': 'danger', 'score': score}


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)