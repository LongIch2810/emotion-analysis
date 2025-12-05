import re
from underthesea import word_tokenize
from src.config.settings import MIN_TEXT_LEN, MAX_TEXT_LEN

def normalize_text(text: str) -> str:
    """
    Chuẩn hóa câu đầu vào:
    - bỏ khoảng trắng dư
    - chuyển về chữ thường
    - bỏ các khoảng trắng thừa ở giữa
    """

    # ép về string và strip
    text = text.strip()

    # thay nhiều khoảng trắng bằng 1 khoảng trắng
    text = re.sub(r"\s+", " ", text)

    return text

def validate_text(text: str) -> str | None:
    """
    Kiểm tra độ dài của câu đầu vào
    - Nếu câu quá ngắn, trả về thông báo
    - Nếu câu quá dài, trả về thông báo
    - Nếu câu hợp lệ, trả về None
    """
    text = normalize_text(text)
    if len(text) < MIN_TEXT_LEN:
        return f"Nội dung quá ngắn, vui lòng nhập ít nhất {MIN_TEXT_LEN} ký tự."
    if len(text) > MAX_TEXT_LEN:
        return f"Nội dung quá dài, vui lòng nhập tối đa {MAX_TEXT_LEN} ký tự."
    return None

def tokenize_vietnamese(text: str) -> str:
    """
    Dùng underthesea để tách từ tiếng Việt thành chuỗi token.
    Thường dùng để debug / log, còn model Transformers vẫn tự tokenize nội bộ.
    """
    if not text:
        return ""
    # format="text" → trả về chuỗi đã tách từ: "hôm_nay trời rất đẹp"
    return word_tokenize(text, format="text")

import re

VIETNAMESE_DIACRITICS_PATTERN = r"[àáạảãăắằặẳẵâầấậẩẫèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]"

def has_vietnamese_diacritics(text: str) -> bool:
    return re.search(VIETNAMESE_DIACRITICS_PATTERN, text.lower()) is not None