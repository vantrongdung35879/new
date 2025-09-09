# IELTS Learning Platform - Nền tảng học tiếng Anh toàn diện

## Tổng quan

Đây là một nền tảng học tiếng Anh IELTS toàn diện với AI, bao gồm các tính năng học từ vựng, ngữ pháp, viết, nói, nghe và đánh giá tự động từ band 1.0-9.0.

## Tính năng chính

### 🎯 Học tập thông minh
- **Spaced Repetition**: Thuật toán SM-2 để tối ưu hóa việc ôn tập
- **AI Explain**: Giải thích chi tiết câu trả lời sai bằng AI
- **Adaptive Learning**: Điều chỉnh độ khó theo trình độ người học

### 🗣️ Luyện phát âm
- **Text-to-Speech**: Nghe phát âm chuẩn
- **Speech-to-Text**: Nhận diện giọng nói
- **Pronunciation Check**: Đánh giá độ chính xác phát âm
- **Feedback chi tiết**: Phân tích từng từ và đưa ra gợi ý

### 📊 Theo dõi tiến độ
- **Dashboard cá nhân**: Thống kê chi tiết tiến độ học tập
- **Streak tracking**: Theo dõi chuỗi ngày học liên tiếp
- **Level progression**: Tiến độ từ A0 đến C1
- **Skill analysis**: Phân tích điểm mạnh/yếu theo kỹ năng

### 🎮 Gamification
- **Points system**: Hệ thống điểm thưởng
- **Achievements**: Huy hiệu thành tích
- **Leaderboard**: Bảng xếp hạng
- **Daily goals**: Mục tiêu hàng ngày

## Kiến trúc hệ thống

### Backend (Flask)
- **API RESTful**: Quản lý người dùng, câu hỏi, tiến độ
- **AI Integration**: Tích hợp OpenAI/Gemini API
- **Speech Services**: TTS/STT với SpeechRecognition
- **Database**: SQLite với SQLAlchemy ORM
- **Authentication**: JWT tokens

### Frontend (React)
- **Modern UI**: Giao diện hiện đại với Tailwind CSS
- **Responsive Design**: Tương thích mọi thiết bị
- **State Management**: Zustand cho quản lý state
- **Component Library**: shadcn/ui components
- **Real-time Updates**: Cập nhật tiến độ theo thời gian thực

## Cài đặt và chạy

### Yêu cầu hệ thống
- Python 3.11+
- Node.js 18+
- npm/pnpm

### Backend Setup

1. **Tạo virtual environment**:
```bash
cd ielts_learning_backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc venv\Scripts\activate  # Windows
```

2. **Cài đặt dependencies**:
```bash
pip install -r requirements.txt
```

3. **Cấu hình environment variables**:
```bash
# Tạo file .env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=your-openai-api-key  # Optional
GEMINI_API_KEY=your-gemini-api-key  # Optional
```

4. **Chạy backend**:
```bash
python src/main.py
```

Backend sẽ chạy tại: http://localhost:5000

### Frontend Setup

1. **Cài đặt dependencies**:
```bash
cd ielts_learning_frontend
pnpm install
# hoặc npm install
```

2. **Chạy development server**:
```bash
pnpm run dev
# hoặc npm run dev
```

Frontend sẽ chạy tại: http://localhost:5173

## Cấu hình API Keys

Để sử dụng đầy đủ tính năng AI, bạn cần cấu hình API keys:

### OpenAI API
1. Đăng ký tại: https://platform.openai.com/
2. Tạo API key
3. Thêm vào file .env hoặc cấu hình trong ứng dụng

### Google Gemini API
1. Đăng ký tại: https://makersuite.google.com/
2. Tạo API key
3. Thêm vào file .env hoặc cấu hình trong ứng dụng

## Cấu trúc thư mục

```
ielts_learning_platform/
├── ielts_learning_backend/
│   ├── src/
│   │   ├── models/          # Database models
│   │   ├── routes/          # API routes
│   │   ├── services/        # Business logic
│   │   ├── config.py        # Configuration
│   │   └── main.py          # Application entry point
│   └── requirements.txt
├── ielts_learning_frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── stores/          # State management
│   │   ├── lib/             # Utilities
│   │   └── App.jsx          # Main app component
│   ├── package.json
│   └── index.html
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Đăng ký
- `POST /api/auth/login` - Đăng nhập
- `POST /api/auth/logout` - Đăng xuất
- `GET /api/auth/profile` - Lấy thông tin profile

### Questions
- `GET /api/questions` - Lấy danh sách câu hỏi
- `POST /api/questions/{id}/answer` - Gửi câu trả lời
- `GET /api/questions/stats` - Thống kê câu hỏi
- `GET /api/questions/review-queue` - Danh sách ôn tập

### AI Services
- `POST /api/ai/explain` - Giải thích câu trả lời
- `POST /api/ai/assess-writing` - Đánh giá bài viết
- `POST /api/ai/assess-speaking` - Đánh giá bài nói

### Speech Services
- `POST /api/speech/text-to-speech` - Chuyển text thành speech
- `POST /api/speech/speech-to-text` - Chuyển speech thành text
- `POST /api/speech/pronunciation-check` - Kiểm tra phát âm

## Tính năng nâng cao

### Spaced Repetition Algorithm (SM-2)
- Tự động điều chỉnh khoảng thời gian ôn tập
- Tối ưu hóa việc ghi nhớ dài hạn
- Ưu tiên câu hỏi khó và quan trọng

### AI-Powered Features
- **Smart Explanations**: Giải thích thông minh dựa trên lỗi sai
- **Personalized Feedback**: Phản hồi cá nhân hóa theo trình độ
- **Content Generation**: Tự động tạo câu hỏi mới

### Responsive Design
- **Mobile-first**: Thiết kế ưu tiên mobile
- **Touch-friendly**: Giao diện thân thiện với cảm ứng
- **Cross-platform**: Hoạt động trên mọi thiết bị

## Troubleshooting

### Lỗi thường gặp

1. **Backend không khởi động được**:
   - Kiểm tra Python version (cần 3.11+)
   - Đảm bảo đã activate virtual environment
   - Kiểm tra port 5000 có bị chiếm không

2. **Frontend không kết nối được backend**:
   - Đảm bảo backend đang chạy
   - Kiểm tra CORS settings
   - Xem console browser để debug

3. **Tính năng AI không hoạt động**:
   - Kiểm tra API keys đã được cấu hình
   - Đảm bảo có kết nối internet
   - Kiểm tra quota API

4. **Microphone không hoạt động**:
   - Cấp quyền truy cập microphone cho browser
   - Kiểm tra thiết bị audio
   - Thử trên HTTPS (required cho microphone)

## Đóng góp

Nếu bạn muốn đóng góp cho dự án:

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.

## Liên hệ

Nếu có thắc mắc hoặc cần hỗ trợ, vui lòng tạo issue trên GitHub.

---

**Chúc bạn học tiếng Anh hiệu quả! 🚀**

# new
