# Flowchart - Hệ thống Phân loại Cảm xúc Tiếng Việt

## 1. Luồng Khởi động Ứng dụng

```mermaid
flowchart TD
    Start([Khởi động app.py]) --> PreloadModels[Preload Models<br/>model_loader.py]
    PreloadModels --> CheckCache{Models đã<br/>cache?}
    CheckCache -->|Có| LoadFromCache[Load từ cache<br/>10-30s]
    CheckCache -->|Không| DownloadModels[Download từ HuggingFace<br/>1-3 phút]
    DownloadModels --> CacheModels[Cache models]
    LoadFromCache --> ModelsReady[Models sẵn sàng]
    CacheModels --> ModelsReady
    ModelsReady --> InitDB[Khởi tạo Database<br/>db.py]
    InitDB --> InitService[Khởi tạo SentimentService]
    InitService --> RenderUI[Render UI<br/>pages.py]
    RenderUI --> Ready([Ứng dụng sẵn sàng])
```

## 2. Luồng Phân tích Cảm xúc (Main Flow)

```mermaid
flowchart TD
    Start([User nhập text]) --> Input[Text Input<br/>components.py]
    Input --> ClickAnalyze{User click<br/>Phân loại?}
    ClickAnalyze -->|Không| Wait[Chờ input]
    Wait --> Input
    ClickAnalyze -->|Có| ValidateEmpty{Text có<br/>rỗng?}
    ValidateEmpty -->|Có| ErrorEmpty[Hiển thị lỗi:<br/>Vui lòng nhập nội dung]
    ErrorEmpty --> Input
    ValidateEmpty -->|Không| CallService[Gọi SentimentService<br/>analyze_sentiment]
    
    CallService --> Validate[Validate Text<br/>preprocessing.py]
    Validate --> CheckLength{Độ dài<br/>hợp lệ?}
    CheckLength -->|Không| ErrorLength[Trả về lỗi:<br/>5-50 ký tự]
    ErrorLength --> ShowError[Hiển thị lỗi]
    ShowError --> Input
    
    CheckLength -->|Có| Normalize[Normalize Text<br/>lowercase, trim spaces]
    Normalize --> CheckAccent{Text có<br/>dấu?}
    CheckAccent -->|Không| RestoreAccent[Khôi phục dấu<br/>accent_restorer.py<br/>XLM-Roberta model]
    CheckAccent -->|Có| TextReady[Text đã chuẩn hóa]
    RestoreAccent --> TextReady
    
    TextReady --> Predict[Phân loại cảm xúc<br/>pipeline.py<br/>PhoBERT model]
    Predict --> GetResult[Nhận kết quả:<br/>label + score]
    GetResult --> ConvertLabel[Convert label<br/>POS→POSITIVE<br/>NEU→NEUTRAL<br/>NEG→NEGATIVE]
    ConvertLabel --> CreateModel[Tạo SentimentResult<br/>models.py]
    CreateModel --> SaveDB[Lưu vào Database<br/>sentiment_repo.py]
    SaveDB --> ReturnResult[Trả về kết quả]
    ReturnResult --> DisplayResult[Hiển thị kết quả<br/>components.py]
    DisplayResult --> ShowSuccess[Hiển thị thông báo<br/>thành công]
    ShowSuccess --> UpdateHistory[Cập nhật bảng<br/>lịch sử]
    UpdateHistory --> End([Hoàn thành])
```

## 3. Luồng Xem Lịch sử

```mermaid
flowchart TD
    Start([Trang chủ]) --> LoadHistory[Load lịch sử<br/>get_history<br/>limit=20]
    LoadHistory --> QueryDB[Query Database<br/>sentiment_repo.py<br/>ORDER BY created_at DESC]
    QueryDB --> GetCount[Lấy tổng số records<br/>count_all]
    GetCount --> RenderTable[Render bảng lịch sử<br/>components.py]
    RenderTable --> CheckMore{Còn dữ liệu<br/>để load?}
    CheckMore -->|Không| HideButton[Ẩn nút Load thêm]
    CheckMore -->|Có| ShowButton[Hiển thị nút Load thêm]
    ShowButton --> ClickLoad{User click<br/>Load thêm?}
    ClickLoad -->|Không| Wait[Chờ]
    ClickLoad -->|Có| IncreaseLimit[Tăng limit +20]
    IncreaseLimit --> LoadHistory
    HideButton --> End([Kết thúc])
    Wait --> End
```

## 4. Luồng Xóa Lịch sử

```mermaid
flowchart TD
    Start([User mở Sidebar]) --> ShowSidebar[Hiển thị Sidebar<br/>layout.py]
    ShowSidebar --> ShowStats[Hiển thị thống kê<br/>số lượng cảm xúc]
    ShowStats --> ShowButton[Hiển thị nút<br/>Xóa toàn bộ lịch sử]
    ShowButton --> ClickDelete{User click<br/>Xóa?}
    ClickDelete -->|Không| Wait[Chờ]
    ClickDelete -->|Có| CallService[Gọi clear_history<br/>sentiment_service.py]
    CallService --> DeleteDB[Xóa tất cả records<br/>sentiment_repo.py<br/>DELETE FROM sentiments]
    DeleteDB --> ResetLimit[Reset history_limit = 20]
    ResetLimit --> ShowSuccess[Hiển thị thông báo<br/>thành công]
    ShowSuccess --> Rerun[Rerun trang]
    Rerun --> End([Làm mới giao diện])
    Wait --> End
```

## 5. Kiến trúc Hệ thống (System Architecture)

```mermaid
flowchart TB
    subgraph UI["🎨 UI Layer (Streamlit)"]
        Pages[pages.py<br/>Main Page Logic]
        Layout[layout.py<br/>Header, Footer, Sidebar]
        Components[components.py<br/>Input, Result, Table]
    end
    
    subgraph Service["⚙️ Service Layer"]
        SentimentService[sentiment_service.py<br/>Business Logic]
    end
    
    subgraph NLP["🧠 NLP Layer"]
        Pipeline[pipeline.py<br/>PhoBERT Model<br/>Sentiment Classification]
        AccentRestorer[accent_restorer.py<br/>XLM-Roberta Model<br/>Accent Restoration]
        Preprocessing[preprocessing.py<br/>Normalize & Validate]
        ModelLoader[model_loader.py<br/>Preload & Cache Models]
    end
    
    subgraph Domain["📦 Domain Layer"]
        Models[models.py<br/>SentimentResult]
    end
    
    subgraph Storage["💾 Storage Layer"]
        Repo[sentiment_repo.py<br/>Repository Pattern]
        DB[db.py<br/>SQLite Connection]
        Database[(sentiments.db<br/>SQLite Database)]
    end
    
    subgraph Config["⚙️ Config"]
        Settings[settings.py<br/>App Configuration]
    end
    
    Pages --> Layout
    Pages --> Components
    Pages --> SentimentService
    
    SentimentService --> Pipeline
    SentimentService --> AccentRestorer
    SentimentService --> Preprocessing
    SentimentService --> Models
    SentimentService --> Repo
    
    Pipeline --> ModelLoader
    AccentRestorer --> ModelLoader
    
    Repo --> DB
    DB --> Database
    
    SentimentService -.-> Settings
    Pipeline -.-> Settings
    AccentRestorer -.-> Settings
    DB -.-> Settings
```

## 6. Luồng Dữ liệu Chi tiết

```mermaid
sequenceDiagram
    actor User
    participant UI as UI Layer
    participant Service as SentimentService
    participant Preprocess as Preprocessing
    participant Accent as AccentRestorer
    participant Pipeline as SentimentPipeline
    participant Repo as Repository
    participant DB as Database
    
    User->>UI: Nhập text và click Phân loại
    UI->>Service: analyze_sentiment(text)
    
    Service->>Preprocess: validate_text(text)
    Preprocess-->>Service: error hoặc None
    
    alt Text không hợp lệ
        Service-->>UI: {"error": "message"}
        UI-->>User: Hiển thị lỗi
    else Text hợp lệ
        Service->>Preprocess: normalize_text(text)
        Preprocess-->>Service: normalized_text
        
        Service->>Accent: restore_accents(text)
        Accent-->>Service: text_with_accents
        
        Service->>Pipeline: predict_sentiment(text)
        Pipeline-->>Service: [{"label": "POS", "score": 0.95}]
        
        Service->>Service: Convert label (POS→POSITIVE)
        Service->>Service: Tạo SentimentResult
        
        Service->>Repo: save(sentiment)
        Repo->>DB: INSERT INTO sentiments
        DB-->>Repo: sentiment_id
        Repo-->>Service: sentiment_id
        
        Service-->>UI: {"text": "...", "sentiment": "POSITIVE"}
        UI->>Service: get_history(limit=1)
        Service->>Repo: get_all(limit=1)
        Repo->>DB: SELECT * FROM sentiments
        DB-->>Repo: [SentimentResult]
        Repo-->>Service: [SentimentResult]
        Service-->>UI: [SentimentResult]
        UI-->>User: Hiển thị kết quả + thông báo thành công
    end
```

## 7. Cấu trúc Module và Dependencies

```mermaid
graph LR
    subgraph Entry
        App[app.py]
    end
    
    subgraph UI_Module[src/ui]
        Pages[pages.py]
        Layout[layout.py]
        Components[components.py]
    end
    
    subgraph Service_Module[src/services]
        SentimentService[sentiment_service.py]
    end
    
    subgraph NLP_Module[src/nlp]
        Pipeline[pipeline.py]
        AccentRestorer[accent_restorer.py]
        Preprocessing[preprocessing.py]
        ModelLoader[model_loader.py]
    end
    
    subgraph Domain_Module[src/domain]
        Models[models.py]
    end
    
    subgraph Storage_Module[src/storage]
        Repo[sentiment_repo.py]
        DB[db.py]
    end
    
    subgraph Config_Module[src/config]
        Settings[settings.py]
    end
    
    App --> Pages
    Pages --> Layout
    Pages --> Components
    Pages --> SentimentService
    Pages --> DB
    Pages --> ModelLoader
    
    SentimentService --> Pipeline
    SentimentService --> Preprocessing
    SentimentService --> AccentRestorer
    SentimentService --> Models
    SentimentService --> Repo
    SentimentService --> Settings
    
    Pipeline --> Settings
    Pipeline --> ModelLoader
    AccentRestorer --> Settings
    AccentRestorer --> ModelLoader
    
    Repo --> DB
    Repo --> Models
    DB --> Settings
```

## 8. Flowchart Xử lý Thành công (Success Flow)

```mermaid
flowchart TD
    Start([Nhận request phân tích]) --> ValidateSuccess{Validation<br/>thành công?}
    ValidateSuccess -->|Có| NormalizeText[Normalize text<br/>lowercase + trim]
    NormalizeText --> RestoreAccent[Restore accents<br/>XLM-Roberta]
    RestoreAccent --> PredictSentiment[Predict sentiment<br/>PhoBERT]
    PredictSentiment --> ReceiveResult[Nhận kết quả:<br/>label: POS/NEU/NEG<br/>score: 0.0-1.0]
    ReceiveResult --> ConvertLabel[Convert label<br/>sang readable format]
    ConvertLabel --> CreateObject[Tạo SentimentResult object<br/>id, text, label, score, timestamp]
    CreateObject --> SaveToDB[Lưu vào SQLite<br/>INSERT INTO sentiments]
    SaveToDB --> GetID[Nhận sentiment_id<br/>từ database]
    GetID --> ReturnSuccess[Return success response<br/>text + sentiment]
    ReturnSuccess --> DisplayUI[UI hiển thị kết quả]
    DisplayUI --> ShowBadge[Hiển thị badge<br/>POSITIVE/NEUTRAL/NEGATIVE]
    ShowBadge --> ShowScore[Hiển thị confidence score<br/>với progress bar]
    ShowScore --> ShowJSON[Hiển thị response JSON<br/>trong expander]
    ShowJSON --> ShowSuccessMsg[Hiển thị success message<br/>màu xanh]
    ShowSuccessMsg --> RefreshHistory[Refresh bảng lịch sử<br/>hiển thị record mới]
    RefreshHistory --> End([Hoàn thành thành công])
```

## 9. Flowchart Xử lý Lỗi (Error Handling Flow)

```mermaid
flowchart TD
    Start([Nhận request]) --> CheckEmpty{Text có<br/>rỗng?}
    CheckEmpty -->|Có| ErrorEmpty[Error: Vui lòng nhập nội dung]
    ErrorEmpty --> DisplayErrorEmpty[UI hiển thị error message<br/>màu đỏ]
    DisplayErrorEmpty --> EndEmpty([Dừng xử lý])
    
    CheckEmpty -->|Không| CheckLength{Độ dài<br/>5-50 ký tự?}
    CheckLength -->|Không| ErrorLength[Error: Text phải từ 5-50 ký tự]
    ErrorLength --> DisplayErrorLength[UI hiển thị error message<br/>màu đỏ]
    DisplayErrorLength --> EndLength([Dừng xử lý])
    
    CheckLength -->|Có| TryNormalize[Try: Normalize text]
    TryNormalize --> CatchNormalize{Exception?}
    CatchNormalize -->|Có| ErrorNormalize[Error: Lỗi normalize text]
    ErrorNormalize --> DisplayErrorNormalize[UI hiển thị error]
    DisplayErrorNormalize --> EndNormalize([Dừng xử lý])
    
    CatchNormalize -->|Không| TryAccent[Try: Restore accents]
    TryAccent --> CatchAccent{Exception?}
    CatchAccent -->|Có| ErrorAccent[Error: Lỗi khôi phục dấu]
    ErrorAccent --> DisplayErrorAccent[UI hiển thị error]
    DisplayErrorAccent --> EndAccent([Dừng xử lý])
    
    CatchAccent -->|Không| TryPredict[Try: Predict sentiment]
    TryPredict --> CatchPredict{Exception?}
    CatchPredict -->|Có| ErrorPredict[Error: Lỗi phân tích cảm xúc]
    ErrorPredict --> DisplayErrorPredict[UI hiển thị error]
    DisplayErrorPredict --> EndPredict([Dừng xử lý])
    
    CatchPredict -->|Không| TrySave[Try: Save to database]
    TrySave --> CatchSave{Exception?}
    CatchSave -->|Có| ErrorSave[Error: Lỗi lưu database]
    ErrorSave --> DisplayErrorSave[UI hiển thị error]
    DisplayErrorSave --> EndSave([Dừng xử lý])
    
    CatchSave -->|Không| Success[Xử lý thành công]
    Success --> EndSuccess([Tiếp tục success flow])
```

## 10. Kiến trúc Tổng quan Hệ thống (High-Level Architecture)

```mermaid
flowchart TB
    subgraph Client["👤 CLIENT LAYER"]
        Browser[Web Browser<br/>localhost:8501]
    end
    
    subgraph Streamlit["🌐 STREAMLIT SERVER"]
        StreamlitApp[Streamlit Application<br/>app.py]
    end
    
    subgraph Presentation["🎨 PRESENTATION LAYER"]
        direction TB
        Pages[Pages<br/>Main page logic]
        Layout[Layout<br/>UI structure]
        Components[Components<br/>Reusable widgets]
    end
    
    subgraph Business["⚙️ BUSINESS LAYER"]
        direction TB
        Service[SentimentService<br/>Business logic<br/>Orchestration]
    end
    
    subgraph AI["🧠 AI/ML LAYER"]
        direction TB
        subgraph Models["Pre-trained Models"]
            PhoBERT[PhoBERT<br/>wonrax/phobert-base-vietnamese-sentiment<br/>Sentiment Classification]
            XLMRoberta[XLM-Roberta<br/>peterhung/vietnamese-accent-marker<br/>Accent Restoration]
        end
        
        subgraph Processing["Text Processing"]
            Pipeline[Sentiment Pipeline<br/>Tokenization + Prediction]
            AccentRestorer[Accent Restorer<br/>Diacritic restoration]
            Preprocessing[Preprocessing<br/>Validation + Normalization]
        end
        
        ModelLoader[Model Loader<br/>Cache & Preload]
    end
    
    subgraph Data["💾 DATA LAYER"]
        direction TB
        Repo[Repository<br/>Data access pattern]
        DBConn[Database Connection<br/>SQLite connector]
        Database[(SQLite Database<br/>sentiments.db<br/>Table: sentiments)]
    end
    
    subgraph Domain["📦 DOMAIN LAYER"]
        Models_Domain[Domain Models<br/>SentimentResult<br/>Business entities]
    end
    
    subgraph Config["⚙️ CONFIGURATION"]
        Settings[Settings<br/>App configuration<br/>Model names<br/>Thresholds<br/>DB path]
    end
    
    subgraph External["☁️ EXTERNAL SERVICES"]
        HuggingFace[HuggingFace Hub<br/>Model repository<br/>Download models]
    end
    
    Browser <-->|HTTP| StreamlitApp
    StreamlitApp --> Pages
    Pages --> Layout
    Pages --> Components
    Pages --> Service
    
    Service --> Pipeline
    Service --> AccentRestorer
    Service --> Preprocessing
    Service --> Repo
    Service --> Models_Domain
    
    Pipeline --> PhoBERT
    AccentRestorer --> XLMRoberta
    Pipeline --> ModelLoader
    AccentRestorer --> ModelLoader
    
    ModelLoader -.->|First time| HuggingFace
    ModelLoader -.->|Cache| PhoBERT
    ModelLoader -.->|Cache| XLMRoberta
    
    Repo --> DBConn
    DBConn --> Database
    
    Service -.->|Read config| Settings
    Pipeline -.->|Read config| Settings
    AccentRestorer -.->|Read config| Settings
    DBConn -.->|Read config| Settings
    
    style Client fill:#e1f5ff
    style Streamlit fill:#fff4e1
    style Presentation fill:#f0e1ff
    style Business fill:#e1ffe1
    style AI fill:#ffe1e1
    style Data fill:#ffe1f5
    style Domain fill:#f5ffe1
    style Config fill:#e1e1e1
    style External fill:#fff9e1
```

## 11. Flowchart Xử lý NLP - Phân tích Cảm xúc (NLP Processing Pipeline)

```mermaid
flowchart TD
    Start([Input: Raw text]) --> Step1[BƯỚC 1: VALIDATION<br/>preprocessing.py]
    
    Step1 --> Check1{Text length<br/>5-50 chars?}
    Check1 -->|Không| Error1[Return error:<br/>Text phải từ 5-50 ký tự]
    Error1 --> EndError([Kết thúc với lỗi])
    
    Check1 -->|Có| Step2[BƯỚC 2: NORMALIZATION<br/>preprocessing.py]
    Step2 --> Normalize1[Convert to lowercase]
    Normalize1 --> Normalize2[Remove extra spaces]
    Normalize2 --> Normalize3[Strip leading/trailing spaces]
    Normalize3 --> NormalizedText[Normalized text]
    
    NormalizedText --> Step3[BƯỚC 3: ACCENT DETECTION<br/>accent_restorer.py]
    Step3 --> CheckAccent{Text có<br/>dấu tiếng Việt?}
    
    CheckAccent -->|Có| SkipRestore[Skip accent restoration]
    SkipRestore --> TextReady[Text ready for analysis]
    
    CheckAccent -->|Không| Step4[BƯỚC 4: ACCENT RESTORATION<br/>accent_restorer.py]
    Step4 --> LoadAccentModel[Load XLM-Roberta model<br/>peterhung/vietnamese-accent-marker]
    LoadAccentModel --> TokenizeAccent[Tokenize text<br/>SentencePiece tokenizer]
    TokenizeAccent --> PredictAccent[Predict diacritics<br/>Character-level prediction]
    PredictAccent --> RestoreAccent[Restore Vietnamese accents<br/>á, à, ả, ã, ạ, ă, ắ, ằ, ẳ, ẵ, ặ, â, ấ, ầ, ẩ, ẫ, ậ...]
    RestoreAccent --> TextReady
    
    TextReady --> Step5[BƯỚC 5: SENTIMENT ANALYSIS<br/>pipeline.py]
    Step5 --> LoadSentimentModel[Load PhoBERT model<br/>wonrax/phobert-base-vietnamese-sentiment]
    LoadSentimentModel --> TokenizeSentiment[Tokenize text<br/>PhoBERT tokenizer<br/>Word segmentation]
    TokenizeSentiment --> SegmentWords[Word segmentation<br/>underthesea library<br/>Tôi yêu Việt Nam → Tôi yêu Việt_Nam]
    SegmentWords --> CreateInputIDs[Create input IDs<br/>Convert tokens to tensor]
    CreateInputIDs --> ForwardPass[Forward pass through PhoBERT<br/>12-layer transformer<br/>768 hidden dimensions]
    ForwardPass --> GetLogits[Get logits from output layer<br/>3 classes: POS, NEU, NEG]
    GetLogits --> ApplySoftmax[Apply softmax<br/>Convert to probabilities]
    ApplySoftmax --> GetPrediction[Get prediction<br/>argmax(probabilities)]
    
    GetPrediction --> Step6[BƯỚC 6: POST-PROCESSING]
    Step6 --> ExtractLabel[Extract label<br/>POS/NEU/NEG]
    ExtractLabel --> ExtractScore[Extract confidence score<br/>0.0 - 1.0]
    ExtractScore --> ConvertLabel[Convert label<br/>POS → POSITIVE<br/>NEU → NEUTRAL<br/>NEG → NEGATIVE]
    
    ConvertLabel --> Step7[BƯỚC 7: CREATE RESULT OBJECT]
    Step7 --> CreateResult[Create SentimentResult<br/>text: str<br/>label: str<br/>score: float<br/>created_at: datetime]
    
    CreateResult --> Output([Output: SentimentResult])
    
    style Step1 fill:#e3f2fd
    style Step2 fill:#f3e5f5
    style Step3 fill:#e8f5e9
    style Step4 fill:#fff3e0
    style Step5 fill:#fce4ec
    style Step6 fill:#f1f8e9
    style Step7 fill:#e0f2f1
```

## 12. Chi tiết Xử lý NLP - Accent Restoration

```mermaid
flowchart TD
    Start([Input: Text không dấu<br/>Vi du: Toi yeu Viet Nam]) --> LoadModel[Load XLM-Roberta model<br/>Model size: ~500MB]
    
    LoadModel --> Tokenize[Tokenize input<br/>SentencePiece tokenizer]
    Tokenize --> TokenList[Token list:<br/>['▁Toi', '▁yeu', '▁Viet', '▁Nam']]
    
    TokenList --> ConvertIDs[Convert to input IDs<br/>Vocabulary mapping]
    ConvertIDs --> InputTensor[Input tensor<br/>shape: [batch_size, seq_length]]
    
    InputTensor --> AddSpecial[Add special tokens<br/>[CLS] tokens [SEP]]
    AddSpecial --> CreateMask[Create attention mask<br/>1 for real tokens, 0 for padding]
    
    CreateMask --> ForwardPass[Forward pass<br/>XLM-Roberta transformer<br/>12 layers, 768 hidden dims]
    
    ForwardPass --> CharLevel[Character-level prediction<br/>For each character position]
    CharLevel --> PredictDiacritic[Predict diacritic mark<br/>Classes: none, acute, grave, hook, tilde, dot]
    
    PredictDiacritic --> ApplyDiacritics[Apply diacritics to characters<br/>o → ó, ò, ỏ, õ, ọ<br/>a → á, à, ả, ã, ạ<br/>e → é, è, ẻ, ẽ, ẹ<br/>u → ú, ù, ủ, ũ, ụ<br/>i → í, ì, ỉ, ĩ, ị]
    
    ApplyDiacritics --> HandleComplex[Handle complex vowels<br/>ă → ắ, ằ, ẳ, ẵ, ặ<br/>â → ấ, ầ, ẩ, ẫ, ậ<br/>ê → ế, ề, ể, ễ, ệ<br/>ô → ố, ồ, ổ, ỗ, ộ<br/>ơ → ớ, ờ, ở, ỡ, ợ<br/>ư → ứ, ừ, ử, ữ, ự]
    
    HandleComplex --> Reconstruct[Reconstruct text with accents]
    Reconstruct --> Output([Output: Text có dấu<br/>Ví dụ: Tôi yêu Việt Nam])
    
    style Start fill:#fff3e0
    style Output fill:#e8f5e9
```

## 13. Chi tiết Xử lý NLP - Sentiment Classification

```mermaid
flowchart TD
    Start([Input: Text có dấu<br/>Ví dụ: Tôi yêu Việt Nam]) --> LoadModel[Load PhoBERT model<br/>Model size: ~400MB<br/>Pre-trained on Vietnamese corpus]
    
    LoadModel --> WordSeg[Word segmentation<br/>underthesea library]
    WordSeg --> SegResult[Segmented text:<br/>Tôi yêu Việt_Nam]
    
    SegResult --> Tokenize[Tokenize with PhoBERT tokenizer<br/>BPE tokenization]
    Tokenize --> TokenList[Token list:<br/>['Tôi', 'yêu', 'Việt_Nam']]
    
    TokenList --> ConvertIDs[Convert to input IDs<br/>Vocabulary: 64,000 tokens]
    ConvertIDs --> InputTensor[Input tensor<br/>shape: [1, seq_length]]
    
    InputTensor --> AddSpecial[Add special tokens<br/>[CLS] text [SEP]]
    AddSpecial --> CreateMask[Create attention mask<br/>1 for tokens, 0 for padding]
    CreateMask --> CreateTypeIDs[Create token type IDs<br/>All 0s for single sequence]
    
    CreateTypeIDs --> Embedding[Embedding layer<br/>Token + Position + Segment embeddings]
    Embedding --> EmbedVector[Embedded vectors<br/>shape: [1, seq_length, 768]]
    
    EmbedVector --> Encoder[PhoBERT Encoder<br/>12 transformer layers]
    
    Encoder --> Layer1[Layer 1: Self-attention + FFN]
    Layer1 --> Layer2[Layer 2: Self-attention + FFN]
    Layer2 --> Layer3[Layer 3: Self-attention + FFN]
    Layer3 --> MoreLayers[...]
    MoreLayers --> Layer12[Layer 12: Self-attention + FFN]
    
    Layer12 --> CLSToken[Extract [CLS] token output<br/>shape: [1, 768]]
    CLSToken --> Classifier[Classification head<br/>Linear layer: 768 → 3]
    
    Classifier --> Logits[Logits for 3 classes<br/>POS: 2.5<br/>NEU: -1.2<br/>NEG: -0.8]
    
    Logits --> Softmax[Apply softmax<br/>Convert to probabilities]
    Softmax --> Probs[Probabilities:<br/>POS: 0.92<br/>NEU: 0.04<br/>NEG: 0.04]
    
    Probs --> ArgMax[Get argmax<br/>Highest probability class]
    ArgMax --> Result[Result:<br/>label: POS<br/>score: 0.92]
    
    Result --> Convert[Convert label<br/>POS → POSITIVE]
    Convert --> Output([Output:<br/>label: POSITIVE<br/>score: 0.92])
    
    style Start fill:#e3f2fd
    style Output fill:#e8f5e9
    style Encoder fill:#fce4ec
```

## Giải thích các thành phần chính:

### 1. **UI Layer** (Streamlit)
- `pages.py`: Điều phối logic trang chính, xử lý events
- `layout.py`: Quản lý layout (header, footer, sidebar)
- `components.py`: Các component UI tái sử dụng

### 2. **Service Layer**
- `sentiment_service.py`: Business logic, orchestrate các NLP operations và storage

### 3. **NLP Layer**
- `pipeline.py`: PhoBERT model cho sentiment classification
- `accent_restorer.py`: XLM-Roberta model cho accent restoration
- `preprocessing.py`: Validate và normalize text
- `model_loader.py`: Preload và cache models

### 4. **Domain Layer**
- `models.py`: Domain models (SentimentResult)

### 5. **Storage Layer**
- `sentiment_repo.py`: Repository pattern cho data access
- `db.py`: SQLite connection management

### 6. **Config Layer**
- `settings.py`: Centralized configuration

## Tổng kết các Flowchart:

1. **Flowchart 1-4**: Các luồng chức năng chính (khởi động, phân tích, xem lịch sử, xóa)
2. **Flowchart 5**: Kiến trúc hệ thống theo layers
3. **Flowchart 6**: Sequence diagram cho data flow
4. **Flowchart 7**: Module dependencies
5. **Flowchart 8**: Success flow chi tiết
6. **Flowchart 9**: Error handling flow chi tiết
7. **Flowchart 10**: High-level architecture tổng quan
8. **Flowchart 11**: NLP processing pipeline đầy đủ
9. **Flowchart 12**: Chi tiết accent restoration
10. **Flowchart 13**: Chi tiết sentiment classification


## 14. Sơ đồ Khối - Giải pháp Triển khai NLP Phân tích Cảm xúc

```mermaid
flowchart TB
    subgraph Input["📥 INPUT LAYER"]
        UserInput[User Input<br/>Vietnamese Text<br/>Có dấu hoặc không dấu]
    end
    
    subgraph Validation["✅ VALIDATION LAYER"]
        TextValidation[Text Validation<br/>preprocessing.py]
        LengthCheck{Length Check<br/>5-50 characters}
        EmptyCheck{Empty Check}
    end
    
    subgraph Preprocessing["🔧 PREPROCESSING LAYER"]
        Normalization[Text Normalization<br/>• Lowercase conversion<br/>• Whitespace trimming<br/>• Special char handling]
        AccentDetection{Accent Detection<br/>Has Vietnamese<br/>diacritics?}
    end
    
    subgraph AccentRestoration["🔤 ACCENT RESTORATION MODULE"]
        direction TB
        AccentModel[XLM-Roberta Model<br/>peterhung/vietnamese-accent-marker]
        AccentTokenizer[SentencePiece Tokenizer<br/>Subword tokenization]
        AccentPredictor[Diacritic Predictor<br/>Character-level classification<br/>6 classes: none, acute, grave,<br/>hook, tilde, dot]
        AccentReconstructor[Text Reconstructor<br/>Apply diacritics to base chars]
        
        AccentModel --> AccentTokenizer
        AccentTokenizer --> AccentPredictor
        AccentPredictor --> AccentReconstructor
    end
    
    subgraph SentimentAnalysis["🧠 SENTIMENT ANALYSIS MODULE"]
        direction TB
        SentimentModel[PhoBERT Model<br/>wonrax/phobert-base-vietnamese-sentiment<br/>Pre-trained on 20GB Vietnamese corpus]
        WordSegmentation[Word Segmentation<br/>underthesea library<br/>Compound word detection]
        SentimentTokenizer[PhoBERT Tokenizer<br/>BPE tokenization<br/>64K vocabulary]
        TransformerEncoder[Transformer Encoder<br/>12 layers × 768 dimensions<br/>12 attention heads<br/>3072 FFN dimensions]
        ClassificationHead[Classification Head<br/>Linear: 768 → 3<br/>Softmax activation]
        
        SentimentModel --> WordSegmentation
        WordSegmentation --> SentimentTokenizer
        SentimentTokenizer --> TransformerEncoder
        TransformerEncoder --> ClassificationHead
    end
    
    subgraph PostProcessing["⚙️ POST-PROCESSING LAYER"]
        LabelConversion[Label Conversion<br/>POS → POSITIVE<br/>NEU → NEUTRAL<br/>NEG → NEGATIVE]
        ConfidenceScore[Confidence Score<br/>Probability: 0.0 - 1.0]
        ResultObject[Create Result Object<br/>SentimentResult<br/>• text<br/>• label<br/>• score<br/>• timestamp]
    end
    
    subgraph Persistence["💾 PERSISTENCE LAYER"]
        DatabaseSave[Save to SQLite<br/>sentiments table<br/>Repository pattern]
        HistoryManagement[History Management<br/>• Pagination<br/>• Sorting<br/>• Statistics]
    end
    
    subgraph Output["📤 OUTPUT LAYER"]
        UIDisplay[UI Display<br/>Streamlit Components<br/>• Badge<br/>• Progress bar<br/>• JSON viewer<br/>• History table]
        APIResponse[API Response<br/>JSON format<br/>text + sentiment]
    end
    
    subgraph ModelManagement["🔄 MODEL MANAGEMENT"]
        direction LR
        ModelLoader[Model Loader<br/>model_loader.py]
        CacheManager[Cache Manager<br/>Global variables<br/>Singleton pattern]
        HFDownloader[HuggingFace Downloader<br/>First-time download<br/>~1.5GB total]
        
        ModelLoader --> CacheManager
        ModelLoader -.->|First time| HFDownloader
        CacheManager -.->|Reuse| AccentModel
        CacheManager -.->|Reuse| SentimentModel
    end
    
    subgraph ErrorHandling["⚠️ ERROR HANDLING"]
        ValidationError[Validation Error<br/>Empty or invalid length]
        ProcessingError[Processing Error<br/>Normalization failure]
        ModelError[Model Error<br/>Prediction failure]
        DatabaseError[Database Error<br/>Save failure]
        
        ValidationError --> ErrorDisplay[Error Display<br/>Red message]
        ProcessingError --> ErrorDisplay
        ModelError --> ErrorDisplay
        DatabaseError --> ErrorDisplay
    end
    
    UserInput --> TextValidation
    TextValidation --> EmptyCheck
    EmptyCheck -->|Empty| ValidationError
    EmptyCheck -->|Not empty| LengthCheck
    LengthCheck -->|Invalid| ValidationError
    LengthCheck -->|Valid| Normalization
    
    Normalization --> AccentDetection
    AccentDetection -->|No accents| AccentRestoration
    AccentDetection -->|Has accents| SentimentAnalysis
    
    AccentRestoration --> AccentReconstructor
    AccentReconstructor --> SentimentAnalysis
    
    SentimentAnalysis --> ClassificationHead
    ClassificationHead --> LabelConversion
    LabelConversion --> ConfidenceScore
    ConfidenceScore --> ResultObject
    
    ResultObject --> DatabaseSave
    DatabaseSave --> HistoryManagement
    HistoryManagement --> UIDisplay
    ResultObject --> APIResponse
    
    ModelManagement -.->|Provides| AccentRestoration
    ModelManagement -.->|Provides| SentimentAnalysis
    
    style Input fill:#e3f2fd
    style Validation fill:#f3e5f5
    style Preprocessing fill:#e8f5e9
    style AccentRestoration fill:#fff3e0
    style SentimentAnalysis fill:#fce4ec
    style PostProcessing fill:#f1f8e9
    style Persistence fill:#e0f2f1
    style Output fill:#e1f5fe
    style ModelManagement fill:#fff9c4
    style ErrorHandling fill:#ffebee
```

## 15. Sơ đồ Luồng Dữ liệu NLP (Data Flow Diagram)

```mermaid
flowchart LR
    subgraph Stage1["STAGE 1: INPUT"]
        A[Raw Text<br/>Toi yeu Viet Nam]
    end
    
    subgraph Stage2["STAGE 2: VALIDATION"]
        B[Validated Text<br/>Length: 18 chars<br/>Status: Valid]
    end
    
    subgraph Stage3["STAGE 3: NORMALIZATION"]
        C[Normalized Text<br/>toi yeu viet nam<br/>lowercase, trimmed]
    end
    
    subgraph Stage4["STAGE 4: ACCENT RESTORATION"]
        D1[Tokenization<br/>['▁toi', '▁yeu', '▁viet', '▁nam']]
        D2[Diacritic Prediction<br/>Character-level marks]
        D3[Reconstruction<br/>tôi yêu việt nam]
    end
    
    subgraph Stage5["STAGE 5: WORD SEGMENTATION"]
        E[Segmented Text<br/>tôi yêu việt_nam<br/>Compound words detected]
    end
    
    subgraph Stage6["STAGE 6: TOKENIZATION"]
        F[Token IDs<br/>[101, 1234, 5678, 9012, 102]<br/>[CLS] + tokens + [SEP]]
    end
    
    subgraph Stage7["STAGE 7: EMBEDDING"]
        G[Embedded Vectors<br/>shape: [1, 5, 768]<br/>Token + Position + Segment]
    end
    
    subgraph Stage8["STAGE 8: TRANSFORMER"]
        H1[Layer 1-12<br/>Self-attention<br/>Feed-forward]
        H2[Output Vectors<br/>shape: [1, 5, 768]]
    end
    
    subgraph Stage9["STAGE 9: CLASSIFICATION"]
        I1[CLS Token<br/>shape: [1, 768]]
        I2[Logits<br/>POS: 2.5, NEU: -1.2, NEG: -0.8]
        I3[Probabilities<br/>POS: 0.92, NEU: 0.04, NEG: 0.04]
    end
    
    subgraph Stage10["STAGE 10: OUTPUT"]
        J[Final Result<br/>label: POSITIVE<br/>score: 0.92<br/>text: tôi yêu việt nam]
    end
    
    A --> B --> C --> D1 --> D2 --> D3 --> E --> F --> G --> H1 --> H2 --> I1 --> I2 --> I3 --> J
    
    style Stage1 fill:#e3f2fd
    style Stage2 fill:#f3e5f5
    style Stage3 fill:#e8f5e9
    style Stage4 fill:#fff3e0
    style Stage5 fill:#fce4ec
    style Stage6 fill:#f1f8e9
    style Stage7 fill:#e0f2f1
    style Stage8 fill:#e1f5fe
    style Stage9 fill:#fff9c4
    style Stage10 fill:#c8e6c9
```

## 16. Kiến trúc Mô hình AI/ML (AI/ML Model Architecture)

```mermaid
flowchart TB
    subgraph ModelArchitecture["🏗️ KIẾN TRÚC MÔ HÌNH"]
        direction TB
        
        subgraph AccentModel["XLM-Roberta Model (Accent Restoration)"]
            direction TB
            AM1[Input Layer<br/>Text tokens]
            AM2[Embedding Layer<br/>250K vocabulary<br/>768 dimensions]
            AM3[Transformer Blocks<br/>12 layers<br/>12 attention heads]
            AM4[Character Classifier<br/>6 diacritic classes]
            AM5[Output Layer<br/>Restored text]
            
            AM1 --> AM2 --> AM3 --> AM4 --> AM5
        end
        
        subgraph SentimentModel["PhoBERT Model (Sentiment Analysis)"]
            direction TB
            SM1[Input Layer<br/>Segmented text]
            SM2[Embedding Layer<br/>64K vocabulary<br/>768 dimensions]
            SM3[Transformer Encoder<br/>12 layers × 768 dims<br/>12 attention heads<br/>3072 FFN dims]
            SM4[Pooling Layer<br/>CLS token extraction]
            SM5[Classification Head<br/>Linear: 768 → 3<br/>Dropout: 0.1]
            SM6[Output Layer<br/>Softmax activation<br/>3 classes]
            
            SM1 --> SM2 --> SM3 --> SM4 --> SM5 --> SM6
        end
    end
    
    subgraph ModelSpecs["📊 THÔNG SỐ MÔ HÌNH"]
        direction LR
        
        subgraph AccentSpecs["XLM-Roberta Specs"]
            AS1[Model Size: ~500MB<br/>Parameters: ~125M<br/>Layers: 12<br/>Hidden Size: 768<br/>Attention Heads: 12<br/>Vocabulary: 250K<br/>Max Length: 512]
        end
        
        subgraph SentimentSpecs["PhoBERT Specs"]
            SS1[Model Size: ~400MB<br/>Parameters: ~135M<br/>Layers: 12<br/>Hidden Size: 768<br/>Attention Heads: 12<br/>FFN Size: 3072<br/>Vocabulary: 64K<br/>Max Length: 256<br/>Classes: 3]
        end
    end
    
    subgraph Training["🎓 TRAINING INFO"]
        direction LR
        
        subgraph AccentTraining["Accent Model Training"]
            AT1[Dataset: Vietnamese text<br/>Task: Diacritic restoration<br/>Approach: Character-level<br/>Framework: Transformers]
        end
        
        subgraph SentimentTraining["Sentiment Model Training"]
            ST1[Dataset: 20GB Vietnamese<br/>Pre-training: MLM + NSP<br/>Fine-tuning: Sentiment labels<br/>Classes: POS, NEU, NEG<br/>Framework: Transformers]
        end
    end
    
    AccentModel -.->|Specs| AccentSpecs
    SentimentModel -.->|Specs| SentimentSpecs
    AccentModel -.->|Training| AccentTraining
    SentimentModel -.->|Training| SentimentTraining
    
    style AccentModel fill:#fff3e0
    style SentimentModel fill:#fce4ec
    style AccentSpecs fill:#e8f5e9
    style SentimentSpecs fill:#e3f2fd
    style AccentTraining fill:#f3e5f5
    style SentimentTraining fill:#f1f8e9
```

## 17. Quy trình Tối ưu hóa Hiệu suất (Performance Optimization)

```mermaid
flowchart TD
    Start([Application Start]) --> PreloadCheck{Models<br/>preloaded?}
    
    PreloadCheck -->|No| FirstLoad[First Load Strategy]
    PreloadCheck -->|Yes| CachedLoad[Cached Load Strategy]
    
    subgraph FirstLoadProcess["🔄 FIRST LOAD PROCESS"]
        direction TB
        FL1[Download from HuggingFace<br/>~1.5GB total<br/>Time: 1-3 minutes]
        FL2[Cache to disk<br/>~/.cache/huggingface/]
        FL3[Load to memory<br/>Global variables]
        FL4[Warm-up inference<br/>Test predictions]
        
        FL1 --> FL2 --> FL3 --> FL4
    end
    
    subgraph CachedLoadProcess["⚡ CACHED LOAD PROCESS"]
        direction TB
        CL1[Load from disk cache<br/>Time: 10-30 seconds]
        CL2[Load to memory<br/>Global variables]
        CL3[Ready for inference<br/>Time: < 1 second]
        
        CL1 --> CL2 --> CL3
    end
    
    subgraph OptimizationTechniques["🚀 OPTIMIZATION TECHNIQUES"]
        direction TB
        OT1[Model Caching<br/>Global variables<br/>Singleton pattern]
        OT2[Lazy Loading<br/>Load on first use<br/>Not at import]
        OT3[Batch Processing<br/>Process multiple texts<br/>if needed]
        OT4[Memory Management<br/>Reuse tensors<br/>Clear cache when needed]
        
        OT1 --> OT2 --> OT3 --> OT4
    end
    
    subgraph PerformanceMetrics["📈 PERFORMANCE METRICS"]
        direction LR
        PM1[First Load: 1-3 min<br/>Cached Load: 10-30 sec<br/>Inference: < 1 sec<br/>Memory: ~2GB RAM<br/>Disk: ~1.5GB]
    end
    
    FirstLoad --> FirstLoadProcess
    CachedLoad --> CachedLoadProcess
    
    FirstLoadProcess --> Ready([Models Ready])
    CachedLoadProcess --> Ready
    
    Ready --> Inference[Inference Request]
    Inference --> FastPrediction[Fast Prediction<br/>< 1 second]
    
    OptimizationTechniques -.->|Applied to| FirstLoadProcess
    OptimizationTechniques -.->|Applied to| CachedLoadProcess
    OptimizationTechniques -.->|Applied to| FastPrediction
    
    FastPrediction -.->|Metrics| PerformanceMetrics
    
    style FirstLoadProcess fill:#ffebee
    style CachedLoadProcess fill:#e8f5e9
    style OptimizationTechniques fill:#fff3e0
    style PerformanceMetrics fill:#e3f2fd
```

## 18. Tích hợp Hệ thống (System Integration)

```mermaid
flowchart TB
    subgraph Frontend["🎨 FRONTEND (Streamlit)"]
        UI[User Interface<br/>Text input<br/>Buttons<br/>Display components]
    end
    
    subgraph Backend["⚙️ BACKEND (Python)"]
        direction TB
        
        subgraph ServiceLayer["Service Layer"]
            Service[SentimentService<br/>Business logic<br/>Orchestration]
        end
        
        subgraph NLPLayer["NLP Layer"]
            Preprocessing[Preprocessing<br/>Validation<br/>Normalization]
            AccentModule[Accent Restoration<br/>XLM-Roberta]
            SentimentModule[Sentiment Analysis<br/>PhoBERT]
        end
        
        subgraph DataLayer["Data Layer"]
            Repository[Repository<br/>CRUD operations]
            Database[(SQLite DB<br/>sentiments.db)]
        end
    end
    
    subgraph ExternalServices["☁️ EXTERNAL SERVICES"]
        HuggingFace[HuggingFace Hub<br/>Model repository]
        Transformers[Transformers Library<br/>Model loading<br/>Inference]
        Underthesea[Underthesea Library<br/>Vietnamese NLP<br/>Word segmentation]
    end
    
    subgraph Configuration["⚙️ CONFIGURATION"]
        Settings[settings.py<br/>Model names<br/>Thresholds<br/>Paths]
    end
    
    UI <-->|HTTP/WebSocket| Service
    Service --> Preprocessing
    Preprocessing --> AccentModule
    AccentModule --> SentimentModule
    SentimentModule --> Service
    Service --> Repository
    Repository --> Database
    
    AccentModule -.->|Uses| Transformers
    SentimentModule -.->|Uses| Transformers
    SentimentModule -.->|Uses| Underthesea
    Transformers -.->|Downloads from| HuggingFace
    
    Service -.->|Reads| Settings
    AccentModule -.->|Reads| Settings
    SentimentModule -.->|Reads| Settings
    Repository -.->|Reads| Settings
    
    style Frontend fill:#e3f2fd
    style ServiceLayer fill:#e8f5e9
    style NLPLayer fill:#fff3e0
    style DataLayer fill:#fce4ec
    style ExternalServices fill:#f3e5f5
    style Configuration fill:#f1f8e9
```

## Tổng kết Giải pháp NLP:

### 🎯 Mục tiêu
- Phân tích cảm xúc văn bản tiếng Việt với độ chính xác cao
- Hỗ trợ cả văn bản có dấu và không dấu
- Hiệu suất cao với caching và optimization

### 🔧 Công nghệ Core
1. **PhoBERT**: Sentiment classification (3 classes)
2. **XLM-Roberta**: Vietnamese accent restoration
3. **Transformers**: Model loading và inference
4. **Underthesea**: Vietnamese word segmentation

### 📊 Kiến trúc
- **Layered Architecture**: UI → Service → NLP → Data
- **Model Caching**: Global variables, singleton pattern
- **Error Handling**: Comprehensive validation và exception handling
- **Repository Pattern**: Clean data access layer

### ⚡ Hiệu suất
- **First load**: 1-3 phút (download models)
- **Cached load**: 10-30 giây (load từ disk)
- **Inference**: < 1 giây (prediction)
- **Memory**: ~2GB RAM
- **Storage**: ~1.5GB disk

### 🔄 Quy trình
1. Validation → 2. Normalization → 3. Accent Restoration → 4. Word Segmentation → 5. Tokenization → 6. Embedding → 7. Transformer Encoding → 8. Classification → 9. Post-processing → 10. Storage


---

# FLOWCHART CHÍNH XÁC DỰA TRÊN CODE THỰC TẾ

## 19. Luồng Xử lý Accent Restoration - Chi tiết Implementation

```mermaid
flowchart TD
    Start([Input: Text không dấu<br/>toi yeu viet nam]) --> CheckCache{Global cache<br/>_accent_model<br/>exists?}
    
    CheckCache -->|No| LoadModel[Load XLM-Roberta<br/>AutoModelForTokenClassification<br/>ACCENT_MODEL_NAME]
    CheckCache -->|Yes| UseCache[Use cached model]
    
    LoadModel --> LoadTokenizer[Load AutoTokenizer<br/>add_prefix_space=True]
    LoadTokenizer --> MoveDevice[Move model to device<br/>CUDA or CPU]
    MoveDevice --> SetEval[Set model.eval]
    SetEval --> CacheGlobal[Cache to global variables<br/>_accent_model<br/>_accent_tokenizer]
    CacheGlobal --> UseCache
    
    UseCache --> SplitTokens[Split text by spaces<br/>our_tokens = text.strip.split]
    SplitTokens --> TokenizerCall[tokenizer call<br/>is_split_into_words=True<br/>truncation=True<br/>padding=True<br/>return_tensors=pt]
    
    TokenizerCall --> GetInputIDs[Get input_ids<br/>inputs['input_ids']]
    GetInputIDs --> ConvertTokens[Convert IDs to tokens<br/>tokenizer.convert_ids_to_tokens]
    ConvertTokens --> RemoveSpecial[Remove [CLS] and [SEP]<br/>tokens = tokens[1:-1]]
    
    RemoveSpecial --> ModelInference[Model inference<br/>with torch.no_grad<br/>outputs = model inputs]
    ModelInference --> GetLogits[Get logits<br/>outputs['logits'].cpu.numpy]
    GetLogits --> ArgMax[np.argmax axis=2<br/>Get predictions]
    ArgMax --> RemovePredSpecial[Remove special token predictions<br/>predictions = predictions[0][1:-1]]
    
    RemovePredSpecial --> MergeProcess[MERGE TOKENS AND PREDICTIONS]
    
    MergeProcess --> InitMerge[Initialize:<br/>merged_tokens_preds = []<br/>i = 0]
    InitMerge --> LoopTokens{i < len tokens?}
    
    LoopTokens -->|No| LoadTags[Load tags from file<br/>selected_tags_names.txt<br/>Cache to _tags_cache]
    LoopTokens -->|Yes| CheckPrefix{Token starts with<br/>TOKENIZER_WORD_PREFIX<br/>'▁'?}
    
    CheckPrefix -->|Yes| RemovePrefix[Remove prefix<br/>tok_no_prefix = tok[1:]]
    RemovePrefix --> InitWord[cur_word_toks = [tok_no_prefix]<br/>label_indexes = set[predictions[i]]<br/>j = i + 1]
    InitWord --> InnerLoop{j < len tokens<br/>AND not starts with ▁?}
    
    InnerLoop -->|Yes| AppendSubtoken[Append tokens[j]<br/>Add predictions[j] to label_indexes<br/>j += 1]
    AppendSubtoken --> InnerLoop
    InnerLoop -->|No| JoinWord[cur_word = ''.join cur_word_toks]
    JoinWord --> AppendMerged[Append cur_word, label_indexes<br/>to merged_tokens_preds<br/>i = j]
    AppendMerged --> LoopTokens
    
    CheckPrefix -->|No| AppendSingle[Append tok, set[predictions[i]]<br/>to merged_tokens_preds<br/>i += 1]
    AppendSingle --> LoopTokens
    
    LoadTags --> AccentLoop[For each word, label_indexes<br/>in merged_tokens_preds]
    AccentLoop --> TagLoop{For each<br/>label_index?}
    
    TagLoop -->|Yes| GetTag[tag_name = label_list[label_index]]
    GetTag --> SplitTag[Split tag_name by '-'<br/>raw, vowel = tag_name.split'-']
    SplitTag --> CheckRaw{raw in<br/>word_raw?}
    
    CheckRaw -->|Yes| ReplaceVowel[word_accented = word_raw.replace raw, vowel<br/>Break loop]
    CheckRaw -->|No| TagLoop
    
    TagLoop -->|No match| KeepOriginal[word_accented = word_raw]
    
    ReplaceVowel --> AppendAccented[Append word_accented<br/>to accented_words]
    KeepOriginal --> AppendAccented
    AppendAccented --> NextWord{More words?}
    
    NextWord -->|Yes| AccentLoop
    NextWord -->|No| JoinResult[Join accented_words<br/>with spaces]
    
    JoinResult --> Output([Output: Text có dấu<br/>tôi yêu việt nam])
    
    style Start fill:#fff3e0
    style Output fill:#c8e6c9
    style MergeProcess fill:#e1f5fe
    style LoadTags fill:#f3e5f5
```

## 20. Luồng Validation và Preprocessing - Implementation Thực tế

```mermaid
flowchart TD
    Start([Input: Raw text]) --> NormalizeCall[normalize_text text]
    
    NormalizeCall --> Strip[text = text.strip]
    Strip --> RegexSub[text = re.sub r'\\s+', ' ', text<br/>Replace multiple spaces with single space]
    RegexSub --> NormalizedText[Return normalized text]
    
    NormalizedText --> ValidateCall[validate_text text]
    ValidateCall --> NormalizeAgain[Call normalize_text again]
    NormalizeAgain --> CheckMinLen{len text <<br/>MIN_TEXT_LEN<br/>5?}
    
    CheckMinLen -->|Yes| ErrorMin[Return error:<br/>Nội dung quá ngắn,<br/>vui lòng nhập ít nhất 5 ký tự]
    CheckMinLen -->|No| CheckMaxLen{len text ><br/>MAX_TEXT_LEN<br/>50?}
    
    CheckMaxLen -->|Yes| ErrorMax[Return error:<br/>Nội dung quá dài,<br/>vui lòng nhập tối đa 50 ký tự]
    CheckMaxLen -->|No| ReturnNone[Return None<br/>Validation passed]
    
    ReturnNone --> CheckDiacritics[has_vietnamese_diacritics text]
    CheckDiacritics --> RegexSearch[re.search<br/>VIETNAMESE_DIACRITICS_PATTERN<br/>text.lower]
    RegexSearch --> CheckMatch{Match found?}
    
    CheckMatch -->|Yes| HasDiacritics[Return True<br/>Text has diacritics]
    CheckMatch -->|No| NoDiacritics[Return False<br/>Text needs accent restoration]
    
    ErrorMin --> End([End with error])
    ErrorMax --> End
    HasDiacritics --> Continue([Continue to sentiment])
    NoDiacritics --> AccentRestore([Continue to accent restoration])
    
    style Start fill:#e3f2fd
    style ErrorMin fill:#ffebee
    style ErrorMax fill:#ffebee
    style HasDiacritics fill:#c8e6c9
    style NoDiacritics fill:#fff3e0
```

## 21. Luồng Model Loading và Caching - Implementation Chi tiết

```mermaid
flowchart TD
    Start([App Start<br/>app.py]) --> CallEnsure[ensure_models_loaded]
    
    CallEnsure --> CheckSession{session_state<br/>models_loaded<br/>exists?}
    
    CheckSession -->|No| InitSession[session_state.models_loaded = False]
    CheckSession -->|Yes| CheckLoaded{models_loaded<br/>== True?}
    
    InitSession --> CheckLoaded
    CheckLoaded -->|Yes| ReturnTrue[Return True<br/>Models ready]
    CheckLoaded -->|No| ShowInfo[st.info:<br/>Khởi động ứng dụng lần đầu<br/>Đang tải models]
    
    ShowInfo --> CallPreload[preload_all_models]
    
    CallPreload --> SpinnerSentiment[st.spinner:<br/>Đang tải mô hình phân loại cảm xúc]
    SpinnerSentiment --> LoadSentiment[load_sentiment_model]
    
    LoadSentiment --> CheckSentCache{_sentiment_pipeline<br/>is None?}
    CheckSentCache -->|Yes| CreatePipeline[pipeline sentiment-analysis<br/>model=SENTIMENT_MODEL_NAME<br/>tokenizer=SENTIMENT_MODEL_NAME]
    CheckSentCache -->|No| UseSentCache[Use cached _sentiment_pipeline]
    
    CreatePipeline --> CacheSentiment[Cache to _sentiment_pipeline<br/>global variable]
    CacheSentiment --> UseSentCache
    
    UseSentCache --> SpinnerAccent[st.spinner:<br/>Đang tải mô hình khôi phục dấu]
    SpinnerAccent --> LoadAccent[load_accent_model]
    
    LoadAccent --> CheckAccentCache{_accent_model<br/>is None?}
    CheckAccentCache -->|Yes| LoadAccentModel[AutoModelForTokenClassification<br/>from_pretrained ACCENT_MODEL_NAME]
    CheckAccentCache -->|No| UseAccentCache[Use cached _accent_model<br/>and _accent_tokenizer]
    
    LoadAccentModel --> LoadAccentTokenizer[AutoTokenizer<br/>from_pretrained ACCENT_MODEL_NAME<br/>add_prefix_space=True]
    LoadAccentTokenizer --> MoveToDevice[model.to DEVICE<br/>CUDA or CPU]
    MoveToDevice --> SetEval[model.eval]
    SetEval --> CacheAccent[Cache to _accent_model<br/>and _accent_tokenizer]
    CacheAccent --> UseAccentCache
    
    UseAccentCache --> TryCatch{Exception<br/>occurred?}
    TryCatch -->|Yes| ShowError[st.error:<br/>Lỗi khi tải models]
    TryCatch -->|No| SetLoaded[session_state.models_loaded = True]
    
    ShowError --> ReturnFalse[Return False]
    SetLoaded --> ShowSuccess[st.success:<br/>Tất cả models đã sẵn sàng]
    ShowSuccess --> Balloons[st.balloons]
    Balloons --> Rerun[st.rerun<br/>Hide loading screen]
    
    Rerun --> ReturnTrue
    ReturnFalse --> StopApp[st.stop]
    
    style Start fill:#e3f2fd
    style ReturnTrue fill:#c8e6c9
    style ShowError fill:#ffebee
    style CreatePipeline fill:#fff3e0
    style LoadAccentModel fill:#fce4ec
```

## 22. Luồng Sentiment Analysis - PhoBERT Implementation

```mermaid
flowchart TD
    Start([Input: Text có dấu<br/>tôi yêu việt nam]) --> CallPredict[predict_sentiment text]
    
    CallPredict --> GetPipeline[get_sentiment_pipeline]
    GetPipeline --> CheckCache{_sentiment_pipeline<br/>is None?}
    
    CheckCache -->|Yes| LoadPipeline[pipeline sentiment-analysis<br/>model=wonrax/phobert-base-vietnamese-sentiment<br/>tokenizer=same]
    CheckCache -->|No| UseCache[Use cached pipeline]
    
    LoadPipeline --> CachePipeline[Cache to _sentiment_pipeline]
    CachePipeline --> UseCache
    
    UseCache --> PipelineCall[sentiment_pipeline text]
    
    PipelineCall --> InternalTokenize[Internal: PhoBERT tokenizer<br/>BPE tokenization<br/>64K vocabulary]
    InternalTokenize --> AddSpecialTokens[Add [CLS] text [SEP]]
    AddSpecialTokens --> CreateTensors[Create input tensors:<br/>input_ids<br/>attention_mask<br/>token_type_ids]
    
    CreateTensors --> Embedding[Embedding Layer:<br/>Token embeddings<br/>Position embeddings<br/>Segment embeddings<br/>Output: [1, seq_len, 768]]
    
    Embedding --> Layer1[Transformer Layer 1:<br/>Multi-head self-attention 12 heads<br/>Feed-forward network 3072 dims<br/>Layer normalization<br/>Residual connections]
    
    Layer1 --> Layer2[Transformer Layer 2]
    Layer2 --> Layer3[Transformer Layer 3]
    Layer3 --> Dots[...]
    Dots --> Layer12[Transformer Layer 12]
    
    Layer12 --> ExtractCLS[Extract [CLS] token output<br/>shape: [1, 768]]
    ExtractCLS --> ClassifierHead[Classification Head:<br/>Linear layer: 768 → 3<br/>Dropout: 0.1]
    
    ClassifierHead --> Logits[Logits for 3 classes:<br/>POS: 2.5<br/>NEU: -1.2<br/>NEG: -0.8]
    
    Logits --> Softmax[Softmax activation:<br/>Convert to probabilities]
    Softmax --> Probabilities[Probabilities:<br/>POS: 0.92<br/>NEU: 0.04<br/>NEG: 0.04]
    
    Probabilities --> GetMax[Get argmax:<br/>Highest probability class]
    GetMax --> FormatOutput[Format output:<br/>label: 'POS'<br/>score: 0.92]
    
    FormatOutput --> ReturnList[Return list:<br/>[label: 'POS', score: 0.92]]
    ReturnList --> Output([Output: result[0]<br/>label: POS<br/>score: 0.92])
    
    style Start fill:#e3f2fd
    style Output fill:#c8e6c9
    style Layer1 fill:#fce4ec
    style Layer12 fill:#fce4ec
```

## 23. Luồng Service Layer - analyze_sentiment Implementation

```mermaid
flowchart TD
    Start([analyze_sentiment text]) --> ValidateText[validate_text text]
    
    ValidateText --> CheckError{error<br/>is not None?}
    CheckError -->|Yes| ReturnError[Return:<br/>error: error message]
    CheckError -->|No| NormalizeText[text = normalize_text text]
    
    NormalizeText --> RestoreAccents[text = restore_accents text]
    RestoreAccents --> TryBlock[Try block start]
    
    TryBlock --> PredictSentiment[result = predict_sentiment text [0]]
    PredictSentiment --> GetLabel[label = result['label']<br/>score = result['score']]
    
    GetLabel --> ConvertLabel[sentiment_label = SENTIMENT_LABELS.get<br/>result['label'], result['label']<br/>POS → POSITIVE<br/>NEU → NEUTRAL<br/>NEG → NEGATIVE]
    
    ConvertLabel --> CreateSentiment[sentiment = SentimentResult<br/>text=text<br/>label=sentiment_label<br/>score=score]
    
    CreateSentiment --> SaveRepo[sentiment_id = repository.save sentiment]
    SaveRepo --> SetID[sentiment.id = sentiment_id]
    
    SetID --> ReturnSuccess[Return:<br/>text: text<br/>sentiment: sentiment_label]
    
    TryBlock --> CatchException{Exception<br/>occurred?}
    CatchException -->|Yes| ReturnException[Return:<br/>error: str e]
    
    ReturnError --> End([End])
    ReturnSuccess --> End
    ReturnException --> End
    
    style Start fill:#e3f2fd
    style ReturnSuccess fill:#c8e6c9
    style ReturnError fill:#ffebee
    style ReturnException fill:#ffebee
```

## 24. Luồng Database Operations - Repository Pattern

```mermaid
flowchart TD
    Start([Repository Operation]) --> InitRepo[SentimentRepository __init__]
    InitRepo --> GetConn[self.conn = get_connection]
    
    GetConn --> CheckDir{data directory<br/>exists?}
    CheckDir -->|No| MakeDir[os.makedirs<br/>os.path.dirname DB_PATH<br/>exist_ok=True]
    CheckDir -->|Yes| Connect[sqlite3.connect<br/>DB_PATH<br/>check_same_thread=False]
    MakeDir --> Connect
    
    Connect --> SetRowFactory[conn.row_factory = sqlite3.Row]
    SetRowFactory --> InitDB[init_db]
    
    InitDB --> CreateTable[CREATE TABLE IF NOT EXISTS sentiments:<br/>id INTEGER PRIMARY KEY AUTOINCREMENT<br/>text TEXT NOT NULL<br/>label TEXT NOT NULL<br/>score REAL NOT NULL<br/>created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP]
    
    CreateTable --> SaveOp{Operation:<br/>save?}
    SaveOp -->|Yes| InsertQuery[INSERT INTO sentiments<br/>text, label, score, created_at<br/>VALUES ?, ?, ?, ?]
    InsertQuery --> Commit1[conn.commit]
    Commit1 --> GetLastRow[cursor.lastrowid]
    GetLastRow --> ReturnID[Return sentiment_id]
    
    SaveOp -->|No| GetAllOp{Operation:<br/>get_all?}
    GetAllOp -->|Yes| SelectQuery[SELECT id, text, label, score, created_at<br/>FROM sentiments<br/>ORDER BY created_at DESC<br/>LIMIT ?]
    SelectQuery --> FetchAll[cursor.fetchall]
    FetchAll --> LoopRows[For each row:<br/>Create SentimentResult<br/>id=row['id']<br/>text=row['text']<br/>label=row['label']<br/>score=row['score']<br/>created_at=datetime.fromisoformat row['created_at']]
    LoopRows --> ReturnList[Return List[SentimentResult]]
    
    GetAllOp -->|No| CountOp{Operation:<br/>count_all?}
    CountOp -->|Yes| CountQuery[SELECT COUNT * as count<br/>FROM sentiments]
    CountQuery --> FetchOne[cursor.fetchone]
    FetchOne --> ReturnCount[Return row['count'] if row else 0]
    
    CountOp -->|No| DeleteOp{Operation:<br/>delete_all?}
    DeleteOp -->|Yes| DeleteQuery[DELETE FROM sentiments]
    DeleteQuery --> Commit2[conn.commit]
    Commit2 --> ReturnVoid[Return void]
    
    ReturnID --> End([End])
    ReturnList --> End
    ReturnCount --> End
    ReturnVoid --> End
    
    style Start fill:#e3f2fd
    style CreateTable fill:#fff3e0
    style ReturnID fill:#c8e6c9
    style ReturnList fill:#c8e6c9
```

## 25. Luồng UI Components - Streamlit Implementation

```mermaid
flowchart TD
    Start([main_page]) --> SetupPage[setup_page:<br/>st.set_page_config<br/>page_title<br/>layout=wide<br/>initial_sidebar_state=collapsed]
    
    SetupPage --> EnsureModels[ensure_models_loaded]
    EnsureModels --> CheckModels{models_loaded<br/>in session_state?}
    
    CheckModels -->|No| LoadingScreen[Show loading screen<br/>Preload models<br/>st.rerun]
    CheckModels -->|Yes| InitDB[init_db]
    
    LoadingScreen --> InitDB
    InitDB --> CheckService{sentiment_service<br/>in session_state?}
    
    CheckService -->|No| CreateService[session_state.sentiment_service<br/>= SentimentService]
    CheckService -->|Yes| GetService[service = session_state.sentiment_service]
    CreateService --> GetService
    
    GetService --> RenderHeader[render_header:<br/>st.title<br/>st.markdown description]
    
    RenderHeader --> CheckLimit{history_limit<br/>in session_state?}
    CheckLimit -->|No| InitLimit[session_state.history_limit = 20]
    CheckLimit -->|Yes| RenderSidebar[render_sidebar]
    InitLimit --> RenderSidebar
    
    RenderSidebar --> CheckClear{clear_history<br/>button clicked?}
    CheckClear -->|Yes| ClearHistory[service.clear_history<br/>session_state.history_limit = 20<br/>render_success_message<br/>st.rerun]
    CheckClear -->|No| RenderInput[render_sentiment_input:<br/>st.text_area<br/>st.button Phân loại]
    
    ClearHistory --> RenderInput
    RenderInput --> CheckAnalyze{analyze_btn<br/>clicked?}
    
    CheckAnalyze -->|No| ShowHistory[Skip to history display]
    CheckAnalyze -->|Yes| CheckEmpty{text and<br/>text.strip?}
    
    CheckEmpty -->|No| ShowEmptyError[render_error_message:<br/>Vui lòng nhập nội dung]
    CheckEmpty -->|Yes| ShowSpinner[st.spinner:<br/>Đang phân tích]
    
    ShowSpinner --> CallAnalyze[result = service.analyze_sentiment text]
    CallAnalyze --> CheckResult{error<br/>in result?}
    
    CheckResult -->|Yes| ShowError[render_error_message:<br/>result['error']]
    CheckResult -->|No| ResetLimit[session_state.history_limit = 20]
    
    ResetLimit --> GetLatest[history = service.get_history limit=1]
    GetLatest --> RenderResult[render_sentiment_result:<br/>history[0], service_dict=result<br/>st.markdown with color<br/>st.json]
    RenderResult --> ShowSuccess[render_success_message:<br/>Phân tích thành công]
    
    ShowSuccess --> ShowHistory
    ShowEmptyError --> ShowHistory
    ShowError --> ShowHistory
    
    ShowHistory --> Divider[st.markdown ---]
    Divider --> GetTotal[total_count = service.get_total_count]
    GetTotal --> GetHistory[history = service.get_history<br/>limit=session_state.history_limit]
    
    GetHistory --> DefineCallback[Define load_more callback:<br/>session_state.history_limit += 20<br/>st.rerun]
    
    DefineCallback --> RenderTable[render_history_table:<br/>history, total_count,<br/>current_limit, load_more_callback]
    
    RenderTable --> CreateDF[Create pandas DataFrame:<br/>STT, Nội dung, Cảm xúc,<br/>Độ tin cậy, Thời gian]
    CreateDF --> ShowDataframe[st.dataframe<br/>use_container_width=True<br/>hide_index=True<br/>column_config]
    
    ShowDataframe --> CheckMore{len history <<br/>total_count?}
    CheckMore -->|Yes| ShowLoadMore[st.button Load thêm<br/>Call load_more_callback]
    CheckMore -->|No| ShowStats[Show statistics:<br/>st.metric POSITIVE<br/>st.metric NEUTRAL<br/>st.metric NEGATIVE]
    
    ShowLoadMore --> ShowStats
    ShowStats --> RenderFooter[render_footer:<br/>st.markdown footer]
    
    RenderFooter --> End([End])
    
    style Start fill:#e3f2fd
    style LoadingScreen fill:#fff3e0
    style ShowSuccess fill:#c8e6c9
    style ShowError fill:#ffebee
    style ShowEmptyError fill:#ffebee
```

## Tổng kết Implementation Thực tế:

### 🔑 Điểm Khác biệt So với Flowchart Trước:

1. **Accent Restoration**:
   - Sử dụng tokenizer với `is_split_into_words=True`
   - Merge subtokens dựa trên prefix `▁`
   - Load tags từ file `selected_tags_names.txt`
   - Replace raw vowels với accented vowels

2. **Model Caching**:
   - Global variables: `_sentiment_pipeline`, `_accent_model`, `_accent_tokenizer`, `_tags_cache`
   - Lazy loading pattern
   - Streamlit session_state cho UI state

3. **Validation**:
   - Regex pattern cho Vietnamese diacritics
   - MIN_TEXT_LEN = 5, MAX_TEXT_LEN = 50
   - Normalize trước khi validate

4. **Database**:
   - SQLite với `check_same_thread=False`
   - `row_factory = sqlite3.Row`
   - Auto-create data directory

5. **UI Flow**:
   - Session state management
   - Rerun pattern cho updates
   - Spinner cho loading states
   - Pandas DataFrame cho history table


---

# FLOWCHART CHUẨN THEO TÀI LIỆU THIẾT KẾ

## 26. Flowchart Tổng Quan 3 Bước Xử Lý Chính

```mermaid
flowchart TD
    Start([Đầu vào: Câu tiếng Việt]) --> Step1[BƯỚC 1: TIỀN XỬ LÝ<br/>Preprocessing]
    
    Step1 --> Component1[Component 1: Tiền xử lý<br/>→ Câu đã chuẩn hóa]
    
    Component1 --> Step2[BƯỚC 2: PHÂN LOẠI CẢM XÚC<br/>Sentiment Analysis]
    
    Step2 --> Component2[Component 2: Phân loại cảm xúc<br/>→ Nhãn POSITIVE, NEUTRAL, NEGATIVE]
    
    Component2 --> Step3[BƯỚC 3: HỢP NHẤT & XỬ LÝ LỖI<br/>Validation]
    
    Step3 --> Component3[Component 3: Hợp nhất & xử lý lỗi<br/>→ Đầu ra dictionary hoặc lỗi]
    
    Component3 --> CoreEngine[Core Engine: Lưu & hiển thị]
    
    CoreEngine --> Output([Kết quả cuối cùng])
    
    style Step1 fill:#e3f2fd
    style Step2 fill:#fce4ec
    style Step3 fill:#fff3e0
    style CoreEngine fill:#e8f5e9
```

## 27. BƯỚC 1: Tiền Xử Lý - Chi Tiết Implementation

```mermaid
flowchart TD
    Start([Input: Câu tiếng Việt]) --> RemoveSpace[Loại bỏ khoảng trắng dư<br/>ở đầu và cuối]
    
    RemoveSpace --> RegexReplace[Dùng regex thay thế<br/>nhiều khoảng trắng liên tiếp<br/>thành một khoảng trắng duy nhất<br/>re.sub r'\\s+', ' ', text]
    
    RegexReplace --> OptionalTokenize{Optional:<br/>Dùng underthesea<br/>word_tokenize?}
    
    OptionalTokenize -->|Có| WordTokenize[underthesea.word_tokenize<br/>Tách từ tiếng Việt<br/>Ví dụ: Rất vui hôm nay → Rất vui hôm_nay]
    OptionalTokenize -->|Không| SkipTokenize[Bỏ qua bước này]
    
    WordTokenize --> ConvertCommon[Chuyển chữ thường<br/>Thay rat → rát<br/>bằng từ điển nhỏ<br/>10-20 từ phổ biến]
    SkipTokenize --> ConvertCommon
    
    ConvertCommon --> LimitLength[Giới hạn câu ≤50 ký tự<br/>để giảm thời gian xử lý]
    
    LimitLength --> CheckAccent{Text có<br/>dấu tiếng Việt?}
    
    CheckAccent -->|Có| Output1([Output: Câu đã chuẩn hóa<br/>có dấu])
    CheckAccent -->|Không| RestoreAccent[Khôi phục dấu<br/>XLM-Roberta model<br/>peterhung/vietnamese-accent-marker]
    
    RestoreAccent --> Output2([Output: Câu đã chuẩn hóa<br/>có dấu])
    
    style Start fill:#e3f2fd
    style Output1 fill:#c8e6c9
    style Output2 fill:#c8e6c9
    style RestoreAccent fill:#fff3e0
```

## 28. BƯỚC 2: Phân Loại Cảm Xúc - Chi Tiết Implementation

```mermaid
flowchart TD
    Start([Input: Câu đã chuẩn hóa]) --> UsePipeline[Sử dụng pipeline sentiment-analysis<br/>với model wonrax/phobert-base-vietnamese-sentiment]
    
    UsePipeline --> ModelInfo[Model: PhoBERT-base<br/>Checkpoint đã được fine-tune<br/>cho bài toán phân tích cảm xúc tiếng Việt]
    
    ModelInfo --> SendToPipeline[Gửi câu chuẩn hóa qua pipeline]
    
    SendToPipeline --> GetResult[Lấy nhận có xác suất cao nhất]
    
    GetResult --> CheckThreshold{Nếu xác suất<br/>< 0.5?}
    
    CheckThreshold -->|Có| ReturnNeutral[Trả về NEUTRAL<br/>mặc định]
    CheckThreshold -->|Không| ReturnLabel[Trả về label:<br/>POS, NEU, hoặc NEG]
    
    ReturnNeutral --> ConvertLabel[Convert label:<br/>POS → POSITIVE<br/>NEU → NEUTRAL<br/>NEG → NEGATIVE]
    ReturnLabel --> ConvertLabel
    
    ConvertLabel --> Output([Output:<br/>Nhãn POSITIVE, NEUTRAL, NEGATIVE<br/>+ Score xác suất])
    
    style Start fill:#e3f2fd
    style UsePipeline fill:#fce4ec
    style ModelInfo fill:#fff3e0
    style Output fill:#c8e6c9
```

## 29. BƯỚC 3: Hợp Nhất & Xử Lý Lỗi - Chi Tiết Implementation

```mermaid
flowchart TD
    Start([Input: Text + Sentiment Result]) --> ValidateLength[Kiểm tra độ dài chuỗi<br/>so với hai hằng số<br/>min_text_len và max_text_len<br/>trong config/settings]
    
    ValidateLength --> CheckMin{Length <<br/>MIN_TEXT_LEN<br/>5?}
    
    CheckMin -->|Có| ErrorMin[Hiển thị pop-up:<br/>Câu không hợp lệ, thử lại]
    CheckMin -->|Không| CheckMax{Length ><br/>MAX_TEXT_LEN<br/>50?}
    
    CheckMax -->|Có| ErrorMax[Hiển thị pop-up:<br/>Câu không hợp lệ, thử lại]
    CheckMax -->|Không| CreateDict[Tạo dictionary:<br/>text: str<br/>sentiment: str]
    
    CreateDict --> SaveDB[Lưu vào SQLite DB<br/>sentiments table<br/>INSERT INTO sentiments<br/>text, label, score, created_at]
    
    SaveDB --> CheckSaveError{Lỗi lưu<br/>database?}
    
    CheckSaveError -->|Có| ErrorDB[Return error:<br/>Lỗi lưu database]
    CheckSaveError -->|Không| DisplayUI[Hiển thị trên giao diện<br/>Streamlit components]
    
    DisplayUI --> Output([Output: Dictionary hoặc Error])
    
    ErrorMin --> Output
    ErrorMax --> Output
    ErrorDB --> Output
    
    style Start fill:#e3f2fd
    style CreateDict fill:#c8e6c9
    style SaveDB fill:#fff3e0
    style ErrorMin fill:#ffebee
    style ErrorMax fill:#ffebee
    style ErrorDB fill:#ffebee
```

## 30. Kiến Trúc Tổng Quát Theo Thiết Kế

```mermaid
flowchart TB
    subgraph UserInterface["👤 USER INTERFACE"]
        Input[Text Input<br/>Streamlit text_area]
        Button[Phân loại Button]
        Display[Result Display<br/>Badge + Score + JSON]
        History[History Table<br/>Pandas DataFrame]
    end
    
    subgraph Preprocessing["🔧 BƯỚC 1: TIỀN XỬ LÝ"]
        direction TB
        Normalize[Text Normalization<br/>• Remove extra spaces<br/>• Lowercase<br/>• Limit length ≤50]
        CheckDiacritic[Check Vietnamese Diacritics<br/>Regex pattern matching]
        AccentRestore[Accent Restoration<br/>XLM-Roberta<br/>Optional: underthesea tokenize]
        
        Normalize --> CheckDiacritic
        CheckDiacritic -->|No diacritics| AccentRestore
    end
    
    subgraph SentimentAnalysis["🧠 BƯỚC 2: PHÂN LOẠI CẢM XÚC"]
        direction TB
        Pipeline[Sentiment Pipeline<br/>PhoBERT-base-v2<br/>Fine-tuned checkpoint]
        Predict[Predict Sentiment<br/>Get highest probability]
        Threshold[Check threshold < 0.5<br/>Return NEUTRAL if low]
        Convert[Convert Label<br/>POS→POSITIVE<br/>NEU→NEUTRAL<br/>NEG→NEGATIVE]
        
        Pipeline --> Predict --> Threshold --> Convert
    end
    
    subgraph Validation["✅ BƯỚC 3: HỢP NHẤT & XỬ LÝ LỖI"]
        direction TB
        ValidateLen[Validate Length<br/>min_text_len: 5<br/>max_text_len: 50]
        CreateDict[Create Dictionary<br/>text, sentiment]
        HandleError[Handle Errors<br/>Pop-up messages]
        
        ValidateLen --> CreateDict
        ValidateLen --> HandleError
    end
    
    subgraph CoreEngine["⚙️ CORE ENGINE"]
        direction TB
        SaveDB[Save to Database<br/>SQLite<br/>sentiments table]
        DisplayResult[Display Result<br/>UI components]
        
        SaveDB --> DisplayResult
    end
    
    subgraph Storage["💾 STORAGE"]
        Database[(SQLite Database<br/>sentiments.db<br/>Repository Pattern)]
    end
    
    Input --> Button
    Button --> Preprocessing
    Preprocessing --> SentimentAnalysis
    SentimentAnalysis --> Validation
    Validation --> CoreEngine
    CoreEngine --> Storage
    CoreEngine --> Display
    Storage --> History
    
    style UserInterface fill:#e3f2fd
    style Preprocessing fill:#e8f5e9
    style SentimentAnalysis fill:#fce4ec
    style Validation fill:#fff3e0
    style CoreEngine fill:#f3e5f5
    style Storage fill:#ffe1f5
```

## 31. Luồng Xử Lý Hoàn Chỉnh Theo Tài Liệu

```mermaid
flowchart TD
    Start([User nhập câu tiếng Việt]) --> UI[Streamlit UI<br/>Text Area + Button]
    
    UI --> PreprocessStart[═══ BƯỚC 1: TIỀN XỬ LÝ ═══]
    
    PreprocessStart --> P1[1.1 Loại bỏ khoảng trắng dư<br/>text.strip]
    P1 --> P2[1.2 Thay nhiều spaces → 1 space<br/>re.sub r'\\s+', ' ', text]
    P2 --> P3[1.3 Optional: underthesea.word_tokenize<br/>Tách từ tiếng Việt]
    P3 --> P4[1.4 Chuyển chữ thường<br/>Thay rat → rát bằng từ điển]
    P4 --> P5[1.5 Giới hạn ≤50 ký tự]
    P5 --> P6{1.6 Text có dấu?}
    
    P6 -->|Không| P7[1.7 Khôi phục dấu<br/>XLM-Roberta model]
    P6 -->|Có| SentimentStart[═══ BƯỚC 2: PHÂN LOẠI CẢM XÚC ═══]
    P7 --> SentimentStart
    
    SentimentStart --> S1[2.1 Sử dụng pipeline sentiment-analysis<br/>model: wonrax/phobert-base-vietnamese-sentiment]
    S1 --> S2[2.2 PhoBERT checkpoint đã fine-tune<br/>cho phân tích cảm xúc tiếng Việt]
    S2 --> S3[2.3 Gửi câu chuẩn hóa qua pipeline]
    S3 --> S4[2.4 Lấy nhãn có xác suất cao nhất]
    S4 --> S5{2.5 Xác suất < 0.5?}
    
    S5 -->|Có| S6[2.6 Trả về NEUTRAL mặc định]
    S5 -->|Không| S7[2.7 Trả về label: POS/NEU/NEG]
    
    S6 --> ValidationStart[═══ BƯỚC 3: HỢP NHẤT & XỬ LÝ LỖI ═══]
    S7 --> ValidationStart
    
    ValidationStart --> V1[3.1 Kiểm tra độ dài chuỗi<br/>min_text_len: 5<br/>max_text_len: 50]
    V1 --> V2{3.2 Độ dài hợp lệ?}
    
    V2 -->|Không| V3[3.3 Pop-up: Câu không hợp lệ, thử lại]
    V2 -->|Có| V4[3.4 Tạo dictionary<br/>text, sentiment]
    
    V4 --> CoreStart[═══ CORE ENGINE ═══]
    
    CoreStart --> C1[Lưu vào SQLite DB<br/>INSERT INTO sentiments]
    C1 --> C2{Lỗi lưu DB?}
    
    C2 -->|Có| C3[Return error message]
    C2 -->|Không| C4[Hiển thị trên giao diện<br/>Badge + Score + JSON]
    
    C4 --> C5[Cập nhật History Table<br/>Pandas DataFrame]
    
    C3 --> End([Kết thúc])
    C5 --> End
    V3 --> End
    
    style PreprocessStart fill:#e8f5e9
    style SentimentStart fill:#fce4ec
    style ValidationStart fill:#fff3e0
    style CoreStart fill:#f3e5f5
    style End fill:#c8e6c9
```

## 32. Sơ Đồ Khối Chi Tiết Từng Component

```mermaid
flowchart LR
    subgraph Component1["COMPONENT 1: TIỀN XỬ LÝ"]
        direction TB
        C1_Input[Input:<br/>Câu tiếng Việt]
        C1_Process[Process:<br/>• Strip spaces<br/>• Regex replace<br/>• Optional tokenize<br/>• Convert common words<br/>• Limit length<br/>• Restore accents if needed]
        C1_Output[Output:<br/>Câu đã chuẩn hóa]
        
        C1_Input --> C1_Process --> C1_Output
    end
    
    subgraph Component2["COMPONENT 2: PHÂN LOẠI CẢM XÚC"]
        direction TB
        C2_Input[Input:<br/>Câu đã chuẩn hóa]
        C2_Process[Process:<br/>• Pipeline sentiment-analysis<br/>• PhoBERT model<br/>• Get highest probability<br/>• Check threshold 0.5<br/>• Convert label]
        C2_Output[Output:<br/>POSITIVE/NEUTRAL/NEGATIVE<br/>+ Score]
        
        C2_Input --> C2_Process --> C2_Output
    end
    
    subgraph Component3["COMPONENT 3: HỢP NHẤT & XỬ LÝ LỖI"]
        direction TB
        C3_Input[Input:<br/>Text + Sentiment]
        C3_Process[Process:<br/>• Validate length<br/>• Create dictionary<br/>• Handle errors<br/>• Pop-up if invalid]
        C3_Output[Output:<br/>Dictionary hoặc Error]
        
        C3_Input --> C3_Process --> C3_Output
    end
    
    subgraph CoreEngine["CORE ENGINE: LƯU & HIỂN THỊ"]
        direction TB
        CE_Input[Input:<br/>Dictionary]
        CE_Process[Process:<br/>• Save to SQLite<br/>• Display on UI<br/>• Update history]
        CE_Output[Output:<br/>UI Display + DB Record]
        
        CE_Input --> CE_Process --> CE_Output
    end
    
    Component1 --> Component2 --> Component3 --> CoreEngine
    
    style Component1 fill:#e8f5e9
    style Component2 fill:#fce4ec
    style Component3 fill:#fff3e0
    style CoreEngine fill:#f3e5f5
```

## Tổng Kết Theo Tài Liệu Thiết Kế:

### 📋 3 Bước Xử Lý Chính:

1. **BƯỚC 1: Tiền Xử Lý (Preprocessing)**
   - Loại bỏ khoảng trắng dư
   - Regex replace nhiều spaces → 1 space
   - Optional: underthesea.word_tokenize
   - Chuyển chữ thường, thay từ phổ biến
   - Giới hạn ≤50 ký tự
   - Khôi phục dấu nếu cần (XLM-Roberta)

2. **BƯỚC 2: Phân Loại Cảm Xúc (Sentiment Analysis)**
   - Pipeline sentiment-analysis
   - Model: wonrax/phobert-base-vietnamese-sentiment
   - PhoBERT checkpoint đã fine-tune
   - Lấy nhãn xác suất cao nhất
   - Threshold < 0.5 → NEUTRAL
   - Convert: POS→POSITIVE, NEU→NEUTRAL, NEG→NEGATIVE

3. **BƯỚC 3: Hợp Nhất & Xử Lý Lỗi (Validation)**
   - Kiểm tra độ dài: min_text_len (5), max_text_len (50)
   - Tạo dictionary: {text, sentiment}
   - Pop-up nếu không hợp lệ
   - Lưu vào SQLite DB
   - Hiển thị trên giao diện

### 🎯 Core Engine:
- Lưu kết quả vào database
- Hiển thị trên UI (Badge + Score + JSON)
- Cập nhật History Table


---

# GIẢI THÍCH CHI TIẾT CÁC LAYER TRONG HỆ THỐNG

## 📚 Tổng Quan Kiến Trúc Layered

Hệ thống được thiết kế theo mô hình **Layered Architecture** (Kiến trúc phân lớp) với 5 layers chính:

```
┌─────────────────────────────────────────┐
│         UI LAYER (Giao diện)            │
├─────────────────────────────────────────┤
│      SERVICE LAYER (Logic nghiệp vụ)   │
├─────────────────────────────────────────┤
│    NLP LAYER (Xử lý ngôn ngữ tự nhiên) │
├─────────────────────────────────────────┤
│     DOMAIN LAYER (Mô hình dữ liệu)      │
├─────────────────────────────────────────┤
│    STORAGE LAYER (Lưu trữ dữ liệu)     │
└─────────────────────────────────────────┘
```

---

## 1️⃣ UI LAYER (Presentation Layer)

### 🎯 Mục đích:
Tầng giao diện người dùng - nơi user tương tác với hệ thống

### 📦 Components:

#### **page (pages.py)**
- **Vai trò**: Controller chính của ứng dụng
- **Chức năng**:
  - Điều phối luồng xử lý chính (main_page)
  - Quản lý session state (models_loaded, sentiment_service, history_limit)
  - Xử lý events từ user (button clicks, input changes)
  - Gọi các services và hiển thị kết quả
- **Ví dụ code**:
  ```python
  def main_page():
      setup_page()
      ensure_models_loaded()
      init_db()
      service = st.session_state.sentiment_service
      text, analyze_btn = render_sentiment_input()
      if analyze_btn:
          result = service.analyze_sentiment(text)
  ```

#### **Layout (layout.py)**
- **Vai trò**: Quản lý cấu trúc giao diện
- **Chức năng**:
  - `setup_page()`: Cấu hình trang (title, layout, sidebar)
  - `render_header()`: Hiển thị header với title và description
  - `render_sidebar()`: Hiển thị sidebar với hướng dẫn và nút xóa
  - `render_footer()`: Hiển thị footer với thông tin tác giả
- **Ví dụ**:
  ```python
  st.set_page_config(
      page_title="Trợ lí phân loại cảm xúc",
      layout="wide"
  )
  ```

#### **Component (components.py)**
- **Vai trò**: Các UI components tái sử dụng
- **Chức năng**:
  - `render_sentiment_input()`: Text area + button phân loại
  - `render_sentiment_result()`: Hiển thị kết quả (badge, score, JSON)
  - `render_history_table()`: Bảng lịch sử với pandas DataFrame
  - `render_error_message()`: Thông báo lỗi màu đỏ
  - `render_success_message()`: Thông báo thành công màu xanh
- **Ví dụ**:
  ```python
  st.dataframe(df, use_container_width=True)
  st.metric("POSITIVE", pos_count)
  ```

### 🔗 Kết nối:
- **Input**: User interactions (text input, button clicks)
- **Output**: Visual display (text, tables, charts, messages)
- **Gọi xuống**: SERVICE LAYER

---

## 2️⃣ SERVICE LAYER (Business Logic Layer)

### 🎯 Mục đích:
Tầng logic nghiệp vụ - xử lý các quy tắc và luồng nghiệp vụ

### 📦 Components:

#### **Service (sentiment_service.py)**
- **Vai trò**: Orchestrator - điều phối toàn bộ quy trình phân tích
- **Chức năng chính**:

**1. analyze_sentiment(text)**
```python
def analyze_sentiment(self, text: str) -> Dict:
    # 1. Validate input
    error = validate_text(text)
    if error:
        return {"error": error}
    
    # 2. Normalize text
    text = normalize_text(text)
    
    # 3. Restore accents
    text = restore_accents(text)
    
    # 4. Predict sentiment
    result = predict_sentiment(text)[0]
    
    # 5. Convert label
    sentiment_label = SENTIMENT_LABELS.get(result['label'])
    
    # 6. Create model
    sentiment = SentimentResult(text, sentiment_label, result['score'])
    
    # 7. Save to database
    sentiment_id = self.repository.save(sentiment)
    
    # 8. Return result
    return {"text": text, "sentiment": sentiment_label}
```

**2. get_history(limit)**
- Lấy lịch sử phân tích từ database
- Hỗ trợ pagination với limit

**3. get_total_count()**
- Đếm tổng số records trong database

**4. clear_history()**
- Xóa toàn bộ lịch sử phân tích

### 🔗 Kết nối:
- **Nhận từ**: UI LAYER (user requests)
- **Gọi xuống**: 
  - NLP LAYER (preprocessing, accent_restorer, pipeline)
  - DOMAIN LAYER (SentimentResult model)
  - STORAGE LAYER (repository)
- **Trả về**: UI LAYER (results hoặc errors)

---

## 3️⃣ NLP LAYER (Natural Language Processing Layer)

### 🎯 Mục đích:
Tầng xử lý ngôn ngữ tự nhiên - chứa các models và logic xử lý text

### 📦 Components:

#### **preprocessing (preprocessing.py)**
- **Vai trò**: Tiền xử lý và validation text
- **Chức năng**:

**1. normalize_text(text)**
```python
def normalize_text(text: str) -> str:
    text = text.strip()  # Loại bỏ khoảng trắng đầu/cuối
    text = re.sub(r"\s+", " ", text)  # Thay nhiều spaces → 1 space
    return text
```

**2. validate_text(text)**
```python
def validate_text(text: str) -> str | None:
    text = normalize_text(text)
    if len(text) < MIN_TEXT_LEN:  # 5 ký tự
        return "Nội dung quá ngắn..."
    if len(text) > MAX_TEXT_LEN:  # 50 ký tự
        return "Nội dung quá dài..."
    return None
```

**3. has_vietnamese_diacritics(text)**
```python
def has_vietnamese_diacritics(text: str) -> bool:
    pattern = r"[àáạảãăắằặẳẵâầấậẩẫèéẹẻẽê...]"
    return re.search(pattern, text.lower()) is not None
```

#### **accent restorer (accent_restorer.py)**
- **Vai trò**: Khôi phục dấu tiếng Việt
- **Model**: XLM-Roberta (peterhung/vietnamese-accent-marker)
- **Chức năng**:

**1. load_trained_transformer_model()**
- Lazy load model với global cache
- Load tokenizer với `add_prefix_space=True`
- Move model to device (CUDA/CPU)
- Set model.eval()

**2. restore_accents(text)**
```python
def restore_accents(text):
    # 1. Load model & tokenizer (cached)
    model, tokenizer = load_trained_transformer_model()
    
    # 2. Tokenize và predict
    tokens, predictions = insert_accents(text, model, tokenizer)
    
    # 3. Merge subtokens (xử lý prefix ▁)
    merged = merge_tokens_and_preds(tokens, predictions)
    
    # 4. Load tags từ file (cached)
    label_list = _load_tags_set()
    
    # 5. Apply diacritics
    accented_words = get_accented_words(merged, label_list)
    
    return " ".join(accented_words)
```

**Quy trình chi tiết**:
- Split text thành tokens
- Tokenizer với `is_split_into_words=True`
- Model inference (character-level prediction)
- Merge subtokens dựa trên prefix `▁`
- Load tags từ `selected_tags_names.txt`
- Replace raw vowels với accented vowels (o→ó, a→á...)

#### **pipeline (pipeline.py)**
- **Vai trò**: Phân loại cảm xúc
- **Model**: PhoBERT (wonrax/phobert-base-vietnamese-sentiment)
- **Chức năng**:

**1. get_sentiment_pipeline()**
```python
def get_sentiment_pipeline():
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        _sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model=SENTIMENT_MODEL_NAME,
            tokenizer=SENTIMENT_MODEL_NAME
        )
    return _sentiment_pipeline
```

**2. predict_sentiment(text)**
```python
def predict_sentiment(text):
    sentiment_pipeline = get_sentiment_pipeline()
    output = sentiment_pipeline(text)
    # Output: [{'label': 'POS', 'score': 0.95}]
    return output
```

**Quy trình PhoBERT**:
1. Tokenization (BPE, 64K vocabulary)
2. Add special tokens [CLS] text [SEP]
3. Embedding (token + position + segment)
4. 12 transformer layers (768 dims, 12 heads)
5. Extract [CLS] token output
6. Classification head (768 → 3)
7. Softmax → probabilities
8. Return label + score

#### **model loader (model_loader.py)**
- **Vai trò**: Quản lý loading và caching models
- **Chức năng**:

**1. ensure_models_loaded()**
- Kiểm tra session_state.models_loaded
- Nếu chưa load → hiển thị loading screen
- Preload cả 2 models
- Set session_state.models_loaded = True
- Rerun để ẩn loading screen

**2. preload_all_models()**
- Load sentiment model với spinner
- Load accent model với spinner
- Return True/False

**Caching strategy**:
- Global variables: `_sentiment_pipeline`, `_accent_model`, `_accent_tokenizer`
- Lazy loading: chỉ load khi cần
- First time: download từ HuggingFace (1-3 phút)
- Cached: load từ disk (~/.cache/huggingface/) (10-30 giây)
- In-memory: sử dụng cached variables (< 1 giây)

### 🔗 Kết nối:
- **Nhận từ**: SERVICE LAYER
- **Sử dụng**: 
  - External: HuggingFace Hub (download models)
  - External: Transformers library (model loading)
  - External: Underthesea (word segmentation - optional)
- **Trả về**: SERVICE LAYER (processed text, predictions)

---

## 4️⃣ DOMAIN LAYER (Domain Model Layer)

### 🎯 Mục đích:
Tầng mô hình dữ liệu - định nghĩa các entities và business objects

### 📦 Components:

#### **Model (SentimentResult) - models.py**
- **Vai trò**: Domain model cho kết quả phân tích cảm xúc
- **Cấu trúc**:

```python
@dataclass
class SentimentResult:
    id: Optional[int]           # Primary key từ database
    text: str                   # Câu đã phân tích
    label: str                  # POSITIVE/NEUTRAL/NEGATIVE
    score: float                # Confidence score (0.0-1.0)
    created_at: datetime        # Timestamp
    
    def __init__(self, text, label, score, id=None, created_at=None):
        self.id = id
        self.text = text
        self.label = label
        self.score = score
        self.created_at = created_at or datetime.now()
```

**Đặc điểm**:
- Immutable data structure (dataclass)
- Type hints cho tất cả fields
- Auto-generate timestamp nếu không có
- Mapping 1-1 với database table

**Sử dụng**:
```python
# Tạo mới
sentiment = SentimentResult(
    text="tôi yêu việt nam",
    label="POSITIVE",
    score=0.95
)

# Từ database
sentiment = SentimentResult(
    id=1,
    text="tôi yêu việt nam",
    label="POSITIVE",
    score=0.95,
    created_at=datetime(2024, 1, 1)
)
```

### 🔗 Kết nối:
- **Được sử dụng bởi**: 
  - SERVICE LAYER (tạo objects)
  - STORAGE LAYER (mapping với database)
- **Không phụ thuộc**: Bất kỳ layer nào (pure domain model)

---

## 5️⃣ STORAGE LAYER (Data Access Layer)

### 🎯 Mục đích:
Tầng lưu trữ dữ liệu - quản lý truy cập database

### 📦 Components:

#### **Repository (sentiment_repo.py)**
- **Vai trò**: Repository pattern - abstraction cho data access
- **Chức năng**:

**1. save(sentiment)**
```python
def save(self, sentiment: SentimentResult) -> int:
    cursor = self.conn.cursor()
    cursor.execute(
        """
        INSERT INTO sentiments (text, label, score, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (sentiment.text, sentiment.label, 
         sentiment.score, sentiment.created_at)
    )
    self.conn.commit()
    return cursor.lastrowid  # Return ID
```

**2. get_all(limit)**
```python
def get_all(self, limit: int = 100) -> List[SentimentResult]:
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
```

**3. count_all()**
```python
def count_all(self) -> int:
    cursor = self.conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM sentiments")
    row = cursor.fetchone()
    return row['count'] if row else 0
```

**4. delete_all()**
```python
def delete_all(self):
    cursor = self.conn.cursor()
    cursor.execute("DELETE FROM sentiments")
    self.conn.commit()
```

#### **db connection (db.py)**
- **Vai trò**: Quản lý kết nối database
- **Chức năng**:

**1. get_connection()**
```python
def get_connection():
    # Tạo thư mục data nếu chưa có
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Kết nối SQLite
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    
    # Set row factory để truy cập theo tên column
    conn.row_factory = sqlite3.Row
    
    return conn
```

**2. init_db()**
```python
def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            label TEXT NOT NULL,
            score REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
```

#### **SQLite DB (sentiments.db)**
- **Vai trò**: Physical storage
- **Schema**:

```sql
CREATE TABLE sentiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    label TEXT NOT NULL,
    score REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Đặc điểm**:
- File-based database (data/sentiments.db)
- Lightweight, không cần server
- `check_same_thread=False` cho Streamlit
- `row_factory = sqlite3.Row` để truy cập theo tên

### 🔗 Kết nối:
- **Nhận từ**: SERVICE LAYER (CRUD operations)
- **Lưu trữ**: File system (sentiments.db)
- **Trả về**: SERVICE LAYER (data objects)

---

## 🔄 LUỒNG DỮ LIỆU GIỮA CÁC LAYER

### Ví dụ: User phân tích câu "toi yeu viet nam"

```
1. UI LAYER
   ↓ User nhập text và click "Phân loại"
   ↓ pages.py gọi service.analyze_sentiment("toi yeu viet nam")

2. SERVICE LAYER
   ↓ sentiment_service.py nhận request
   ↓ Gọi validate_text() → NLP LAYER
   ↓ Gọi normalize_text() → NLP LAYER
   ↓ Gọi restore_accents() → NLP LAYER

3. NLP LAYER
   ↓ preprocessing.py: validate (5-50 chars) ✓
   ↓ preprocessing.py: normalize (strip, regex) → "toi yeu viet nam"
   ↓ preprocessing.py: check diacritics → False
   ↓ accent_restorer.py: restore accents
   ↓   - Load XLM-Roberta model (cached)
   ↓   - Tokenize: ['▁toi', '▁yeu', '▁viet', '▁nam']
   ↓   - Predict diacritics
   ↓   - Apply accents → "tôi yêu việt nam"
   ↓ pipeline.py: predict sentiment
   ↓   - Load PhoBERT model (cached)
   ↓   - Tokenize + Embedding
   ↓   - 12 transformer layers
   ↓   - Classification → {'label': 'POS', 'score': 0.95}

4. SERVICE LAYER (tiếp)
   ↓ Convert label: POS → POSITIVE
   ↓ Tạo SentimentResult object → DOMAIN LAYER
   ↓ Gọi repository.save() → STORAGE LAYER

5. STORAGE LAYER
   ↓ sentiment_repo.py: INSERT INTO sentiments
   ↓ db.py: execute SQL
   ↓ sentiments.db: lưu record
   ↓ Return sentiment_id = 1

6. SERVICE LAYER (tiếp)
   ↓ Return {"text": "tôi yêu việt nam", "sentiment": "POSITIVE"}

7. UI LAYER
   ↓ pages.py nhận result
   ↓ components.py: render_sentiment_result()
   ↓ Hiển thị badge POSITIVE, score 95%, JSON
   ↓ Cập nhật history table
```

---

## 🎯 LỢI ÍCH CỦA KIẾN TRÚC LAYERED

### 1. **Separation of Concerns** (Tách biệt trách nhiệm)
- Mỗi layer có một trách nhiệm rõ ràng
- UI chỉ lo hiển thị, không lo logic
- Service chỉ lo nghiệp vụ, không lo database
- NLP chỉ lo xử lý text, không lo UI

### 2. **Maintainability** (Dễ bảo trì)
- Thay đổi UI không ảnh hưởng NLP
- Thay đổi database không ảnh hưởng Service
- Dễ debug: biết lỗi ở layer nào

### 3. **Testability** (Dễ test)
- Test từng layer độc lập
- Mock dependencies dễ dàng
- Unit test cho từng component

### 4. **Reusability** (Tái sử dụng)
- Components có thể dùng lại
- Service có thể gọi từ nhiều UI
- NLP models có thể dùng cho nhiều projects

### 5. **Scalability** (Dễ mở rộng)
- Thêm models mới vào NLP layer
- Thêm UI components mới
- Thay đổi database (SQLite → PostgreSQL)
- Thêm caching layer

---

## 📊 SO SÁNH VỚI CÁC PATTERN KHÁC

### Layered vs Monolithic:
```
Monolithic:          Layered:
┌──────────┐        ┌──────────┐
│   All    │        │    UI    │
│   in     │        ├──────────┤
│   One    │   vs   │ Service  │
│  File    │        ├──────────┤
│          │        │   NLP    │
└──────────┘        ├──────────┤
                    │ Storage  │
                    └──────────┘
```

### Layered vs Microservices:
```
Layered (Monolith):     Microservices:
┌──────────────┐        ┌─────┐ ┌─────┐ ┌─────┐
│  UI Layer    │        │ UI  │ │ NLP │ │ DB  │
├──────────────┤   vs   │ API │ │ API │ │ API │
│Service Layer │        └─────┘ └─────┘ └─────┘
├──────────────┤           ↓       ↓       ↓
│  NLP Layer   │        Network  Network Network
├──────────────┤
│Storage Layer │
└──────────────┘
```

Hệ thống của bạn sử dụng **Layered Monolith** - phù hợp cho:
- Ứng dụng vừa và nhỏ
- Team nhỏ
- Deployment đơn giản
- Performance tốt (no network overhead)
