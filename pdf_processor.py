"""
PDF processing module for extracting text and chapters from PDF files.
Supports multiple PDF libraries for robust text extraction.
"""

import os
import logging
import re
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import PyPDF2
import pdfplumber
import fitz  # PyMuPDF

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFProcessor:
    """PDF processor with chapter extraction capabilities."""

    def __init__(self, pdf_folder: str = "pdfs"):
        """
        Initialize PDF processor.

        Args:
            pdf_folder: Path to folder containing PDF files
        """
        self.pdf_folder = Path(pdf_folder)
        self.pdf_folder.mkdir(exist_ok=True)

    def get_pdf_files(self) -> List[Dict[str, str]]:
        """
        Get list of PDF files in the folder.

        Returns:
            List of dictionaries with PDF file information
        """
        pdf_files = []

        if not self.pdf_folder.exists():
            return pdf_files

        for pdf_file in self.pdf_folder.glob("*.pdf"):
            try:
                file_info = {
                    "name": pdf_file.name,
                    "path": str(pdf_file),
                    "size": pdf_file.stat().st_size,
                    "size_mb": round(pdf_file.stat().st_size / (1024 * 1024), 2),
                }
                pdf_files.append(file_info)
            except Exception as e:
                logger.error(f"Error processing {pdf_file}: {e}")

        return sorted(pdf_files, key=lambda x: x["name"])

    def extract_text_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2."""
        try:
            with open(pdf_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed: {e}")
            return ""

    def extract_text_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber."""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {e}")
            return ""

    def extract_text_pymupdf(self, pdf_path: str) -> str:
        """Extract text using PyMuPDF."""
        try:
            text = ""
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text() + "\n"
            doc.close()
            return text
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed: {e}")
            return ""

    def extract_text(self, pdf_path: str) -> str:
        """
        Extract text from PDF using multiple methods for robustness.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text
        """
        logger.info(f"Extracting text from: {pdf_path}")

        # Try different extraction methods
        methods = [
            ("pdfplumber", self.extract_text_pdfplumber),
            ("PyMuPDF", self.extract_text_pymupdf),
            ("PyPDF2", self.extract_text_pypdf2),
        ]

        for method_name, method_func in methods:
            try:
                text = method_func(pdf_path)
                if text and len(text.strip()) > 100:  # Ensure we got substantial text
                    logger.info(f"Successfully extracted text using {method_name}")
                    return text
            except Exception as e:
                logger.warning(f"{method_name} failed: {e}")
                continue

        logger.error("All text extraction methods failed")
        return ""

    def detect_chapters(self, text: str) -> List[Dict[str, str]]:
        """
        Detect chapters in the text using various patterns.

        Args:
            text: Extracted text from PDF

        Returns:
            List of chapter dictionaries with title and content
        """
        chapters = []

        # Common chapter patterns
        chapter_patterns = [
            r"^Chapter\s+(\d+)[:\.\s]*(.+?)(?=^Chapter|\Z)",
            r"^CHAPTER\s+(\d+)[:\.\s]*(.+?)(?=^CHAPTER|\Z)",
            r"^\d+\.\s+(.+?)(?=^\d+\.|\Z)",
            r"^Part\s+(\d+)[:\.\s]*(.+?)(?=^Part|\Z)",
            r"^PART\s+(\d+)[:\.\s]*(.+?)(?=^PART|\Z)",
            r"^Section\s+(\d+)[:\.\s]*(.+?)(?=^Section|\Z)",
            r"^SECTION\s+(\d+)[:\.\s]*(.+?)(?=^SECTION|\Z)",
        ]

        # Try each pattern
        for pattern in chapter_patterns:
            matches = re.finditer(pattern, text, re.MULTILINE | re.DOTALL)
            for match in matches:
                if len(match.groups()) >= 2:
                    chapter_num = match.group(1)
                    chapter_content = match.group(2).strip()
                else:
                    chapter_num = str(len(chapters) + 1)
                    chapter_content = match.group(1).strip()

                if len(chapter_content) > 100:  # Only include substantial chapters
                    chapters.append(
                        {
                            "number": chapter_num,
                            "title": (
                                chapter_content[:100] + "..."
                                if len(chapter_content) > 100
                                else chapter_content
                            ),
                            "content": chapter_content,
                        }
                    )

            if chapters:  # If we found chapters with this pattern, use them
                break

        # If no chapters detected, split by pages or create single chapter
        if not chapters:
            logger.info("No chapters detected, creating single chapter")
            chapters = [{"number": "1", "title": "Full Document", "content": text}]

        logger.info(f"Detected {len(chapters)} chapters")
        return chapters

    def process_pdf(self, pdf_path: str) -> Dict[str, any]:
        """
        Process a PDF file and extract chapters.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Dictionary with PDF metadata and chapters
        """
        logger.info(f"Processing PDF: {pdf_path}")

        # Extract text
        text = self.extract_text(pdf_path)
        if not text:
            raise ValueError("Failed to extract text from PDF")

        # Detect chapters
        chapters = self.detect_chapters(text)

        # Get file info
        pdf_file = Path(pdf_path)
        file_info = {
            "name": pdf_file.name,
            "path": str(pdf_file),
            "size": pdf_file.stat().st_size,
            "size_mb": round(pdf_file.stat().st_size / (1024 * 1024), 2),
            "chapters": chapters,
            "total_chapters": len(chapters),
            "total_text_length": len(text),
        }

        return file_info

    def get_pdf_info(self, pdf_name: str) -> Optional[Dict[str, any]]:
        """
        Get information about a specific PDF file.

        Args:
            pdf_name: Name of the PDF file

        Returns:
            PDF information dictionary or None if not found
        """
        pdf_path = self.pdf_folder / pdf_name
        if not pdf_path.exists():
            return None

        try:
            return self.process_pdf(str(pdf_path))
        except Exception as e:
            logger.error(f"Error processing {pdf_name}: {e}")
            return None


# Test function
def test_pdf_processor():
    """Test the PDF processor functionality."""
    try:
        processor = PDFProcessor()

        # Test getting PDF files
        pdf_files = processor.get_pdf_files()
        print(f"Found {len(pdf_files)} PDF files")

        for pdf_file in pdf_files:
            print(f"- {pdf_file['name']} ({pdf_file['size_mb']} MB)")

        return True
    except Exception as e:
        print(f"Test failed: {e}")
        return False


if __name__ == "__main__":
    test_pdf_processor()
