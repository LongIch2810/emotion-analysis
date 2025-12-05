import streamlit as st
from src.nlp.pipeline import get_sentiment_pipeline
from src.nlp.accent_restorer import load_trained_transformer_model


def load_sentiment_model():
    """
    Cache sentiment model sử dụng st.cache_resource
    Model sẽ được load 1 lần duy nhất và cache lại
    """
    pipeline = get_sentiment_pipeline()
    return pipeline


def load_accent_model():
    """
    Cache accent restoration model sử dụng st.cache_resource
    Model và tokenizer sẽ được load 1 lần duy nhất và cache lại
    """
    model, tokenizer = load_trained_transformer_model()
    return model, tokenizer


def preload_all_models():
    """
    Preload tất cả models cần thiết và cache chúng
    Hàm này sẽ được gọi khi khởi động app
    """
    try:
        # Load sentiment model với progress
        with st.spinner("Đang tải mô hình phân loại cảm xúc..."):
            sentiment_pipeline = load_sentiment_model()
        
        # Load accent model với progress
        with st.spinner("Đang tải mô hình khôi phục dấu tiếng Việt..."):
            accent_model, accent_tokenizer = load_accent_model()
        
        return True
    except Exception as e:
        st.error(f"Lỗi khi tải models: {str(e)}")
        return False


def ensure_models_loaded():
    """
    Đảm bảo models đã được load trước khi sử dụng app
    Sử dụng session_state để chỉ hiển thị loading screen 1 lần
    """
    # Kiểm tra xem đã load models chưa
    if 'models_loaded' not in st.session_state:
        st.session_state.models_loaded = False
    
    if not st.session_state.models_loaded:
        # Hiển thị loading screen
        st.info("🚀 Khởi động ứng dụng lần đầu. Đang tải models...")
        
        success = preload_all_models()
        
        if success:
            st.session_state.models_loaded = True
            st.success("Tất cả models đã sẵn sàng!")
            st.balloons()
            # Rerun để ẩn loading screen
            st.rerun()
        else:
            st.error("Không thể load models. Vui lòng kiểm tra kết nối internet và thử lại.")
            st.stop()
    
    return st.session_state.models_loaded

