import streamlit as st
import pandas as pd
from typing import List
from src.domain.models import SentimentResult


def render_sentiment_input():
    """Render input box và nút phân tích"""
    st.subheader("📝 Nhập câu cần phân loại")
    
    # Text input
    text = st.text_area(
        "Nhập câu tiếng Việt:",
        height=100,
        placeholder="Ví dụ: Hôm nay trời đẹp lắm, tôi cảm thấy rất vui...",
        key="input_text"
    )
    
    # Nút phân tích
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        analyze_btn = st.button("Phân loại", type="primary", use_container_width=True)
    
    return text, analyze_btn


def render_sentiment_result(result: SentimentResult, service_dict: dict = None):
    """Hiển thị kết quả phân tích cảm xúc"""
    st.subheader("Kết quả phân loại cảm xúc")
    
    # Map label sang màu sắc
    color_map = {
        "POSITIVE": "green",
        "NEUTRAL": "gray",
        "NEGATIVE": "red"
    }
    
    color = color_map.get(result.label, "blue")
    
    st.markdown(f"""
    <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; margin: 10px 0;">
        <h3 style="margin-top: 0;">Cảm xúc: <span style="color: {color};">{result.label}</span></h3>
        <p style="font-size: 18px;"><strong>Độ tin cậy:</strong> {result.score:.2%}</p>
        <p style="font-size: 14px; color: #666;"><strong>Nội dung:</strong> "{result.text}"</p>
    </div>""", unsafe_allow_html=True)
    
    # Hiển thị dict trả về từ service nếu có
    if service_dict:
        st.subheader("Response từ Service")
        st.json(service_dict)


def render_history_table(history: List[SentimentResult], total_count: int, current_limit: int, load_more_callback=None):
    """Hiển thị bảng lịch sử phân tích với nút Load more"""
    st.subheader("Lịch sử phân loại cảm xúc")
    
    if not history:
        st.info("Chưa có dữ liệu phân loại nào.")
        return
    
    # Hiển thị số lượng records đang hiển thị
    st.caption(f"Đang hiển thị {len(history)} / {total_count} bản ghi")
    
    # Tạo DataFrame
    data = []
    for item in history:
        data.append({
            "STT": item.id,
            "Nội dung": item.text,
            "Cảm xúc": item.label,
            "Độ tin cậy": f"{item.score:.2%}",
            "Thời gian": item.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })
    
    df = pd.DataFrame(data)
    
    # Hiển thị bảng
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "STT": st.column_config.NumberColumn("STT", width="small"),
            "Nội dung": st.column_config.TextColumn("Nội dung", width="large"),
            "Cảm xúc": st.column_config.TextColumn("Cảm xúc", width="medium"),
            "Độ tin cậy": st.column_config.TextColumn("Độ tin cậy", width="small"),
            "Thời gian": st.column_config.TextColumn("Thời gian", width="medium")
        }
    )
    
    # Nút Load more nếu còn dữ liệu
    if len(history) < total_count and load_more_callback:
        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            if st.button("Load thêm", use_container_width=True, type="secondary"):
                load_more_callback()
    
    # Thống kê
    col1, col2, col3 = st.columns(3)
    
    pos_count = sum(1 for item in history if item.label == "POSITIVE")
    neu_count = sum(1 for item in history if item.label == "NEUTRAL")
    neg_count = sum(1 for item in history if item.label == "NEGATIVE")
    
    with col1:
        st.metric("POSITIVE", pos_count)
    with col2:
        st.metric("NEUTRAL", neu_count)
    with col3:
        st.metric("NEGATIVE", neg_count)


def render_error_message(error: str):
    """Hiển thị thông báo lỗi"""
    st.error(f"{error}")


def render_success_message(message: str):
    """Hiển thị thông báo thành công"""
    st.success(f"{message}")

