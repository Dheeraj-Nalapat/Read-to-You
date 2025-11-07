"""
Simple Text-to-Speech module using gTTS as fallback.
This provides a reliable TTS solution when complex models fail.
"""

import logging
import tempfile
import os
from typing import Optional
import subprocess
import sys

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleTTSFallback:
    """Simple TTS using system TTS or gTTS as fallback."""

    def __init__(self):
        """Initialize the TTS system."""
        self.use_system_tts = self._check_system_tts()
        self.use_gtts = False

        if not self.use_system_tts:
            try:
                import gtts

                self.use_gtts = True
                logger.info("Using gTTS as TTS backend")
            except ImportError:
                logger.warning(
                    "No TTS backend available. Install gTTS: pip install gtts"
                )

    def _check_system_tts(self) -> bool:
        """Check if system TTS is available."""
        try:
            # Try espeak (common on Linux)
            result = subprocess.run(
                ["espeak", "--version"], capture_output=True, text=True
            )
            if result.returncode == 0:
                logger.info("Using espeak as TTS backend")
                return True
        except FileNotFoundError:
            pass

        try:
            # Try festival (common on Linux)
            result = subprocess.run(
                ["festival", "--version"], capture_output=True, text=True
            )
            if result.returncode == 0:
                logger.info("Using festival as TTS backend")
                return True
        except FileNotFoundError:
            pass

        return False

    def generate_speech(self, text: str, output_path: Optional[str] = None) -> str:
        """
        Generate speech from text.

        Args:
            text: Input text to convert to speech
            output_path: Optional path to save audio file

        Returns:
            Path to generated audio file
        """
        if output_path is None:
            output_path = tempfile.mktemp(suffix=".wav")

        try:
            if self.use_system_tts:
                return self._generate_with_system_tts(text, output_path)
            elif self.use_gtts:
                return self._generate_with_gtts(text, output_path)
            else:
                raise RuntimeError("No TTS backend available")

        except Exception as e:
            logger.error(f"Failed to generate speech: {e}")
            raise

    def _generate_with_system_tts(self, text: str, output_path: str) -> str:
        """Generate speech using system TTS."""
        try:
            # Try espeak first
            result = subprocess.run(
                ["espeak", "-s", "150", "-v", "en", text, "-w", output_path],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0 and os.path.exists(output_path):
                logger.info(f"Audio generated with espeak: {output_path}")
                return output_path
        except FileNotFoundError:
            pass

        try:
            # Try festival
            result = subprocess.run(
                ["festival", "--tts", "--pipe", f'echo "{text}"'],
                stdout=open(output_path, "w"),
                stderr=subprocess.DEVNULL,
            )

            if result.returncode == 0 and os.path.exists(output_path):
                logger.info(f"Audio generated with festival: {output_path}")
                return output_path
        except FileNotFoundError:
            pass

        raise RuntimeError("System TTS failed")

    def _generate_with_gtts(self, text: str, output_path: str) -> str:
        """Generate speech using gTTS."""
        try:
            from gtts import gTTS
            from pydub import AudioSegment

            # Generate audio with gTTS
            tts = gTTS(text=text, lang="en", slow=False)
            temp_mp3 = tempfile.mktemp(suffix=".mp3")
            tts.save(temp_mp3)

            # Convert MP3 to WAV using pydub
            audio = AudioSegment.from_mp3(temp_mp3)
            audio = audio.set_frame_rate(22050)  # Set sample rate
            audio = audio.set_channels(1)  # Mono
            audio.export(output_path, format="wav")

            # Clean up temp file
            os.remove(temp_mp3)

            logger.info(f"Audio generated with gTTS: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"gTTS generation failed: {e}")
            raise


# Test function
def test_simple_tts():
    """Test the simple TTS functionality."""
    try:
        tts = SimpleTTSFallback()
        test_text = "Hello! This is a test of the simple text-to-speech system."
        audio_path = tts.generate_speech(test_text)
        print(f"Test successful! Audio saved to: {audio_path}")
        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_simple_tts()
