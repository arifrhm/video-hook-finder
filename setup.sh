#!/bin/bash

# Video Hook Finder Setup Script
echo "🎬 Setting up Video Hook Finder..."

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is not installed. Please install FFmpeg first:"
    echo "   macOS: brew install ffmpeg"
    echo "   Ubuntu: sudo apt install ffmpeg"
    echo "   Windows: Download from https://ffmpeg.org/"
    exit 1
fi

echo "✅ FFmpeg found: $(ffmpeg -version | head -n1)"

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
if [[ $(echo "$python_version < 3.11" | bc -l) -eq 1 ]]; then
    echo "❌ Python 3.11+ required. Found: $python_version"
    exit 1
fi

echo "✅ Python version: $(python3 --version)"

# Check Node.js version
node_version=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [[ $node_version -lt 18 ]]; then
    echo "❌ Node.js 18+ required. Found: v$node_version"
    exit 1
fi

echo "✅ Node.js version: $(node --version)"

# Setup Backend
echo "🔧 Setting up backend..."
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

echo "✅ Backend setup complete"

# Setup Frontend
echo "🔧 Setting up frontend..."
cd ../frontend

# Install dependencies
npm install

# Create environment file
echo "VITE_BACKEND_URL=http://localhost:8000/api/v1" > .env

echo "✅ Frontend setup complete"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p /tmp/uploads /tmp/outputs /tmp/clips

echo "✅ Directories created"

# Return to root
cd ..

echo ""
echo "🎉 Setup complete! To start the application:"
echo ""
echo "1. Start the backend:"
echo "   cd backend"
echo "   source .venv/bin/activate"
echo "   uvicorn app.main:app --reload --port 8000"
echo ""
echo "2. Start the frontend (in a new terminal):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "3. Open your browser: http://localhost:5173"
echo ""
echo "Or use Docker:"
echo "   docker-compose up --build"
