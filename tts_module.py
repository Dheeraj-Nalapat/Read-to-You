"""
Text-to-Speech module using self-hosted models.
Supports multiple TTS backends for flexibility.
"""

import logging
import tempfile
from typing import Optional
import torch
from transformers import pipeline
import soundfile as sf

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TTSModel:
    """Self-hosted TTS model wrapper."""

    def __init__(
        self, model_name: str = "microsoft/speecht5_tts", device: str = "auto"
    ):
        """
        Initialize TTS model.

        Args:
            model_name: Hugging Face model name for TTS
            device: Device to run on ('cpu', 'cuda', or 'auto')
        """
        self.model_name = model_name
        self.device = (
            device
            if device != "auto"
            else ("cuda" if torch.cuda.is_available() else "cpu")
        )
        self.pipeline = None
        self._load_model()

    def _load_model(self):
        """Load the TTS model."""
        try:
            logger.info(f"Loading TTS model: {self.model_name} on {self.device}")
            self.pipeline = pipeline(
                "text-to-speech", model=self.model_name, device=self.device
            )
            logger.info("TTS model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load TTS model: {e}")
            raise

    def generate_speech(self, text: str, output_path: Optional[str] = None) -> str:
        """
        Generate speech from text.

        Args:
            text: Input text to convert to speech
            output_path: Optional path to save audio file

        Returns:
            Path to generated audio file
        """
        try:
            logger.info(f"Generating speech for text: {text[:50]}...")

            # Generate audio
            audio = self.pipeline(text)

            # Handle different output formats
            if isinstance(audio, dict) and "audio" in audio:
                audio_array = audio["audio"]
                sample_rate = audio.get("sampling_rate", 22050)
            else:
                audio_array = audio
                sample_rate = 22050  # Default sample rate

            # Convert to numpy array if needed
            if hasattr(audio_array, "numpy"):
                audio_array = audio_array.numpy()

            # Ensure audio is 2D for stereo
            if len(audio_array.shape) == 1:
                audio_array = audio_array.reshape(-1, 1)

            # Save audio file
            if output_path is None:
                output_path = tempfile.mktemp(suffix=".wav")

            sf.write(output_path, audio_array, sample_rate)
            logger.info(f"Audio saved to: {output_path}")

            return output_path

        except Exception as e:
            logger.error(f"Failed to generate speech: {e}")
            raise


class SimpleTTS:
    """Simple TTS wrapper with fallback options."""

    def __init__(self):
        """Initialize with the best available TTS model."""
        self.model = None
        self._initialize_model()

    def _initialize_model(self):
        """Initialize the best available TTS model."""
        # Try different models in order of preference
        models_to_try = [
            "microsoft/speecht5_tts",
            "facebook/fastspeech2-en-ljspeech",
        ]

        for model_name in models_to_try:
            try:
                self.model = TTSModel(model_name)
                logger.info(f"Successfully loaded TTS model: {model_name}")
                break
            except Exception as e:
                logger.warning(f"Failed to load {model_name}: {e}")
                continue

        # Fallback to simple TTS if complex models fail
        if self.model is None:
            try:
                from simple_tts import SimpleTTSFallback

                self.model = SimpleTTSFallback()
                logger.info("Using simple TTS fallback")
            except Exception as e:
                logger.error(f"Failed to load simple TTS fallback: {e}")
                raise RuntimeError("No TTS model could be loaded")

    def read_text(self, text: str, output_path: Optional[str] = None) -> str:
        """
        Read text aloud and return path to audio file.

        Args:
            text: Text to read
            output_path: Optional output path for audio file

        Returns:
            Path to generated audio file
        """
        try:
            return self.model.generate_speech(text, output_path)
        except Exception as e:
            logger.warning(f"Primary TTS failed: {e}")
            logger.info("Falling back to simple TTS...")

            # Fallback to simple TTS
            try:
                from simple_tts import SimpleTTSFallback

                fallback_tts = SimpleTTSFallback()
                return fallback_tts.generate_speech(text, output_path)
            except Exception as fallback_error:
                logger.error(f"Fallback TTS also failed: {fallback_error}")
                raise


# Test function
def test_tts():
    """Test the TTS functionality."""
    try:
        tts = SimpleTTS()
        test_text = "Hello! This is a test of the text-to-speech system."
        audio_path = tts.read_text(test_text)
        print(f"Test successful! Audio saved to: {audio_path}")
        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_tts()
