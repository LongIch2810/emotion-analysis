from typing import Dict, List
from src.nlp.pipeline import predict_sentiment
from src.nlp.preprocessing import normalize_text, validate_text
from src.nlp.accent_restorer import restore_accents
from src.domain.models import SentimentResult
from src.storage.sentiment_repo import SentimentRepository
from src.config.settings import SENTIMENT_LABELS


class SentimentService:
    """Service xử lý logic nghiệp vụ cho phân tích cảm xúc"""
    
    def __init__(self):
        self.repository = SentimentRepository()
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Phân loại cảm xúc của văn bản
        
        Args:
            text: Câu văn tiếng Việt cần phân tích
            
        Returns:
            Dict chứa kết quả phân tích hoặc thông báo lỗi
            Format: {"text": str, "sentiment": str} hoặc {"error": str}
        """
        # Validate input
        error = validate_text(text)
        if error:
            return {
                "error": error
            }
        
        text = normalize_text(text)
        text = restore_accents(text)
        
        try:
            # Phân tích cảm xúc
            result = predict_sentiment(text)[0]
            
            # Convert label từ POS/NEU/NEG sang POSITIVE/NEUTRAL/NEGATIVE
            sentiment_label = SENTIMENT_LABELS.get(result['label'], result['label'])
            
            # Tạo đối tượng SentimentResult với label đã convert
            sentiment = SentimentResult(
                text=text,
                label=sentiment_label,
                score=result['score']
            )
            
            # Lưu vào database
            sentiment_id = self.repository.save(sentiment)
            sentiment.id = sentiment_id
            
            return {
                "text": text,
                "sentiment": sentiment_label
            }
        except Exception as e:
            return {
                "error": str(e)
            }
    
    def get_history(self, limit: int = 50) -> List[SentimentResult]:
        """Lấy lịch sử các phân tích trước đó"""
        return self.repository.get_all(limit)
    
    def get_total_count(self) -> int:
        """Lấy tổng số records trong database"""
        return self.repository.count_all()
    
    def clear_history(self):
        """Xóa toàn bộ lịch sử phân tích"""
        self.repository.delete_all()

