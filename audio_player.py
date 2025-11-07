"""
Audio player module with basic controls.
Handles play, pause, stop, and resume functionality.
"""

import os
import logging
import threading
import time
from typing import Optional, Callable
import pygame

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioPlayer:
    """Simple audio player with basic controls."""

    def __init__(self):
        """Initialize the audio player."""
        self.current_file: Optional[str] = None
        self.is_playing = False
        self.is_paused = False
        self.position = 0.0
        self.duration = 0.0
        self._playback_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._on_position_change: Optional[Callable] = None

        # Initialize pygame mixer
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            logger.info("Audio player initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize audio player: {e}")
            raise

    def set_position_callback(self, callback: Callable[[float, float], None]):
        """
        Set callback for position updates.

        Args:
            callback: Function that receives (current_position, total_duration)
        """
        self._on_position_change = callback

    def load_audio(self, file_path: str) -> bool:
        """
        Load an audio file for playback.

        Args:
            file_path: Path to audio file

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"Audio file not found: {file_path}")
                return False

            # Stop current playback
            self.stop()

            # Load new file
            self.current_file = file_path
            pygame.mixer.music.load(file_path)

            # Get duration (simplified - in real implementation you'd use librosa)
            self.duration = self._get_audio_duration(file_path)
            self.position = 0.0

            logger.info(f"Audio loaded: {file_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            return False

    def _get_audio_duration(self, file_path: str) -> float:
        """Get audio duration in seconds."""
        try:
            import librosa

            y, sr = librosa.load(file_path, sr=None)
            return len(y) / sr
        except:
            # Fallback: estimate based on file size (very rough)
            file_size = os.path.getsize(file_path)
            return file_size / 10000  # Rough estimate

    def play(self) -> bool:
        """
        Start or resume playback.

        Returns:
            True if started successfully, False otherwise
        """
        try:
            if not self.current_file:
                logger.warning("No audio file loaded")
                return False

            if self.is_playing and not self.is_paused:
                logger.warning("Audio is already playing")
                return True

            if self.is_paused:
                # Resume from current position
                pygame.mixer.music.unpause()
                self.is_paused = False
            else:
                # Start from beginning or current position
                pygame.mixer.music.play(start=self.position)

            self.is_playing = True
            self._stop_event.clear()

            # Start position tracking thread
            if self._playback_thread is None or not self._playback_thread.is_alive():
                self._playback_thread = threading.Thread(target=self._track_position)
                self._playback_thread.daemon = True
                self._playback_thread.start()

            logger.info("Playback started")
            return True

        except Exception as e:
            logger.error(f"Failed to start playback: {e}")
            return False

    def pause(self) -> bool:
        """
        Pause playback.

        Returns:
            True if paused successfully, False otherwise
        """
        try:
            if not self.is_playing or self.is_paused:
                logger.warning("No active playback to pause")
                return False

            pygame.mixer.music.pause()
            self.is_paused = True
            logger.info("Playback paused")
            return True

        except Exception as e:
            logger.error(f"Failed to pause playback: {e}")
            return False

    def stop(self) -> bool:
        """
        Stop playback and reset position.

        Returns:
            True if stopped successfully, False otherwise
        """
        try:
            pygame.mixer.music.stop()
            self.is_playing = False
            self.is_paused = False
            self.position = 0.0
            self._stop_event.set()

            logger.info("Playback stopped")
            return True

        except Exception as e:
            logger.error(f"Failed to stop playback: {e}")
            return False

    def _track_position(self):
        """Track playback position in a separate thread."""
        while not self._stop_event.is_set() and self.is_playing:
            try:
                if pygame.mixer.music.get_busy():
                    # Update position (simplified - pygame doesn't provide exact position)
                    self.position += 0.1
                    if self._on_position_change:
                        self._on_position_change(self.position, self.duration)
                else:
                    # Playback finished
                    self.is_playing = False
                    self.position = self.duration
                    if self._on_position_change:
                        self._on_position_change(self.position, self.duration)
                    break

                time.sleep(0.1)
            except Exception as e:
                logger.error(f"Error tracking position: {e}")
                break

    def get_status(self) -> dict:
        """
        Get current player status.

        Returns:
            Dictionary with player status information
        """
        return {
            "is_playing": self.is_playing,
            "is_paused": self.is_paused,
            "position": self.position,
            "duration": self.duration,
            "current_file": self.current_file,
        }

    def cleanup(self):
        """Clean up resources."""
        self.stop()
        pygame.mixer.quit()


# Test function
def test_audio_player():
    """Test the audio player functionality."""
    try:
        player = AudioPlayer()

        # Test with a dummy file (you'd need an actual audio file for real testing)
        print("Audio player initialized successfully")
        print(f"Status: {player.get_status()}")

        player.cleanup()
        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_audio_player()
