import pandas as pd
import numpy as np


class TechnicalAnalyzer:
    def __init__(self, data):
        self.data = data.copy()
        self.rsi = None
        self.macd = None
        self.signal_line = None
        self.bollinger_upper = None
        self.bollinger_middle = None
        self.bollinger_lower = None
        self.ma_50 = None
        self.ma_200 = None

    def calculate_rsi(self, period=14):
        """Calculate Relative Strength Index"""
        delta = self.data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        self.rsi = 100 - (100 / (1 + rs))
        return self.rsi

    def calculate_macd(self, fast=12, slow=26, signal=9):
        """Calculate MACD"""
        exp1 = self.data['Close'].ewm(span=fast).mean()
        exp2 = self.data['Close'].ewm(span=slow).mean()
        self.macd = exp1 - exp2
        self.signal_line = self.macd.ewm(span=signal).mean()
        return self.macd, self.signal_line

    def calculate_bollinger_bands(self, period=20, num_std=2):
        """Calculate Bollinger Bands"""
        self.bollinger_middle = self.data['Close'].rolling(window=period).mean()
        std = self.data['Close'].rolling(window=period).std()
        self.bollinger_upper = self.bollinger_middle + (std * num_std)
        self.bollinger_lower = self.bollinger_middle - (std * num_std)
        return self.bollinger_upper, self.bollinger_middle, self.bollinger_lower

    def calculate_moving_averages(self, periods=[50, 200]):
        """Calculate simple moving averages"""
        for period in periods:
            if period == 50:
                self.ma_50 = self.data['Close'].rolling(window=period).mean()
            elif period == 200:
                self.ma_200 = self.data['Close'].rolling(window=period).mean()
        return self.ma_50, self.ma_200

    def analyze(self):
        """Perform technical analysis"""
        # Calculate all indicators
        self.calculate_rsi()
        self.calculate_macd()
        self.calculate_bollinger_bands()
        self.calculate_moving_averages()

        report = {}
        current_price = self.data['Close'].iloc[-1]

        # RSI Analysis
        current_rsi = self.rsi.iloc[-1]
        report['RSI (14)'] = f"{current_rsi:.2f}"

        if current_rsi > 70:
            report['RSI Signal'] = "Overbought 🔴 (Potential reversal)"
        elif current_rsi < 30:
            report['RSI Signal'] = "Oversold 🟢 (Potential bounce)"
        else:
            report['RSI Signal'] = "Neutral 🟡"

        # MACD Analysis
        current_macd = self.macd.iloc[-1]
        current_signal = self.signal_line.iloc[-1]
        report['MACD'] = f"{current_macd:.4f}"
        report['Signal Line'] = f"{current_signal:.4f}"

        if current_macd > current_signal:
            report['MACD Signal'] = "Bullish 🟢 (Upward momentum)"
        else:
            report['MACD Signal'] = "Bearish 🔴 (Downward momentum)"

        # Moving Averages
        ma50 = self.ma_50.iloc[-1]
        ma200 = self.ma_200.iloc[-1]
        report['50-Day MA'] = f"${ma50:.2f}"
        report['200-Day MA'] = f"${ma200:.2f}"

        if current_price > ma50 > ma200:
            report['MA Signal'] = "Strong Uptrend 🟢"
        elif current_price > ma50:
            report['MA Signal'] = "Uptrend 🟢"
        elif current_price < ma50 < ma200:
            report['MA Signal'] = "Strong Downtrend 🔴"
        else:
            report['MA Signal'] = "Downtrend 🔴"

        # Bollinger Bands
        bb_upper = self.bollinger_upper.iloc[-1]
        bb_lower = self.bollinger_lower.iloc[-1]
        report['BB Upper'] = f"${bb_upper:.2f}"
        report['BB Lower'] = f"${bb_lower:.2f}"

        if current_price > bb_upper:
            report['BB Signal'] = "Above upper band 🔴 (Overbought)"
        elif current_price < bb_lower:
            report['BB Signal'] = "Below lower band 🟢 (Oversold)"
        else:
            report['BB Signal'] = "Within bands 🟡 (Normal)"

        # Volume Analysis
        current_volume = self.data['Volume'].iloc[-1]
        avg_volume = self.data['Volume'].rolling(window=20).mean().iloc[-1]
        report['Current Volume'] = f"{current_volume:,.0f}"
        report['Avg Volume (20d)'] = f"{avg_volume:,.0f}"

        if current_volume > avg_volume * 1.5:
            report['Volume Signal'] = "High volume 🟢 (Strong conviction)"
        else:
            report['Volume Signal'] = "Normal volume 🟡"

        # Overall Signal
        signals = [
            report.get('RSI Signal', ''),
            report.get('MACD Signal', ''),
            report.get('MA Signal', ''),
            report.get('BB Signal', '')
        ]

        bullish_count = sum(1 for s in signals if '🟢' in s)
        bearish_count = sum(1 for s in signals if '🔴' in s)

        if bullish_count >= 3:
            report['Overall Signal'] = "Bullish 🟢"
        elif bearish_count >= 3:
            report['Overall Signal'] = "Bearish 🔴"
        else:
            report['Overall Signal'] = "Neutral 🟡"

        return report