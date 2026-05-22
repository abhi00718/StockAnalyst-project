class FundamentalAnalyzer:
    def __init__(self, financials):
        self.financials = financials

    def analyze(self):
        """Perform fundamental analysis"""
        report = {}

        # P/E Ratio Analysis
        pe_ratio = self.financials.get('pe_ratio', 'N/A')
        report['P/E Ratio'] = f"{pe_ratio}" if pe_ratio != 'N/A' else "N/A"

        if pe_ratio != 'N/A':
            if pe_ratio < 15:
                report['P/E Assessment'] = "Undervalued 🟢"
            elif pe_ratio < 20:
                report['P/E Assessment'] = "Fair valuation 🟡"
            else:
                report['P/E Assessment'] = "Overvalued 🔴"

        # Forward P/E
        forward_pe = self.financials.get('forward_pe', 'N/A')
        report['Forward P/E'] = f"{forward_pe}" if forward_pe != 'N/A' else "N/A"

        # EPS Analysis
        eps = self.financials.get('eps', 'N/A')
        report['EPS'] = f"${eps}" if eps != 'N/A' else "N/A"

        # Dividend Yield
        div_yield = self.financials.get('dividend_yield', 'N/A')
        if div_yield != 'N/A':
            report['Dividend Yield'] = f"{div_yield * 100:.2f}%" if isinstance(div_yield, (int, float)) else "N/A"
        else:
            report['Dividend Yield'] = "N/A"

        # Debt to Equity
        dte = self.financials.get('debt_to_equity', 'N/A')
        report['Debt-to-Equity'] = f"{dte}" if dte != 'N/A' else "N/A"

        if dte != 'N/A' and isinstance(dte, (int, float)):
            if dte < 1:
                report['Debt Assessment'] = "Conservative 🟢"
            elif dte < 2:
                report['Debt Assessment'] = "Moderate 🟡"
            else:
                report['Debt Assessment'] = "High 🔴"

        # ROE Analysis
        roe = self.financials.get('roe', 'N/A')
        if roe != 'N/A' and isinstance(roe, (int, float)):
            report['ROE'] = f"{roe * 100:.2f}%"
            if roe > 0.15:
                report['ROE Assessment'] = "Excellent 🟢"
            elif roe > 0.10:
                report['ROE Assessment'] = "Good 🟡"
            else:
                report['ROE Assessment'] = "Below Average 🔴"
        else:
            report['ROE'] = "N/A"

        # Current Ratio
        current_ratio = self.financials.get('current_ratio', 'N/A')
        if current_ratio != 'N/A' and isinstance(current_ratio, (int, float)):
            report['Current Ratio'] = f"{current_ratio:.2f}"
            if current_ratio >= 1.5:
                report['Liquidity'] = "Strong 🟢"
            elif current_ratio >= 1:
                report['Liquidity'] = "Adequate 🟡"
            else:
                report['Liquidity'] = "Concerning 🔴"
        else:
            report['Current Ratio'] = "N/A"

        # Beta (Volatility)
        beta = self.financials.get('beta', 'N/A')
        if beta != 'N/A' and isinstance(beta, (int, float)):
            report['Beta'] = f"{beta:.2f}"
            if beta < 1:
                report['Volatility'] = "Low (Less volatile than market)"
            elif beta < 1.5:
                report['Volatility'] = "Moderate"
            else:
                report['Volatility'] = "High (More volatile than market)"
        else:
            report['Beta'] = "N/A"

        # 52-Week Range
        high_52 = self.financials.get('52_week_high', 'N/A')
        low_52 = self.financials.get('52_week_low', 'N/A')
        current = self.financials.get('current_price', 'N/A')

        if all(x != 'N/A' for x in [high_52, low_52, current]):
            range_pct = ((current - low_52) / (high_52 - low_52)) * 100
            report['52-Week Position'] = f"{range_pct:.1f}% (Low: ${low_52:.2f}, High: ${high_52:.2f})"

        # Overall Recommendation
        report['Recommendation'] = self._get_fundamental_recommendation()

        return report

    def _get_fundamental_recommendation(self):
        """Generate fundamental recommendation"""
        pe = self.financials.get('pe_ratio', float('inf'))
        roe = self.financials.get('roe', 0)
        dte = self.financials.get('debt_to_equity', float('inf'))

        score = 0

        if pe != 'N/A' and pe < 15:
            score += 2
        elif pe != 'N/A' and pe < 25:
            score += 1

        if roe != 'N/A' and roe > 0.15:
            score += 2
        elif roe != 'N/A' and roe > 0.10:
            score += 1

        if dte != 'N/A' and dte < 1:
            score += 1

        if score >= 4:
            return "Strong Buy 🟢"
        elif score >= 2:
            return "Buy 🟢"
        elif score >= 0:
            return "Hold 🟡"
        else:
            return "Sell 🔴"