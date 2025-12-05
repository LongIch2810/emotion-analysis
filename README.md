# Ứng dụng Phân loại Cảm xúc Tiếng Việt

Ứng dụng phân loại cảm xúc cho văn bản tiếng Việt sử dụng mô hình **PhoBERT** và giao diện **Streamlit**.

## Tính năng

- Nhập và phân loại cảm xúc cho câu tiếng Việt
- Phân loại 3 loại cảm xúc: POSITIVE, NEUTRAL, NEGATIVE
- Tự động khôi phục dấu tiếng Việt cho văn bản không dấu
- Hiển thị bảng lịch sử các câu đã phân loại với tính năng "Load thêm"
- Lưu trữ dữ liệu vào SQLite database
- Thống kê số lượng các loại cảm xúc
- Preload và cache models để tăng tốc độ xử lý

## Cài đặt

### 1. Clone repository

```bash
git clone <repository-url>
cd emotion-analysis
```

### 2. Cài đặt các thư viện cần thiết

```bash
pip install -r requirements.txt
```

### 3. Chạy ứng dụng

```bash
streamlit run app.py
```

Ứng dụng sẽ mở tại địa chỉ: `http://localhost:8501`

### Lưu ý về Models

- **Lần chạy đầu tiên**: Models sẽ được tải về từ HuggingFace (khoảng 1-2GB), mất 1-3 phút tùy vào tốc độ mạng
- **Lần chạy tiếp theo**: Models được load từ cache cục bộ, chỉ mất 10-30 giây
- **Trong phiên làm việc**: Models được cache trong memory, phân tích rất nhanh (< 1 giây)
- Ứng dụng sẽ tự động preload cả 2 models khi khởi động để đảm bảo UX tốt nhất

## Cấu trúc thư mục

```
emotion-analysis/
├── app.py                          # Entry point của ứng dụng
├── requirements.txt                # Các thư viện cần thiết
├── README.md                       # Tài liệu hướng dẫn
├── selected_tags_names.txt         # File tags cho accent restoration model
├── data/                           # Thư mục chứa database (tự động tạo)
│   └── sentiments.db               # SQLite database
└── src/
    ├── config/                     # Cấu hình
    │   ├── __init__.py
    │   └── settings.py             # Các thiết lập hệ thống
    ├── domain/                     # Domain models
    │   ├── __init__.py
    │   └── models.py               # SentimentResult model
    ├── nlp/                        # Natural Language Processing
    │   ├── __init__.py
    │   ├── accent_restorer.py      # Khôi phục dấu tiếng Việt
    │   ├── pipeline.py             # Pipeline phân loại cảm xúc
    │   ├── preprocessing.py        # Tiền xử lý văn bản
    │   └── model_loader.py         # Preload và cache models
    ├── services/                   # Business logic
    │   ├── __init__.py
    │   └── sentiment_service.py    # Service phân loại cảm xúc
    ├── storage/                    # Data persistence
    │   ├── __init__.py
    │   ├── db.py                   # Database connection
    │   └── sentiment_repo.py       # Repository pattern
    └── ui/                         # User Interface
        ├── __init__.py
        ├── components.py           # UI components (sử dụng pandas)
        ├── layout.py               # Layout templates
        └── pages.py                # Page logic
```

## Sử dụng

1. **Nhập câu cần phân loại**: Nhập câu tiếng Việt vào ô text area (hỗ trợ cả có dấu và không dấu)
2. **Phân loại**: Nhấn nút "Phân loại" để xem kết quả
3. **Xem kết quả**:
   - Xem cảm xúc được phân loại (POSITIVE/NEUTRAL/NEGATIVE)
   - Xem độ tin cậy của kết quả
   - Xem response JSON từ service
4. **Xem lịch sử**:
   - Cuộn xuống để xem bảng lịch sử các câu đã phân loại
   - Nhấn nút "Load thêm" để tải thêm dữ liệu (mỗi lần thêm 20 records)
5. **Xóa lịch sử**: Sử dụng nút "Xóa toàn bộ lịch sử" trong sidebar

## Cấu hình

Các thiết lập có thể thay đổi trong file `src/config/settings.py`:

- `SENTIMENT_MODEL_NAME`: Tên model PhoBERT (mặc định: "wonrax/phobert-base-vietnamese-sentiment")
- `ACCENT_MODEL_NAME`: Tên model khôi phục dấu (mặc định: "peterhung/vietnamese-accent-marker-xlm-Roberta")
- `NEUTRAL_THRESHOLD`: Ngưỡng phân loại cảm xúc trung lập (0.5)
- `DB_PATH`: Đường dẫn database (mặc định: "data/sentiments.db")
- `MAX_TEXT_LEN`: Độ dài tối đa của câu (50 ký tự)
- `MIN_TEXT_LEN`: Độ dài tối thiểu của câu (5 ký tự)
- `SENTIMENT_LABELS`: Mapping từ POS/NEU/NEG sang POSITIVE/NEUTRAL/NEGATIVE

### Công nghệ sử dụng

### Core Libraries

- **Transformers** (4.40.2): Thư viện xử lý NLP, load models từ HuggingFace
- **PyTorch** (2.2.1): Deep learning framework cho models
- **Streamlit** (1.33.0): Framework tạo web app

### NLP Libraries

- **underthesea** (6.8.4): Xử lý tiếng Việt (word tokenization)
- **sentencepiece** (0.2.0): Tokenization cho models
- **unidecode** (1.3.8): Xử lý Unicode

### Data & UI

- **Pandas** (2.0.3): Xử lý và hiển thị dữ liệu trong bảng lịch sử
- **SQLite**: Database lưu trữ kết quả phân loại

### Models

- **PhoBERT** (wonrax/phobert-base-vietnamese-sentiment): Model phân loại cảm xúc tiếng Việt
- **XLM-Roberta** (peterhung/vietnamese-accent-marker-xlm-Roberta): Model khôi phục dấu tiếng Việt

### Features

- **Hỗ trợ**: Tiếng Việt có dấu và không dấu
- **Auto Accent Restoration**: Tự động khôi phục dấu cho văn bản không dấu
- **Text Normalization**: Chuẩn hóa văn bản (lowercase, remove extra spaces)
- **Validation**: Kiểm tra độ dài văn bản (5-50 ký tự)
