"""
PDF to Audio converter that processes PDFs and generates audio files for each chapter.
Integrates with the existing TTS system and audio management.
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path

from pdf_processor import PDFProcessor
from audio_manager import AudioManager
from tts_module import SimpleTTS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFToAudioConverter:
    """Converts PDF chapters to audio files."""

    def __init__(self, pdf_folder: str = "pdfs", audio_folder: str = "audio_files"):
        """
        Initialize PDF to Audio converter.

        Args:
            pdf_folder: Path to folder containing PDF files
            audio_folder: Path to folder for audio files
        """
        self.pdf_processor = PDFProcessor(pdf_folder)
        self.audio_manager = AudioManager(audio_folder)
        self.tts = SimpleTTS()

    def convert_pdf_to_audio(
        self,
        pdf_name: str,
        chapters: Optional[List[int]] = None,
        force_regenerate: bool = False,
    ) -> Dict[str, any]:
        """
        Convert a PDF to audio files for specified chapters.

        Args:
            pdf_name: Name of the PDF file
            chapters: List of chapter numbers to convert (None for all)
            force_regenerate: Whether to regenerate existing audio files

        Returns:
            Dictionary with conversion results
        """
        logger.info(f"Converting PDF to audio: {pdf_name}")

        # Get PDF info
        pdf_info = self.pdf_processor.get_pdf_info(pdf_name)
        if not pdf_info:
            raise ValueError(f"PDF not found: {pdf_name}")

        results = {
            "pdf_name": pdf_name,
            "total_chapters": pdf_info["total_chapters"],
            "processed_chapters": 0,
            "skipped_chapters": 0,
            "failed_chapters": 0,
            "audio_files": [],
            "errors": [],
        }

        # Process chapters
        for i, chapter in enumerate(pdf_info["chapters"]):
            chapter_num = chapter["number"]
            chapter_title = chapter["title"]
            chapter_content = chapter["content"]

            # Check if we should process this chapter
            if chapters is not None and i + 1 not in chapters:
                results["skipped_chapters"] += 1
                continue

            # Check if audio already exists
            if not force_regenerate and self.audio_manager.audio_exists(
                pdf_name, chapter_num
            ):
                logger.info(
                    f"Audio already exists for {pdf_name} chapter {chapter_num}"
                )
                results["skipped_chapters"] += 1
                continue

            try:
                # Generate audio
                audio_path = self.audio_manager.get_audio_file_path(
                    pdf_name, chapter_num
                )
                logger.info(
                    f"Generating audio for chapter {chapter_num}: {chapter_title}"
                )

                # Use TTS to generate audio
                generated_path = self.tts.read_text(chapter_content, audio_path)

                # Add metadata
                self.audio_manager.add_audio_metadata(
                    audio_file=Path(audio_path).name,
                    pdf_name=pdf_name,
                    chapter_number=chapter_num,
                    chapter_title=chapter_title,
                    text_length=len(chapter_content),
                )

                results["audio_files"].append(
                    {
                        "chapter_number": chapter_num,
                        "chapter_title": chapter_title,
                        "audio_path": audio_path,
                        "text_length": len(chapter_content),
                    }
                )
                results["processed_chapters"] += 1

                logger.info(f"Successfully generated audio for chapter {chapter_num}")

            except Exception as e:
                error_msg = f"Failed to generate audio for chapter {chapter_num}: {e}"
                logger.error(error_msg)
                results["errors"].append(error_msg)
                results["failed_chapters"] += 1

        logger.info(
            f"Conversion complete: {results['processed_chapters']} processed, "
            f"{results['skipped_chapters']} skipped, {results['failed_chapters']} failed"
        )

        return results

    def convert_all_pdfs(self, force_regenerate: bool = False) -> Dict[str, any]:
        """
        Convert all PDFs in the folder to audio.

        Args:
            force_regenerate: Whether to regenerate existing audio files

        Returns:
            Dictionary with conversion results for all PDFs
        """
        logger.info("Converting all PDFs to audio")

        pdf_files = self.pdf_processor.get_pdf_files()
        all_results = {
            "total_pdfs": len(pdf_files),
            "processed_pdfs": 0,
            "failed_pdfs": 0,
            "total_chapters_processed": 0,
            "pdf_results": [],
            "errors": [],
        }

        for pdf_file in pdf_files:
            try:
                pdf_name = pdf_file["name"]
                logger.info(f"Processing PDF: {pdf_name}")

                result = self.convert_pdf_to_audio(
                    pdf_name, force_regenerate=force_regenerate
                )
                all_results["pdf_results"].append(result)
                all_results["processed_pdfs"] += 1
                all_results["total_chapters_processed"] += result["processed_chapters"]

            except Exception as e:
                error_msg = f"Failed to process PDF {pdf_file['name']}: {e}"
                logger.error(error_msg)
                all_results["errors"].append(error_msg)
                all_results["failed_pdfs"] += 1

        logger.info(
            f"All PDFs processed: {all_results['processed_pdfs']} successful, "
            f"{all_results['failed_pdfs']} failed"
        )

        return all_results

    def get_conversion_status(self) -> Dict[str, any]:
        """
        Get the current status of PDF to audio conversions.

        Returns:
            Dictionary with conversion status
        """
        pdf_files = self.pdf_processor.get_pdf_files()
        audio_stats = self.audio_manager.get_audio_stats()

        status = {
            "total_pdfs": len(pdf_files),
            "pdfs_with_audio": audio_stats["pdfs_with_audio"],
            "total_audio_files": audio_stats["total_files"],
            "total_audio_size_mb": audio_stats["total_size_mb"],
            "pdf_details": [],
        }

        for pdf_file in pdf_files:
            pdf_name = pdf_file["name"]
            pdf_info = self.pdf_processor.get_pdf_info(pdf_name)

            if pdf_info:
                audio_files = self.audio_manager.get_pdf_audio_files(pdf_name)

                pdf_detail = {
                    "name": pdf_name,
                    "size_mb": pdf_file["size_mb"],
                    "total_chapters": pdf_info["total_chapters"],
                    "audio_chapters": len(audio_files),
                    "completion_percentage": (
                        round((len(audio_files) / pdf_info["total_chapters"]) * 100, 1)
                        if pdf_info["total_chapters"] > 0
                        else 0
                    ),
                    "audio_files": audio_files,
                }
                status["pdf_details"].append(pdf_detail)

        return status


# Test function
def test_pdf_to_audio_converter():
    """Test the PDF to Audio converter functionality."""
    try:
        converter = PDFToAudioConverter()

        # Test getting conversion status
        status = converter.get_conversion_status()
        print(f"Conversion status: {status}")

        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_pdf_to_audio_converter()
