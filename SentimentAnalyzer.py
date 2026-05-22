from textblob import TextBlob
import re


class SentimentAnalyzer:
    def __init__(self, news):
        self.news = news

    def _get_sentiment_score(self, text):
        """Get sentiment polarity score (-1 to 1)"""
        if not text:
            return 0
        try:
            analysis = TextBlob(text)
            return analysis.sentiment.polarity
        except:
            return 0

    def _clean_text(self, text):
        """Clean text for analysis"""
        text = re.sub(r'http\S+', '', text)
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        return text.lower()

    def analyze(self):
        """Perform sentiment analysis on news"""
        report = {}

        if not self.news:
            report['Latest News'] = "No news found"
            report['Overall Sentiment'] = "Neutral 🟡"
            report['Sentiment Score'] = "N/A"
            report['News Count'] = 0
            return report

        # Analyze each news item
        sentiments = []
        report['Latest News'] = "\n"

        for i, item in enumerate(self.news[:5], 1):
            title = item.get('title', '')
            summary = item.get('summary', '')

            # Combine title and summary
            text = f"{title} {summary}"

            sentiment_score = self._get_sentiment_score(text)
            sentiments.append(sentiment_score)

            # Determine sentiment
            if sentiment_score > 0.1:
                sentiment_emoji = "🟢 Positive"
            elif sentiment_score < -0.1:
                sentiment_emoji = "🔴 Negative"
            else:
                sentiment_emoji = "🟡 Neutral"

            report[
                'Latest News'] += f"\n  [{i}] {title[:60]}...\n      Sentiment: {sentiment_emoji} ({sentiment_score:.2f})\n"

        # Calculate average sentiment
        avg_sentiment = sum(sentiments) / len(sentiments)
        report['Average Sentiment Score'] = f"{avg_sentiment:.2f}"

        # Overall sentiment determination
        if avg_sentiment > 0.1:
            report['Overall Sentiment'] = "Positive 🟢"
            sentiment_description = f"News sentiment is positive ({len([s for s in sentiments if s > 0.1])} positive, {len([s for s in sentiments if s < -0.1])} negative)"
        elif avg_sentiment < -0.1:
            report['Overall Sentiment'] = "Negative 🔴"
            sentiment_description = f"News sentiment is negative ({len([s for s in sentiments if s < -0.1])} negative, {len([s for s in sentiments if s > 0.1])} positive)"
        else:
            report['Overall Sentiment'] = "Neutral 🟡"
            sentiment_description = "News sentiment is mixed"

        report['Sentiment Analysis'] = sentiment_description
        report['News Analyzed'] = len(sentiments)

        return report