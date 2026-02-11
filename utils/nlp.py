import pandas as pd
import numpy as np
from textblob import TextBlob
from wordcloud import WordCloud
from collections import Counter
import re

def load_reviews(filepath="data/reviews.csv"):
    """Load reviews from CSV file"""
    try:
        df = pd.read_csv(filepath)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except FileNotFoundError:
        return pd.DataFrame()
    except Exception as e:
        print(f"Error loading reviews: {e}")
        return pd.DataFrame()

def analyze_sentiment(text):
    """Analyze sentiment of text using TextBlob"""
    if pd.isna(text) or not text or text.strip() == "":
        return 0.0
    
    try:
        blob = TextBlob(str(text))
        return blob.sentiment.polarity # type: ignore
    except:
        return 0.0

def analyze_reviews(df):
    """Perform comprehensive analysis on reviews"""
    if df.empty:
        return pd.Series(), df, pd.Series(), pd.Series()
    
    try:
        # Calculate average rating by category
        avg_rating_cat = df.groupby("category")["rating"].mean().sort_values(ascending=False)
        
        # Add sentiment scores
        df['sentiment_score'] = df['review'].apply(analyze_sentiment)
        
        # Group by week
        df['week'] = df['timestamp'].dt.to_period('W').apply(lambda r: r.start_time)
        weekly_rating = df.groupby('week')['rating'].mean()
        weekly_sentiment = df.groupby('week')['sentiment_score'].mean()
        
        return avg_rating_cat, df, weekly_rating, weekly_sentiment
    except Exception as e:
        print(f"Error analyzing reviews: {e}")
        return pd.Series(), df, pd.Series(), pd.Series()

def generate_wordcloud(text, max_words=100, background_color="white"):
    """Generate word cloud from text"""
    if not text or text.strip() == "":
        return None
    
    try:
        # Clean text
        text = re.sub(r'http\S+', '', text)  # Remove URLs
        text = re.sub(r'[^\w\s]', '', text)  # Remove special characters
        
        # Common stopwords
        stopwords = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                        'of', 'with', 'is', 'was', 'were', 'been', 'be', 'have', 'has', 'had',
                        'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
                        'it', 'its', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she',
                        'we', 'they', 'them', 'their', 'our', 'your'])
        
        wc = WordCloud(
            width=1200,
            height=600,
            max_words=max_words,
            background_color=background_color,
            colormap="viridis",
            stopwords=stopwords,
            relative_scaling=0.5, # type: ignore
            min_font_size=10
        ).generate(text)
        
        return wc
    except Exception as e:
        print(f"Error generating word cloud: {e}")
        return None

def get_sentiment_distribution(df):
    """Get distribution of sentiment categories"""
    try:
        sentiments = {
            'Positive': len(df[df['sentiment_score'] > 0.1]),
            'Neutral': len(df[abs(df['sentiment_score']) <= 0.1]),
            'Negative': len(df[df['sentiment_score'] < -0.1])
        }
        return sentiments
    except:
        return {'Positive': 0, 'Neutral': 0, 'Negative': 0}

def get_trending_items(df, top_n=10):
    """Get trending items based on rating and review count"""
    try:
        item_stats = df.groupby('item').agg({
            'rating': ['mean', 'count'],
            'sentiment_score': 'mean'
        }).reset_index()
        
        item_stats.columns = ['item', 'avg_rating', 'review_count', 'avg_sentiment']
        
        # Calculate trending score: weighted combination of rating, count, and sentiment
        item_stats['trending_score'] = (
            item_stats['avg_rating'] * 0.4 + 
            (item_stats['review_count'] / item_stats['review_count'].max() * 5) * 0.3 +
            (item_stats['avg_sentiment'] + 1) * 2.5 * 0.3  # Normalize sentiment to 0-5 scale
        )
        
        trending = item_stats.nlargest(top_n, 'trending_score')[['item', 'trending_score']]
        return list(zip(trending['item'], trending['trending_score']))
    except Exception as e:
        print(f"Error getting trending items: {e}")
        return []

def predict_rating_trend(weekly_rating, forecast_days=30):
    """Simple linear prediction of rating trends"""
    try:
        if len(weekly_rating) < 2:
            return pd.Series()
        
        # Convert to numeric for linear regression
        x = np.arange(len(weekly_rating))
        y = weekly_rating.values
        
        # Simple linear regression
        coefficients = np.polyfit(x, y, 1)
        
        # Predict future values
        future_weeks = forecast_days // 7
        future_x = np.arange(len(weekly_rating), len(weekly_rating) + future_weeks)
        future_y = np.polyval(coefficients, future_x)
        
        # Create datetime index for predictions
        last_date = weekly_rating.index[-1]
        future_dates = pd.date_range(
            start=last_date + pd.Timedelta(weeks=1),
            periods=future_weeks,
            freq='W'
        )
        
        predictions = pd.Series(future_y, index=future_dates)
        return predictions
    except Exception as e:
        print(f"Error predicting trend: {e}")
        return pd.Series()

def extract_keywords(text, top_n=10):
    """Extract top keywords from text"""
    try:
        # Clean and tokenize
        text = text.lower()
        words = re.findall(r'\b[a-z]{3,}\b', text)
        
        # Remove common stopwords
        stopwords = set(['the', 'and', 'for', 'was', 'were', 'with', 'have', 'this', 
                        'that', 'from', 'they', 'been', 'very', 'also'])
        words = [w for w in words if w not in stopwords]
        
        # Get most common
        word_freq = Counter(words)
        return word_freq.most_common(top_n)
    except:
        return []

def get_review_statistics(df):
    """Get comprehensive statistics about reviews"""
    try:
        stats = {
            'total_reviews': len(df),
            'avg_rating': df['rating'].mean(),
            'median_rating': df['rating'].median(),
            'rating_std': df['rating'].std(),
            'avg_sentiment': df['sentiment_score'].mean(),
            'positive_reviews': len(df[df['sentiment_score'] > 0.1]),
            'neutral_reviews': len(df[abs(df['sentiment_score']) <= 0.1]),
            'negative_reviews': len(df[df['sentiment_score'] < -0.1]),
            'unique_customers': df['customer_name'].nunique() if 'customer_name' in df.columns else 0,
            'unique_items': df['item'].nunique(),
            'unique_categories': df['category'].nunique(),
        }
        return stats
    except:
        return {}

def analyze_time_patterns(df):
    """Analyze patterns in review timing"""
    try:
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.day_name()
        df['month'] = df['timestamp'].dt.month_name()
        
        patterns = {
            'busiest_hour': df['hour'].mode()[0] if len(df['hour'].mode()) > 0 else None,
            'busiest_day': df['day_of_week'].mode()[0] if len(df['day_of_week'].mode()) > 0 else None,
            'reviews_by_hour': df.groupby('hour').size().to_dict(),
            'reviews_by_day': df.groupby('day_of_week').size().to_dict(),
        }
        return patterns
    except:
        return {}