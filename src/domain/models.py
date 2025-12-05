from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class SentimentResult:
    """Model để lưu trữ kết quả phân tích cảm xúc"""
    id: Optional[int]
    text: str
    label: str
    score: float
    created_at: datetime
    
    def __init__(self, text: str, label: str, score: float, 
                 id: Optional[int] = None, created_at: Optional[datetime] = None):
        self.id = id
        self.text = text
        self.label = label
        self.score = score
        self.created_at = created_at or datetime.now()

