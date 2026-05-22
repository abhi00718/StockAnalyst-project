import matplotlib.pyplot as plt
import pandas as pd


class StockVisualizer:
    def __init__(self, ticker):
        self.ticker = ticker
        plt.style.use('seaborn-v0_8-darkgrid')

    def plot_price_and_ma(self, data):
        """Plot stock price with moving averages"""
        fig, ax = plt.subplots(figsize=(12, 6))

        ma50 = data['Close'].rolling(window=50).mean()
        ma200 = data['Close'].rolling(window=200).mean()

        ax.plot(data.index, data['Close'], label='Close Price', color='black', linewidth=2)
        ax.plot(data.index, ma50, label='50-Day MA', color='blue', linewidth=1.5, alpha=0.7)
        ax.plot(data.index, ma200, label='200-Day MA', color='red', linewidth=1.5, alpha=0.7)

        ax.fill_between(data.index, data['Close'], alpha=0.1)
        ax.set_title(f'{self.ticker} - Price & Moving Averages', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Price ($)')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{self.ticker}_price_ma.png', dpi=100, bbox_inches='tight')
        print(f"✓ Saved: {self.ticker}_price_ma.png")
        plt.close()

    def plot_rsi_macd(self, rsi, macd, signal_line):
        """Plot RSI and MACD indicators"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

        # RSI
        ax1.plot(rsi.index, rsi, label='RSI(14)', color='purple', linewidth=2)
        ax1.axhline(y=70, color='red', linestyle='--', alpha=0.5, label='Overbought')
        ax1.axhline(y=30, color='green', linestyle='--', alpha=0.5, label='Oversold')
        ax1.fill_between(rsi.index, 30, 70, alpha=0.1, color='gray')
        ax1.set_title(f'{self.ticker} - RSI(14)', fontweight='bold')
        ax1.set_ylabel('RSI')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # MACD
        ax2.plot(macd.index, macd, label='MACD', color='blue', linewidth=2)
        ax2.plot(signal_line.index, signal_line, label='Signal Line', color='red', linewidth=2)
        ax2.bar(macd.index, macd - signal_line, label='Histogram', color='gray', alpha=0.3)
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.set_title(f'{self.ticker} - MACD', fontweight='bold')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('MACD')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{self.ticker}_rsi_macd.png', dpi=100, bbox_inches='tight')
        print(f"✓ Saved: {self.ticker}_rsi_macd.png")
        plt.close()

    def plot_bollinger_bands(self, upper, middle, lower):
        """Plot Bollinger Bands"""
        fig, ax = plt.subplots(figsize=(12, 6))

        ax.plot(middle.index, middle, label='Middle Band', color='blue', linewidth=2)
        ax.plot(upper.index, upper, label='Upper Band', color='red', linewidth=1.5, alpha=0.7)
        ax.plot(lower.index, lower, label='Lower Band', color='green', linewidth=1.5, alpha=0.7)
        ax.fill_between(upper.index, upper, lower, alpha=0.1, color='gray')

        ax.set_title(f'{self.ticker} - Bollinger Bands', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Price ($)')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{self.ticker}_bollinger_bands.png', dpi=100, bbox_inches='tight')
        print(f"✓ Saved: {self.ticker}_bollinger_bands.png")
        plt.close()