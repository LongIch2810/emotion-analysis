import streamlit as st
from src.ui.layout import setup_page, render_header, render_footer, render_sidebar
from src.ui.components import (
    render_sentiment_input,
    render_sentiment_result,
    render_history_table,
    render_error_message,
    render_success_message
)
from src.services.sentiment_service import SentimentService
from src.storage.db import init_db
from src.nlp.model_loader import ensure_models_loaded


def main_page():
    """Trang chính của ứng dụng"""
    # Cấu hình trang
    setup_page()
    
    # QUAN TRỌNG: Preload tất cả models trước khi làm bất cứ điều gì
    # Models sẽ được cache và chỉ load 1 lần duy nhất
    if not ensure_models_loaded():
        return  # Dừng lại nếu models chưa load xong
    
    # Khởi tạo database
    init_db()
    
    # Khởi tạo service
    if 'sentiment_service' not in st.session_state:
        st.session_state.sentiment_service = SentimentService()
    
    service = st.session_state.sentiment_service
    
    # Render header
    render_header()
    
    # Khởi tạo limit cho history table (mặc định 20 records)
    if 'history_limit' not in st.session_state:
        st.session_state.history_limit = 20
    
    # Render sidebar và kiểm tra nút xóa lịch sử
    clear_history = render_sidebar()
    if clear_history:
        service.clear_history()
        st.session_state.history_limit = 20  # Reset limit khi xóa
        render_success_message("Đã xóa toàn bộ lịch sử phân tích!")
        st.rerun()
    
    # Render form input và nút phân tích
    text, analyze_btn = render_sentiment_input()
    
    # Xử lý khi nhấn nút phân tích
    if analyze_btn:
        if text and text.strip():
            with st.spinner("Đang phân tích..."):
                result = service.analyze_sentiment(text)
                
                if "error" in result:
                    render_error_message(result["error"])
                else:
                    # Reset limit về 20 để hiển thị record mới nhất
                    st.session_state.history_limit = 20
                    # Lấy kết quả mới nhất từ database để hiển thị đầy đủ thông tin
                    history = service.get_history(limit=1)
                    if history:
                        render_sentiment_result(history[0], service_dict=result)
                        render_success_message("Phân tích thành công!")
        else:
            render_error_message("Vui lòng nhập nội dung cần phân tích")
    
    # Divider
    st.markdown("---")
    
    # Lấy tổng số records
    total_count = service.get_total_count()
    
    # Lấy lịch sử với limit hiện tại
    history = service.get_history(limit=st.session_state.history_limit)
    
    # Callback để load thêm dữ liệu
    def load_more():
        st.session_state.history_limit += 20
        st.rerun()
    
    # Hiển thị bảng lịch sử với nút Load more
    render_history_table(
        history=history,
        total_count=total_count,
        current_limit=st.session_state.history_limit,
        load_more_callback=load_more
    )
    
    # Render footer
    render_footer()

