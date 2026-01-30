#!/bin/bash

# 3D Video Downloader - Setup Script
# Run this script to set up the development environment

set -e

echo "🚀 3D Video Downloader - Setup Script"
echo "======================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Install Python 3.8+ and try again"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python ${PYTHON_VERSION}${NC}"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ pip3 is installed${NC}"

# Navigate to script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo ""
echo "📁 Project Directory: $PROJECT_DIR"

# Setup backend
echo ""
echo "🔧 Setting up backend..."
cd "$PROJECT_DIR/backend"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}→ Virtual environment already exists${NC}"
fi

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # macOS/Linux
    source venv/bin/activate
fi

echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created (configure as needed)${NC}"
else
    echo -e "${YELLOW}→ .env file already exists${NC}"
fi

# Create temp directory
mkdir -p temp
echo -e "${GREEN}✓ Temp directory created${NC}"

# Backend summary
echo ""
echo "✅ Backend setup complete!"
echo "   Start backend: python app.py"
echo "   Backend URL: http://localhost:8000"

# Frontend instructions
echo ""
echo "📦 Frontend Setup"
echo "================="
echo "Navigate to: $PROJECT_DIR/frontend"
echo ""
echo "Option 1 - Python HTTP Server:"
echo "  cd frontend && python -m http.server 3000"
echo ""
echo "Option 2 - Node.js http-server:"
echo "  npx http-server -p 3000"
echo ""
echo "Then open: http://localhost:3000"

# Final instructions
echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "Next steps:"
echo "1. Configure backend .env file (if needed)"
echo "2. Start backend: cd backend && python app.py"
echo "3. In another terminal, start frontend server (see options above)"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "For production deployment, see: docs/DEPLOYMENT.md"
echo ""
