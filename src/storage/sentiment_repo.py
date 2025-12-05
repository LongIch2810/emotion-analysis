from typing import List
from datetime import datetime
from src.domain.models import SentimentResult
from src.storage.db import get_connection


class SentimentRepository:
    """Repository để quản lý dữ liệu phân tích cảm xúc"""
    
    def __init__(self):
        self.conn = get_connection()
    
    def save(self, sentiment: SentimentResult) -> int:
        """Lưu kết quả phân tích cảm xúc vào database"""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO sentiments (text, label, score, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (sentiment.text, sentiment.label, sentiment.score, sentiment.created_at)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_all(self, limit: int = 100) -> List[SentimentResult]:
        """Lấy tất cả kết quả phân tích, sắp xếp theo thời gian mới nhất"""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT id, text, label, score, created_at
            FROM sentiments
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        
        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append(SentimentResult(
                id=row['id'],
                text=row['text'],
                label=row['label'],
                score=row['score'],
                created_at=datetime.fromisoformat(row['created_at'])
            ))
        return results
    
    def count_all(self) -> int:
        """Đếm tổng số records trong database"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM sentiments")
        row = cursor.fetchone()
        return row['count'] if row else 0
    
    def delete_all(self):
        """Xóa tất cả dữ liệu trong bảng sentiments"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM sentiments")
        self.conn.commit()
    
    def close(self):
        """Đóng kết nối database"""
        self.conn.close()

