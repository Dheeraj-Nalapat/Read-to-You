# 📖 Reader - Self-hosted Text-to-Speech Assistant

A simple, self-hosted assistant that reads text aloud using AI. Perfect for articles, notes, documents, and any text content you want to listen to.

## ✨ Features

- **🎤 Self-hosted TTS**: Uses local AI models, no data sent to external services
- **🎛️ Simple Controls**: Play, pause, stop, and resume functionality
- **🌐 Web Interface**: Clean, intuitive Streamlit-based UI
- **📱 Responsive Design**: Works on desktop and mobile devices
- **💾 Audio Export**: Download generated audio files
- **🔒 Privacy-focused**: All processing happens on your machine
- **🧩 Modular Design**: Easy to extend with new features

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- 4GB+ RAM (for TTS models)
- Internet connection (for initial model download)

### Installation

1. **Clone or download the project:**

   ```bash
   git clone <repository-url>
   cd Reader
   ```

2. **Create a virtual environment:**

   ```bash
   python -m venv reader_env
   source reader_env/bin/activate  # On Windows: reader_env\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**

   ```bash
   streamlit run app.py
   ```

5. **Open your browser:**
   Navigate to `http://localhost:8501`

## 🧪 Testing

Run the test suite to verify everything works:

```bash
# Run all tests
python test_reader.py

# Run specific tests
python test_reader.py tts          # Test TTS only
python test_reader.py player       # Test audio player only
python test_reader.py integration  # Test integration only
```

## 📁 Project Structure

```
Reader/
├── app.py              # Main Streamlit application
├── tts_module.py       # Text-to-speech functionality
├── audio_player.py     # Audio playback controls
├── test_reader.py      # Test suite
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🎯 Usage

### Basic Usage

1. **Enter Text**: Paste or type your text in the text area
2. **Generate Audio**: Click "Generate Audio" to create speech
3. **Play Audio**: Use the playback controls to listen
4. **Download**: Save the audio file if needed

### Sample Text

Click "Sample Text" to load example content and test the system.

### Controls

- **▶️ Play**: Start or resume playback
- **⏸️ Pause**: Pause current playback
- **⏹️ Stop**: Stop and reset playback
- **💾 Download**: Save audio file to your computer

## 🔧 Configuration

### TTS Models

The system automatically tries different TTS models in order of preference:

1. `microsoft/speecht5_tts` (recommended)
2. `facebook/fastspeech2-en-ljspeech`
3. Fallback options

### Audio Settings

- **Sample Rate**: 22050 Hz
- **Format**: WAV
- **Channels**: Stereo

## 🛠️ Development

### Adding New Features

The modular design makes it easy to extend:

- **TTS Module**: Add new models or voices
- **Audio Player**: Enhance playback controls
- **Web Interface**: Add new UI components
- **File Support**: Add PDF, DOCX, or other format readers

### Code Structure

- `tts_module.py`: Handles text-to-speech conversion
- `audio_player.py`: Manages audio playback and controls
- `app.py`: Streamlit web interface and main logic
- `test_reader.py`: Comprehensive test suite

## 🐛 Troubleshooting

### Common Issues

**"No TTS model could be loaded"**

- Ensure you have internet connection for initial model download
- Check available RAM (4GB+ recommended)
- Try running: `python test_reader.py tts`

**"Failed to initialize audio player"**

- Install system audio dependencies
- On Ubuntu: `sudo apt-get install libsdl2-mixer-2.0-0`
- On macOS: `brew install sdl2_mixer`

**"Audio not playing"**

- Check system volume
- Verify audio file was generated successfully
- Try downloading and playing the audio file manually

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📋 Requirements

### System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB for models and dependencies

### Python Dependencies

- `streamlit`: Web interface
- `torch`: PyTorch for AI models
- `transformers`: Hugging Face transformers
- `soundfile`: Audio file handling
- `librosa`: Audio processing
- `pygame`: Audio playback
- `numpy`: Numerical operations

## 🔮 Future Enhancements

- [ ] PDF document support
- [ ] Multiple voice options
- [ ] Speed control
- [ ] Bookmarking and notes
- [ ] Batch processing
- [ ] API endpoint
- [ ] Mobile app
- [ ] Cloud sync

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is open source. Feel free to use, modify, and distribute.

## 🆘 Support

If you encounter issues:

1. Check the troubleshooting section
2. Run the test suite
3. Check system requirements
4. Open an issue with details

## 🎉 Acknowledgments

- Hugging Face for TTS models
- Streamlit for the web framework
- PyTorch for AI capabilities
- The open-source community

---

**Happy Reading! 📖✨**
