import pandas as pd


class MarketAnalyzer:
    def __init__(self, data):
        self.data = data.copy()

    def analyze(self):
        """Analyze market conditions"""
        report = {}

        current_price = self.data['Close'].iloc[-1]
        previous_close = self.data['Close'].iloc[-2]

        # Daily Change
        daily_change = current_price - previous_close
        daily_change_pct = (daily_change / previous_close) * 100

        report['Current Price'] = f"${current_price:.2f}"
        report['Daily Change'] = f"${daily_change:.2f} ({daily_change_pct:+.2f}%)"

        if daily_change > 0:
            report['Daily Direction'] = "Up 🟢"
        else:
            report['Daily Direction'] = "Down 🔴"

        # Weekly Performance
        weekly_price = self.data['Close'].iloc[-5]
        weekly_change = ((current_price - weekly_price) / weekly_price) * 100
        report['Weekly Change'] = f"{weekly_change:+.2f}%"

        # Monthly Performance
        monthly_price = self.data['Close'].iloc[-21]
        monthly_change = ((current_price - monthly_price) / monthly_price) * 100
        report['Monthly Change'] = f"{monthly_change:+.2f}%"

        # YTD Performance
        ytd_price = self.data['Close'].iloc[0]
        ytd_change = ((current_price - ytd_price) / ytd_price) * 100
        report['YTD Change'] = f"{ytd_change:+.2f}%"

        # Trend Determination
        ma50 = self.data['Close'].rolling(window=50).mean().iloc[-1]
        ma200 = self.data['Close'].rolling(window=200).mean().iloc[-1]

        if current_price > ma50 > ma200:
            report['Trend'] = "Strong Uptrend 🟢"
        elif current_price > ma50:
            report['Trend'] = "Uptrend 🟢"
        elif current_price < ma50 < ma200:
            report['Trend'] = "Strong Downtrend 🔴"
        else:
            report['Trend'] = "Downtrend 🔴"

        # Volatility (using standard deviation)
        returns = self.data['Close'].pct_change()
        volatility = returns.rolling(window=20).std().iloc[-1] * 100
        report['20-Day Volatility'] = f"{volatility:.2f}%"

        if volatility < 1:
            report['Volatility Assessment'] = "Low 🟡"
        elif volatility < 3:
            report['Volatility Assessment'] = "Moderate 🟡"
        else:
            report['Volatility Assessment'] = "High 🔴"

        # Moving Average Distance
        distance_to_ma50 = ((current_price - ma50) / ma50) * 100
        report['Distance to 50-MA'] = f"{distance_to_ma50:+.2f}%"

        # Support/Resistance (using 52-week range)
        year_high = self.data['Close'].max()
        year_low = self.data['Close'].min()
        report['52-Week High'] = f"${year_high:.2f}"
        report['52-Week Low'] = f"${year_low:.2f}"
        report['Distance to High'] = f"{((year_high - current_price) / year_high * 100):.2f}%"
        report['Distance to Low'] = f"{((current_price - year_low) / year_low * 100):.2f}%"

        return report