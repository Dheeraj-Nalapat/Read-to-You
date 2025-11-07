#!/bin/bash
# Reader - Text-to-Speech Assistant Launcher

echo "🚀 Starting Reader - Text-to-Speech Assistant"
echo "=============================================="

# Check if conda is available
if command -v conda &> /dev/null; then
    echo "📦 Activating conda environment 'Reader'..."
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate Reader
else
    echo "⚠️  Conda not found. Make sure to activate your Python environment manually."
fi

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Please run this script from the Reader directory."
    exit 1
fi

# Check if dependencies are installed
echo "🔍 Checking dependencies..."
python -c "import streamlit, torch, transformers, pygame, gtts" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Missing dependencies. Installing..."
    pip install -r requirements.txt
fi

# Run tests
echo "🧪 Running quick test..."
python -c "from tts_module import SimpleTTS; print('✅ TTS ready')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  TTS test failed, but continuing..."
fi

# Start the application
echo "🌐 Starting Streamlit application..."
echo "   Open your browser to: http://localhost:8501"
echo "   Press Ctrl+C to stop the application"
echo ""

streamlit run app.py
