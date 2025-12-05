SENTIMENT_MODEL_NAME = "wonrax/phobert-base-vietnamese-sentiment"
ACCENT_MODEL_NAME = "peterhung/vietnamese-accent-marker-xlm-Roberta"
NEUTRAL_THRESHOLD = 0.5
DB_PATH = "data/sentiments.db"
MAX_TEXT_LEN = 50
MIN_TEXT_LEN = 5
SENTIMENT_LABELS = {
    "POS":"POSITIVE",
    "NEU":"NEUTRAL",
    "NEG":"NEGATIVE",
}