from transformers import pipeline
from src.config.settings import SENTIMENT_MODEL_NAME

# Global cache cho model
_sentiment_pipeline = None


def get_sentiment_pipeline():
    """
    Lazy load sentiment pipeline với global cache
    Model sẽ được cache sau lần load đầu tiên
    """
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        print(f"[pipeline] Loading sentiment model: {SENTIMENT_MODEL_NAME}")
        _sentiment_pipeline = pipeline(
            "sentiment-analysis", 
            model=SENTIMENT_MODEL_NAME, 
            tokenizer=SENTIMENT_MODEL_NAME
        )
        print("[pipeline] Sentiment model loaded successfully!")
    return _sentiment_pipeline


def predict_sentiment(text):
    """
    Dự đoán cảm xúc của text
    Sử dụng cached pipeline để tăng tốc độ
    """
    sentiment_pipeline = get_sentiment_pipeline()
    output = sentiment_pipeline(text)
    return output