"""
Audio file management system for organizing and tracking generated audio files.
Handles PDF chapter audio files and provides metadata management.
"""

import os
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioManager:
    """Manages audio files and their metadata."""

    def __init__(self, audio_folder: str = "audio_files"):
        """
        Initialize audio manager.

        Args:
            audio_folder: Path to folder containing audio files
        """
        self.audio_folder = Path(audio_folder)
        self.audio_folder.mkdir(exist_ok=True)
        self.metadata_file = self.audio_folder / "audio_metadata.json"
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> Dict:
        """Load audio metadata from JSON file."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading metadata: {e}")
        return {}

    def _save_metadata(self):
        """Save audio metadata to JSON file."""
        try:
            with open(self.metadata_file, "w") as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")

    def get_audio_files(self) -> List[Dict[str, any]]:
        """
        Get list of all audio files with metadata.

        Returns:
            List of audio file dictionaries
        """
        audio_files = []

        if not self.audio_folder.exists():
            return audio_files

        # Get all audio files
        for audio_file in self.audio_folder.glob("*.wav"):
            try:
                file_info = {
                    "name": audio_file.name,
                    "path": str(audio_file),
                    "size": audio_file.stat().st_size,
                    "size_mb": round(audio_file.stat().st_size / (1024 * 1024), 2),
                    "created": datetime.fromtimestamp(
                        audio_file.stat().st_ctime
                    ).isoformat(),
                    "modified": datetime.fromtimestamp(
                        audio_file.stat().st_mtime
                    ).isoformat(),
                }

                # Add metadata if available
                if audio_file.name in self.metadata:
                    file_info.update(self.metadata[audio_file.name])

                audio_files.append(file_info)
            except Exception as e:
                logger.error(f"Error processing {audio_file}: {e}")

        return sorted(audio_files, key=lambda x: x["modified"], reverse=True)

    def get_pdf_audio_files(self, pdf_name: str) -> List[Dict[str, any]]:
        """
        Get audio files for a specific PDF.

        Args:
            pdf_name: Name of the PDF file

        Returns:
            List of audio files for the PDF
        """
        all_files = self.get_audio_files()
        pdf_files = []

        for audio_file in all_files:
            if audio_file.get("pdf_name") == pdf_name:
                pdf_files.append(audio_file)

        return sorted(pdf_files, key=lambda x: x.get("chapter_number", 0))

    def add_audio_metadata(
        self,
        audio_file: str,
        pdf_name: str,
        chapter_number: str,
        chapter_title: str,
        text_length: int = 0,
    ):
        """
        Add metadata for an audio file.

        Args:
            audio_file: Name of the audio file
            pdf_name: Name of the source PDF
            chapter_number: Chapter number
            chapter_title: Chapter title
            text_length: Length of source text
        """
        self.metadata[audio_file] = {
            "pdf_name": pdf_name,
            "chapter_number": chapter_number,
            "chapter_title": chapter_title,
            "text_length": text_length,
            "created_at": datetime.now().isoformat(),
        }
        self._save_metadata()
        logger.info(f"Added metadata for {audio_file}")

    def get_audio_file_path(self, pdf_name: str, chapter_number: str) -> str:
        """
        Get the expected path for an audio file.

        Args:
            pdf_name: Name of the PDF file
            chapter_number: Chapter number

        Returns:
            Path to the audio file
        """
        # Clean names for filename
        clean_pdf_name = pdf_name.replace(".pdf", "").replace(" ", "_")
        clean_chapter = str(chapter_number).replace(" ", "_")

        filename = f"{clean_pdf_name}_chapter_{clean_chapter}.wav"
        return str(self.audio_folder / filename)

    def audio_exists(self, pdf_name: str, chapter_number: str) -> bool:
        """
        Check if audio file exists for a PDF chapter.

        Args:
            pdf_name: Name of the PDF file
            chapter_number: Chapter number

        Returns:
            True if audio file exists
        """
        audio_path = self.get_audio_file_path(pdf_name, chapter_number)
        return Path(audio_path).exists()

    def delete_audio_file(self, audio_file: str) -> bool:
        """
        Delete an audio file and its metadata.

        Args:
            audio_file: Name of the audio file to delete

        Returns:
            True if successful
        """
        try:
            audio_path = self.audio_folder / audio_file
            if audio_path.exists():
                audio_path.unlink()
                logger.info(f"Deleted audio file: {audio_file}")

            # Remove from metadata
            if audio_file in self.metadata:
                del self.metadata[audio_file]
                self._save_metadata()
                logger.info(f"Removed metadata for: {audio_file}")

            return True
        except Exception as e:
            logger.error(f"Error deleting {audio_file}: {e}")
            return False

    def delete_pdf_audio_files(self, pdf_name: str) -> int:
        """
        Delete all audio files for a PDF.

        Args:
            pdf_name: Name of the PDF file

        Returns:
            Number of files deleted
        """
        deleted_count = 0
        pdf_audio_files = self.get_pdf_audio_files(pdf_name)

        for audio_file in pdf_audio_files:
            if self.delete_audio_file(audio_file["name"]):
                deleted_count += 1

        logger.info(f"Deleted {deleted_count} audio files for {pdf_name}")
        return deleted_count

    def get_audio_stats(self) -> Dict[str, any]:
        """
        Get statistics about audio files.

        Returns:
            Dictionary with audio statistics
        """
        audio_files = self.get_audio_files()

        stats = {
            "total_files": len(audio_files),
            "total_size_mb": sum(f["size_mb"] for f in audio_files),
            "pdfs_with_audio": len(
                set(f.get("pdf_name", "") for f in audio_files if f.get("pdf_name"))
            ),
            "recent_files": len(
                [
                    f
                    for f in audio_files
                    if datetime.fromisoformat(f["modified"])
                    > datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                ]
            ),
        }

        return stats

    def cleanup_orphaned_files(self) -> int:
        """
        Remove audio files that don't have corresponding PDFs.

        Returns:
            Number of files cleaned up
        """
        cleaned_count = 0
        audio_files = self.get_audio_files()

        for audio_file in audio_files:
            pdf_name = audio_file.get("pdf_name")
            if pdf_name:
                pdf_path = Path("pdfs") / pdf_name
                if not pdf_path.exists():
                    if self.delete_audio_file(audio_file["name"]):
                        cleaned_count += 1

        logger.info(f"Cleaned up {cleaned_count} orphaned audio files")
        return cleaned_count


# Test function
def test_audio_manager():
    """Test the audio manager functionality."""
    try:
        manager = AudioManager()

        # Test getting audio files
        audio_files = manager.get_audio_files()
        print(f"Found {len(audio_files)} audio files")

        # Test stats
        stats = manager.get_audio_stats()
        print(f"Audio stats: {stats}")

        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_audio_manager()
