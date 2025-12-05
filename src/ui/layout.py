import streamlit as st


def setup_page():
    """Cấu hình trang Streamlit"""
    st.set_page_config(
        page_title="Trợ lí phân loại cảm xúc tiếng Việt",
        layout="wide",
        initial_sidebar_state="collapsed"
    )


def render_header():
    """Render header của trang"""
    st.title("Trợ lí phân loại cảm xúc tiếng Việt")
    st.markdown("""
    <div style="padding: 10px; border-radius: 5px; background-color: #e8f4f8; margin-bottom: 20px;">
        <p style="margin: 0; font-size: 16px;">
        Ứng dụng phân loại cảm xúc cho văn bản tiếng Việt sử dụng mô hình <strong>PhoBERT</strong>.
        Hỗ trợ phát hiện 3 loại cảm xúc: <span style="color: green;">POSITIVE</span>, 
        <span style="color: gray;">NEUTRAL</span>, và <span style="color: red;">NEGATIVE</span>.
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_footer():
    """Render footer của trang"""
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 20px;">
        <p>3122560039 - Ích Trác Huy Long</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render sidebar với thông tin và cài đặt"""
    with st.sidebar:
        st.header("ℹ️ Thông tin")
        st.markdown("""
        ### Hướng dẫn sử dụng:
        1. Nhập câu tiếng Việt vào ô input
        2. Nhấn nút "Phân tích" để xem kết quả
        3. Xem lịch sử các phân tích trước đó
        
        ### Lưu ý:
        - Độ dài tối thiểu: 5 ký tự
        - Độ dài tối đa: 50 ký tự
        - Hỗ trợ tiếng Việt có dấu và không dấu
        """)
        
        st.markdown("---")
        
        # Nút xóa lịch sử
        if st.button("Xóa toàn bộ lịch sử", use_container_width=True):
            return True
        return False

