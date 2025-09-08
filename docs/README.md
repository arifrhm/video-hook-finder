# Video Hook Finder

A web application that automatically finds the most engaging 8-second segment in videos using AI analysis of motion, audio, and visual content.

## 🚀 Features

- **Automatic Hook Detection**: Uses optical flow, audio analysis, and optional CLIP/emotion analysis
- **Modern UI**: React + Vite frontend with drag-and-drop upload
- **SOLID Architecture**: Clean, modular backend following SOLID principles
- **FFmpeg Integration**: Efficient video processing and cutting
- **Real-time Progress**: Live progress tracking during processing

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **SOLID Principles**: Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **Modular Services**: Separate services for extraction, analysis, scoring, and cutting
- **Dependency Injection**: Clean separation of concerns with repository pattern

### Frontend (React + Vite + TypeScript)
- **Modern React**: Hooks, TypeScript, and functional components
- **Responsive Design**: Tailwind CSS for beautiful, mobile-friendly UI
- **Real-time Updates**: Progress tracking and error handling

## 📁 Project Structure

```
video-hook-finder/
├── backend/                     # FastAPI server
│   ├── app/
│   │   ├── api/                # API routes
│   │   ├── services/           # Business logic (SOLID)
│   │   ├── repositories/       # Data access layer
│   │   ├── utils/              # Utilities and interfaces
│   │   └── main.py             # FastAPI app
│   └── requirements.txt
├── frontend/                   # React + Vite
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── hooks/              # Custom hooks
│   │   ├── services/           # API client
│   │   └── App.tsx
│   └── package.json
└── docs/                       # Documentation
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- FFmpeg (must be in PATH)

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd video-hook-finder/backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify FFmpeg installation**:
   ```bash
   ffmpeg -version
   ```

5. **Run the server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd video-hook-finder/frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Create environment file**:
   ```bash
   echo "VITE_BACKEND_URL=http://localhost:8000/api/v1" > .env
   ```

4. **Run the development server**:
   ```bash
   npm run dev
   ```

5. **Open your browser**: http://localhost:5173

## 🔧 Configuration

### Backend Configuration

Edit `backend/app/config.py` to customize:

- **File paths**: Upload, output, and clips directories
- **FFmpeg settings**: Binary path, thread count
- **Analysis weights**: Motion, audio, CLIP, emotion weights
- **Optional analyzers**: Enable/disable CLIP and emotion analysis

### Frontend Configuration

Edit `frontend/.env` to customize:

- **Backend URL**: API endpoint URL
- **Timeout settings**: Request timeout values

## 📊 How It Works

### 1. Video Upload
- User uploads video via drag-and-drop interface
- File is saved to temporary storage

### 2. Video Processing
- **Frame Extraction**: Extract frames at 1 FPS using FFmpeg
- **Audio Extraction**: Extract audio as WAV file
- **Motion Analysis**: Calculate optical flow between frames
- **Audio Analysis**: Calculate RMS loudness per second
- **Optional Analysis**: CLIP similarity and face emotion detection

### 3. Score Aggregation
- Normalize all scores to 0-1 range
- Apply configurable weights to combine scores
- Use sliding window to find best 8-second segment

### 4. Video Cutting
- Cut the selected segment using FFmpeg
- Provide download link for the result

## 🎯 SOLID Principles Implementation

| Principle | Implementation |
|-----------|----------------|
| **Single Responsibility** | Each service handles one specific task (extraction, analysis, scoring, cutting) |
| **Open-Closed** | Optional analyzers can be added without modifying existing code |
| **Liskov Substitution** | All analyzers implement common interfaces |
| **Interface Segregation** | Clients only depend on interfaces they use |
| **Dependency Inversion** | High-level modules depend on abstractions, not concretions |

## 🚀 API Endpoints

### POST `/api/v1/upload`
Upload a video file for processing.

**Request**: Multipart form data with video file
**Response**: 
```json
{
  "video_id": "uuid",
  "path": "/tmp/uploads/uuid_video.mp4",
  "filename": "video.mp4",
  "size": 1234567
}
```

### POST `/api/v1/process/{video_id}`
Process video to find best hook segment.

**Response**:
```json
{
  "video_id": "uuid",
  "start_second": 12.3,
  "total_score": 0.87,
  "duration": 8,
  "scores": [0.1, 0.2, 0.3, ...]
}
```

### POST `/api/v1/cut/{video_id}`
Cut video segment from specified start time.

**Request**:
```json
{
  "start_second": 12.3
}
```

**Response**:
```json
{
  "video_id": "uuid",
  "clip_url": "/api/v1/download/uuid_clip_12.3s.mp4",
  "start_second": 12.3,
  "duration": 8,
  "file_size": 123456
}
```

### GET `/api/v1/download/{filename}`
Download the cut video clip.

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 🐳 Docker Support

### Development with Docker Compose
```bash
docker-compose up --build
```

This will start both backend and frontend services.

## 📈 Performance Tips

1. **FFmpeg Optimization**: Use `-threads` parameter for multi-core processing
2. **GPU Acceleration**: Consider GPU-based optical flow for large videos
3. **Caching**: Implement Redis caching for processed results
4. **CDN**: Use CDN for video file delivery

## 🔒 Security Considerations

1. **File Validation**: Validate uploaded file types and sizes
2. **Rate Limiting**: Implement rate limiting for API endpoints
3. **Authentication**: Add user authentication for production use
4. **CORS**: Configure CORS properly for production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Follow SOLID principles
4. Add tests for new features
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Ensure FFmpeg is installed and in PATH
2. **Port conflicts**: Change ports in configuration files
3. **Memory issues**: Reduce video resolution or use streaming
4. **CORS errors**: Check backend CORS configuration

### Getting Help

- Check the logs in `backend/logs/app.log`
- Verify all dependencies are installed
- Ensure FFmpeg is working: `ffmpeg -version`
