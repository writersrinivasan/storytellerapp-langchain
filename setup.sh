#!/bin/bash

# Setup script for LangChain Interactive Storyteller
# This script sets up the development environment and prepares the application for running

echo "🎭 LangChain Interactive Storyteller - Setup Script"
echo "=================================================="

# Check Python version
python_version=$(python3 --version 2>&1 | grep -o '[0-9]\+\.[0-9]\+' | head -1)
echo "📋 Python version: $python_version"

if [[ $(echo "$python_version 3.8" | awk '{print ($1 >= $2)}') == 0 ]]; then
    echo "❌ Error: Python 3.8+ is required. Current version: $python_version"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "📁 Virtual environment already exists"
fi

# Activate virtual environment
echo "🚀 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚙️ Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env file and add your OpenAI API key"
    echo "   Required: OPENAI_API_KEY=your_api_key_here"
else
    echo "📋 .env file already exists"
fi

# Check for OpenAI API key
if ! grep -q "OPENAI_API_KEY=sk-" .env 2>/dev/null; then
    echo "⚠️  Warning: OpenAI API key not found in .env file"
    echo "   Please add: OPENAI_API_KEY=your_api_key_here"
fi

# Create logs directory
mkdir -p logs
echo "📁 Created logs directory"

# Run tests to verify setup
echo "🧪 Running test suite to verify setup..."
if python test_suite.py > logs/setup_test.log 2>&1; then
    echo "✅ All tests passed - setup complete!"
else
    echo "⚠️  Some tests failed - check logs/setup_test.log for details"
    echo "   You can still run the application, but some features may not work correctly"
fi

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "📋 Next Steps:"
echo "1. Edit .env file and add your OpenAI API key"
echo "2. Run the Streamlit app: streamlit run streamlit_app.py"
echo "   Or run the FastAPI app: python fastapi_app.py"
echo ""
echo "🔗 Quick Commands:"
echo "   • Streamlit app: streamlit run streamlit_app.py"
echo "   • FastAPI app:   python fastapi_app.py"
echo "   • Run tests:     python test_suite.py"
echo "   • View logs:     tail -f logs/app.log"
echo ""
echo "📚 Documentation: See README.md for detailed usage instructions"
echo ""

# Deactivate virtual environment
deactivate

echo "Happy storytelling! 📖✨"
