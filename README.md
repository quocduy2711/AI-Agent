# 🏥 AI Multi-Agent Healthcare System

Hệ thống tư vấn sức khỏe thông minh được xây dựng bằng **Multi-Agent Architecture** với **FastAPI** backend và **Streamlit** frontend. Hệ thống sử dụng 5 agents độc lập phối hợp để thu thập, xử lý và cung cấp tư vấn sức khỏe.

## 📋 Mục Lục

- [Tính Năng](#tính-năng)
- [Kiến Trúc Hệ Thống](#kiến-trúc-hệ-thống)
- [Yêu Cầu Hệ Thống](#yêu-cầu-hệ-thống)
- [Cài Đặt](#cài-đặt)
- [Chạy Hệ Thống](#chạy-hệ-thống)
- [Cấu Trúc Dự Án](#cấu-trúc-dự-án)
- [API Documentation](#api-documentation)
- [Các Agents](#các-agents)
- [Lưu Ý Quan Trọng](#lưu-ý-quan-trọng)

## ✨ Tính Năng

- **🤖 Multi-Agent Architecture**: 5 agents độc lập hoạt động song song
- **🖼️ Xử Lý Hình Ảnh**: Phân tích ảnh y tế bằng AI Vision
- **📊 Machine Learning**: Dự đoán lâm sàng dựa trên ML
- **🔍 Tìm Kiếm Xã Hội**: Tìm kiếm thông tin liên quan
- **💬 Tư Vấn Thông Minh**: Tổng hợp và đưa ra lời tư vấn
- **⚡ Xử Lý Concurrent**: Đa xử lý song song để tăng tốc độ
- **💾 Cơ Sở Dữ Liệu Y Tế**: Lưu trữ và quản lý dữ liệu
- **🎨 Giao Diện Thân Thiện**: Streamlit UI dễ sử dụng

## 🏗️ Kiến Trúc Hệ Thống

```
┌─────────────────────────────────────────┐
│     Frontend (Streamlit)                │
│     - Chat Interface                    │
│     - File Upload                       │
│     - Display Results                   │
└────────────────┬────────────────────────┘
                 │ HTTP Requests
┌────────────────▼────────────────────────┐
│     FastAPI Main Orchestrator           │
│     - Route Management                  │
│     - Agent Coordination                │
│     - Result Aggregation                │
└────────────────┬────────────────────────┘
                 │
    ┌────────────┼────────────┬──────────┐
    │            │            │          │
    ▼            ▼            ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌──────────┐
│ Intake │ │ Vision │ │Clinical│ │  Social  │
│ Agent  │ │ Agent  │ │ Agent  │ │  Agent   │
└────────┘ └────────┘ └────────┘ └──────────┘
    │            │            │          │
    └────────────┼────────────┴──────────┘
                 │
    ┌────────────▼──────────────────┐
    │   Response/Doctor Agent       │
    │   - Synthesize Results        │
    │   - Generate Recommendations  │
    └───────────────────────────────┘
                 │
    ┌────────────▼──────────────────┐
    │   Healthcare Database         │
    │   - Store Data                │
    │   - Query Results             │
    └───────────────────────────────┘
```

## 📦 Yêu Cầu Hệ Thống

- **Python**: 3.9+
- **OS**: Windows, macOS, Linux
- **RAM**: Tối thiểu 4GB
- **Internet**: Kết nối để sử dụng Google Generative AI

## 🚀 Cài Đặt

### 1. Clone hoặc Tải Dự Án

```bash
cd "MAS - Multi-Agent System - Done"
```

### 2. Tạo Virtual Environment (Khuyến nghị)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Cài Đặt Dependencies

```bash
pip install -r requirements.txt
```

### 4. Cấu Hình Environment Variables

Tạo file `.env` trong thư mục gốc:

```env
GOOGLE_API_KEY=your_google_generative_ai_key_here
```

## 🎯 Chạy Hệ Thống

### Terminal 1: Chạy FastAPI Backend

```bash
cd MAS\ -\ Multi-Agent\ System\ -\ Done
python -m uvicorn app.main:app --reload --port 8000
```

Backend sẽ chạy tại: `http://localhost:8000`

**Swagger UI**: `http://localhost:8000/docs`

### Terminal 2: Chạy Streamlit Frontend

```bash
streamlit run frontend/app.py
```

Frontend sẽ mở tại: `http://localhost:8501`

## 📁 Cấu Trúc Dự Án

```
MAS - Multi-Agent System - Done/
├── README.md                          # Tài liệu dự án
├── requirements.txt                   # Python dependencies
├── train_model.py                     # Training script
├── huong_dan_setup.md                 # Hướng dẫn setup
├── prompts_test.md                    # Test prompts
│
├── app/
│   ├── __init__.py
│   ├── main.py                        # FastAPI Main Orchestrator
│   ├── agents/
│   │   ├── intake_agent.py           # Agent 1: Thu thập thông tin
│   │   ├── vision_agent.py           # Agent 2: Xử lý hình ảnh
│   │   ├── clinical_ml_agent.py      # Agent 3: ML Clinical
│   │   ├── social_agent.py           # Agent 4: Tìm kiếm xã hội
│   │   └── response_agent.py         # Agent 5: Tổng hợp & tư vấn
│   └── tools/
│       ├── healthcare_db.py          # Cơ sở dữ liệu
│       └── healthcare_ml.py          # ML utilities
│
├── frontend/
│   └── app.py                         # Streamlit UI
│
├── data/
│   └── healthcare_dataset.csv         # Dataset mẫu
│
├── models/                            # Lưu trữ trained models
└── temp_uploads/                      # Thư mục upload tạm thời
```

## 🤖 Các Agents

### 1. **Intake Router Agent** (`intake_agent.py`)
- Nhận thông tin ban đầu từ người dùng
- Điều phối luồng xử lý
- Lọc và chuẩn bị dữ liệu

### 2. **Vision Diagnosis Agent** (`vision_agent.py`)
- Phân tích ảnh y tế
- Nhận diện bất thường trong hình ảnh
- Cung cấp mô tả chi tiết

### 3. **Clinical ML Agent** (`clinical_ml_agent.py`)
- Dự đoán lâm sàng bằng ML
- Tính điểm rủi ro
- Phân loại triệu chứng

### 4. **Social Scan Agent** (`social_agent.py`)
- Tìm kiếm thông tin liên quan
- Tìm các ca bệnh tương tự
- Cung cấp tài liệu tham khảo

### 5. **Doctor Synthesizer Agent** (`response_agent.py`)
- Tổng hợp kết quả từ 4 agents
- Tạo kế hoạch hành động
- Đưa ra lời tư vấn chuyên nghiệp

## 📚 API Documentation

### Main Endpoints

#### POST `/process`
Xử lý input từ người dùng và trả về tư vấn sức khỏe

**Request:**
```json
{
  "user_message": "Tôi bị sốt 39 độ",
  "session_id": "abc123"
}
```

**Response:**
```json
{
  "session_id": "abc123",
  "intake_result": "...",
  "vision_result": "...",
  "clinical_result": "...",
  "social_result": "...",
  "final_recommendation": "..."
}
```

#### POST `/upload-image`
Upload hình ảnh để phân tích

**Request:**
- Form data với file image

**Response:**
```json
{
  "status": "success",
  "analysis": "Phân tích hình ảnh..."
}
```

## 🔧 Cấu Hình

### Dependencies

```
fastapi              # Web framework
uvicorn              # ASGI server
python-multipart     # File upload support
scikit-learn         # ML library
pandas               # Data processing
numpy                # Numerical computing
joblib               # Model persistence
google-generativeai   # AI API
Pillow               # Image processing
streamlit            # Frontend framework
requests             # HTTP client
python-dotenv        # Environment variables
```

## ⚠️ Lưu Ý Quan Trọng

1. **⚕️ Tuyên Bố Miễn Trách**
   - Kết quả từ hệ thống chỉ mang tính **tham khảo**
   - **KHÔNG thay thế** tư vấn từ bác sĩ chuyên khoa
   - Luôn đi khám bác sĩ để chẩn đoán chính xác

2. **🚨 Tình Huống Khẩn Cấp**
   - Đau ngực, khó thở → Gọi cấp cứu ngay
   - Sốt cao không hạ → Đi bệnh viện
   - Bất tỉnh, co giật → Gọi 911/cấp cứu

3. **🔐 Bảo Mật Dữ Liệu**
   - Không chia sẻ dữ liệu cá nhân
   - Tuân thủ GDPR và các quy định y tế
   - Mã hóa dữ liệu nhạy cảm

4. **🔑 API Keys**
   - Giữ bí mật Google API Key
   - Không commit .env file lên repository

## 🐛 Troubleshooting

### Backend không kết nối được
```bash
# Kiểm tra port 8000 đã được sử dụng
netstat -tuln | grep 8000

# Chạy backend với port khác
python -m uvicorn app.main:app --port 8001
```

### Frontend không thể kết nối API
- Kiểm tra backend đã chạy
- Verify API_URL trong `frontend/app.py`
- Kiểm tra firewall settings

### Lỗi Google API
- Kiểm tra `.env` có `GOOGLE_API_KEY`
- Verify API Key hợp lệ
- Kiểm tra quota API

## 📝 Training Model

Để train lại model ML:

```bash
python train_model.py
```

Các model sẽ được lưu trong thư mục `models/`

## 🤝 Đóng Góp

Để đóng góp:

1. Fork dự án
2. Tạo branch feature: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add some AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Open Pull Request

## 📄 License

Dự án này được cấp phép dưới MIT License - xem file LICENSE để chi tiết.

## 👨‍💻 Tác Giả

**AI Healthcare Development Team**

## 📞 Hỗ Trợ

- Kiểm tra file `huong_dan_setup.md` để hướng dẫn chi tiết
- Xem `prompts_test.md` cho các ví dụ test

## 🎓 Tài Liệu Tham Khảo

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Generative AI](https://ai.google.dev/)
- [Multi-Agent Systems](https://en.wikipedia.org/wiki/Multi-agent_system)

---

**Last Updated**: January 2026  
**Status**: ✅ Production Ready
