#!/usr/bin/env python3
"""
Create a test PDF file for testing the PDF processing functionality.
"""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


def create_test_pdf():
    """Create a test PDF with multiple chapters."""

    # Create PDF document
    doc = SimpleDocTemplate("pdfs/test_document.pdf", pagesize=letter)
    styles = getSampleStyleSheet()

    # Define custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=16,
        spaceAfter=30,
    )

    chapter_style = ParagraphStyle(
        "ChapterTitle",
        parent=styles["Heading2"],
        fontSize=14,
        spaceAfter=20,
    )

    # Content
    story = []

    # Title
    story.append(Paragraph("The Art of Digital Reading", title_style))
    story.append(Spacer(1, 20))

    # Introduction
    story.append(Paragraph("Introduction", chapter_style))
    story.append(
        Paragraph(
            "In this digital age, the way we consume information has fundamentally changed. "
            "This document explores the evolution of reading and how technology has transformed "
            "our relationship with text and knowledge. We will examine various aspects of digital "
            "reading, from the tools we use to the cognitive processes involved in understanding "
            "and retaining information.",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 20))

    # Chapter 1
    story.append(Paragraph("Chapter 1: The History of Reading", chapter_style))
    story.append(
        Paragraph(
            "Reading has been a fundamental human activity for thousands of years. From ancient "
            "cuneiform tablets to modern e-readers, the medium may have changed, but the core "
            "purpose remains the same: to communicate ideas, preserve knowledge, and share stories. "
            "The invention of the printing press in the 15th century revolutionized access to "
            "information, making books available to the masses for the first time in history.",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 20))

    # Chapter 2
    story.append(Paragraph("Chapter 2: Digital Transformation", chapter_style))
    story.append(
        Paragraph(
            "The digital revolution has brought about unprecedented changes in how we access and "
            "consume written content. E-books, online articles, and digital libraries have made "
            "vast amounts of information available at our fingertips. However, this convenience "
            "comes with new challenges, including information overload, attention fragmentation, "
            "and the need to develop new reading strategies for the digital environment.",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 20))

    # Chapter 3
    story.append(Paragraph("Chapter 3: The Future of Reading", chapter_style))
    story.append(
        Paragraph(
            "As we look toward the future, emerging technologies like artificial intelligence, "
            "augmented reality, and voice synthesis are poised to further transform the reading "
            "experience. Text-to-speech technology, in particular, offers new possibilities for "
            "accessibility and multitasking, allowing people to consume written content while "
            "engaging in other activities. The challenge lies in maintaining the depth and "
            "reflection that traditional reading provides while embracing these new capabilities.",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 20))

    # Conclusion
    story.append(Paragraph("Conclusion", chapter_style))
    story.append(
        Paragraph(
            "The evolution of reading from physical books to digital formats represents more than "
            "just a change in medium. It reflects our society's ongoing adaptation to technological "
            "advancement and our quest for more efficient ways to process and understand information. "
            "As we continue to develop new tools and technologies, we must remember that the goal "
            "remains the same: to connect with ideas, learn from others, and expand our understanding "
            "of the world around us.",
            styles["Normal"],
        )
    )

    # Build PDF
    doc.build(story)
    print("Test PDF created: pdfs/test_document.pdf")


if __name__ == "__main__":
    create_test_pdf()
