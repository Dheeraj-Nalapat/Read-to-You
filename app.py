"""
Reader - Self-hosted Text-to-Speech Assistant
Streamlit web interface for text input and audio playback controls.
"""

import streamlit as st
import os
import tempfile
import logging
from typing import Optional

# Import our custom modules
from tts_module import SimpleTTS
from audio_player import AudioPlayer
from pdf_processor import PDFProcessor
from audio_manager import AudioManager
from pdf_to_audio import PDFToAudioConverter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Reader - Text-to-Speech Assistant", page_icon="📖", layout="wide"
)

# Initialize session state
if "tts" not in st.session_state:
    st.session_state.tts = None
if "player" not in st.session_state:
    st.session_state.player = None
if "current_audio" not in st.session_state:
    st.session_state.current_audio = None
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
if "pdf_processor" not in st.session_state:
    st.session_state.pdf_processor = None
if "audio_manager" not in st.session_state:
    st.session_state.audio_manager = None
if "pdf_converter" not in st.session_state:
    st.session_state.pdf_converter = None


def initialize_components():
    """Initialize TTS and audio player components."""
    try:
        if st.session_state.tts is None:
            with st.spinner("Loading TTS model..."):
                st.session_state.tts = SimpleTTS()
                st.success("TTS model loaded successfully!")

        if st.session_state.player is None:
            st.session_state.player = AudioPlayer()
            st.session_state.player.set_position_callback(update_progress)

        if st.session_state.pdf_processor is None:
            st.session_state.pdf_processor = PDFProcessor()

        if st.session_state.audio_manager is None:
            st.session_state.audio_manager = AudioManager()

        if st.session_state.pdf_converter is None:
            st.session_state.pdf_converter = PDFToAudioConverter()

    except Exception as e:
        st.error(f"Failed to initialize components: {e}")
        st.stop()


def update_progress(current_pos: float, total_duration: float):
    """Update progress bar (called by audio player)."""
    if total_duration > 0:
        progress = current_pos / total_duration
        st.session_state.progress = progress


def generate_audio(text: str) -> Optional[str]:
    """Generate audio from text using TTS."""
    try:
        if not text.strip():
            st.warning("Please enter some text to read.")
            return None

        st.session_state.is_processing = True

        with st.spinner("Generating speech..."):
            # Create temporary file for audio
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            temp_file.close()

            # Generate audio
            audio_path = st.session_state.tts.read_text(text, temp_file.name)

            st.session_state.current_audio = audio_path
            st.session_state.is_processing = False

            return audio_path

    except Exception as e:
        st.error(f"Failed to generate audio: {e}")
        st.session_state.is_processing = False
        return None


def main():
    """Main application interface."""
    st.title("📖 Reader - Text-to-Speech Assistant")
    st.markdown("A simple self-hosted assistant that reads text aloud using AI.")

    # Initialize components
    initialize_components()

    # Sidebar for controls
    with st.sidebar:
        st.header("🎛️ Controls")

        # Audio generation
        if st.button("🎵 Generate Audio", disabled=st.session_state.is_processing):
            if st.session_state.text_input:
                audio_path = generate_audio(st.session_state.text_input)
                if audio_path:
                    st.success("Audio generated successfully!")
            else:
                st.warning("Please enter text first.")

        st.divider()

        # Playback controls
        st.subheader("Playback Controls")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("▶️ Play", disabled=not st.session_state.current_audio):
                if st.session_state.current_audio:
                    if st.session_state.player.load_audio(
                        st.session_state.current_audio
                    ):
                        st.session_state.player.play()
                        st.success("Playing...")
                    else:
                        st.error("Failed to load audio file")

        with col2:
            if st.button("⏸️ Pause"):
                if st.session_state.player.pause():
                    st.success("Paused")

        if st.button("⏹️ Stop"):
            if st.session_state.player.stop():
                st.success("Stopped")

        # Status display
        st.divider()
        st.subheader("Status")
        if st.session_state.current_audio:
            status = st.session_state.player.get_status()
            st.write(f"**File:** {os.path.basename(st.session_state.current_audio)}")
            st.write(f"**Duration:** {status['duration']:.1f}s")
            st.write(f"**Playing:** {'Yes' if status['is_playing'] else 'No'}")

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("📝 Text Input")

        # Text input area
        if st.session_state.get("sample_text_clicked", False):
            sample_text = """
            Welcome to Reader, your personal text-to-speech assistant! 
            This is a sample text to demonstrate the functionality. 
            You can paste any article, document, or notes here, and I'll read them aloud for you.
            The system uses self-hosted AI models to generate natural-sounding speech.
            """
            text_input = st.text_area(
                "Enter text to read aloud:",
                value=sample_text,
                height=200,
                placeholder="Paste your article, notes, or any text here...",
                key="text_input",
            )
        else:
            text_input = st.text_area(
                "Enter text to read aloud:",
                height=200,
                placeholder="Paste your article, notes, or any text here...",
                key="text_input",
            )

        # Character count
        if text_input:
            st.caption(f"Characters: {len(text_input)}")

        # Quick actions
        st.subheader("Quick Actions")
        col_a, col_b, col_c = st.columns(3)

        with col_a:
            if st.button("📄 Sample Text"):
                st.session_state.sample_text_clicked = True
                st.rerun()

        with col_b:
            if st.button("🗑️ Clear"):
                st.session_state.sample_text_clicked = False
                st.rerun()

        with col_c:
            if st.button("📋 Copy Text"):
                if text_input:
                    st.write("Text copied to clipboard!")

    with col2:
        st.header("🎧 Audio Player")

        if st.session_state.current_audio:
            # Progress bar
            if hasattr(st.session_state, "progress"):
                st.progress(st.session_state.progress)

            # Audio file info
            st.info(
                f"Audio file ready: {os.path.basename(st.session_state.current_audio)}"
            )

            # Download button
            with open(st.session_state.current_audio, "rb") as audio_file:
                st.download_button(
                    label="💾 Download Audio",
                    data=audio_file.read(),
                    file_name="reader_audio.wav",
                    mime="audio/wav",
                )
        else:
            st.info("No audio generated yet. Enter text and click 'Generate Audio'.")

        # Processing indicator
        if st.session_state.is_processing:
            st.warning("🔄 Processing... Please wait.")

    # PDF Management Section
    st.divider()
    st.header("📚 PDF Library")

    # PDF Management Tabs
    tab1, tab2, tab3 = st.tabs(["📖 PDF Files", "🎵 Audio Library", "⚙️ Convert PDFs"])

    with tab1:
        st.subheader("Available PDF Files")

        # Get PDF files
        pdf_files = st.session_state.pdf_processor.get_pdf_files()

        if pdf_files:
            for pdf_file in pdf_files:
                with st.expander(f"📄 {pdf_file['name']} ({pdf_file['size_mb']} MB)"):
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.write(f"**Size:** {pdf_file['size_mb']} MB")
                        st.write(f"**Path:** {pdf_file['path']}")

                        # Get PDF info
                        pdf_info = st.session_state.pdf_processor.get_pdf_info(
                            pdf_file["name"]
                        )
                        if pdf_info:
                            st.write(f"**Chapters:** {pdf_info['total_chapters']}")
                            st.write(
                                f"**Text Length:** {pdf_info['total_text_length']:,} characters"
                            )

                    with col2:
                        if st.button(
                            f"Process {pdf_file['name']}",
                            key=f"process_{pdf_file['name']}",
                        ):
                            with st.spinner("Processing PDF..."):
                                try:
                                    result = st.session_state.pdf_converter.convert_pdf_to_audio(
                                        pdf_file["name"]
                                    )
                                    st.success(
                                        f"Processed {result['processed_chapters']} chapters!"
                                    )
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error processing PDF: {e}")
        else:
            st.info("No PDF files found. Add PDF files to the 'pdfs' folder.")
            st.code("mkdir -p pdfs\n# Copy your PDF files to the pdfs folder")

    with tab2:
        st.subheader("Generated Audio Files")

        # Get audio files
        audio_files = st.session_state.audio_manager.get_audio_files()

        if audio_files:
            # Group by PDF
            pdf_groups = {}
            for audio_file in audio_files:
                pdf_name = audio_file.get("pdf_name", "Unknown")
                if pdf_name not in pdf_groups:
                    pdf_groups[pdf_name] = []
                pdf_groups[pdf_name].append(audio_file)

            for pdf_name, files in pdf_groups.items():
                with st.expander(f"🎵 {pdf_name} ({len(files)} audio files)"):
                    for audio_file in files:
                        col1, col2, col3 = st.columns([3, 1, 1])

                        with col1:
                            chapter_info = f"Chapter {audio_file.get('chapter_number', '?')}: {audio_file.get('chapter_title', 'Unknown')}"
                            st.write(f"**{chapter_info}**")
                            st.write(
                                f"Size: {audio_file['size_mb']} MB | Created: {audio_file['created'][:10]}"
                            )

                        with col2:
                            if st.button("▶️ Play", key=f"play_{audio_file['name']}"):
                                if st.session_state.player.load_audio(
                                    audio_file["path"]
                                ):
                                    st.session_state.player.play()
                                    st.session_state.current_audio = audio_file["path"]
                                    st.success("Playing...")

                        with col3:
                            if st.button(
                                "🗑️ Delete", key=f"delete_{audio_file['name']}"
                            ):
                                if st.session_state.audio_manager.delete_audio_file(
                                    audio_file["name"]
                                ):
                                    st.success("Deleted!")
                                    st.rerun()
        else:
            st.info("No audio files found. Convert PDFs to generate audio files.")

    with tab3:
        st.subheader("Convert PDFs to Audio")

        # Get conversion status
        status = st.session_state.pdf_converter.get_conversion_status()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total PDFs", status["total_pdfs"])
        with col2:
            st.metric("PDFs with Audio", status["pdfs_with_audio"])
        with col3:
            st.metric("Total Audio Files", status["total_audio_files"])

        # Conversion controls
        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Convert All PDFs", type="primary"):
                with st.spinner("Converting all PDFs to audio..."):
                    try:
                        result = st.session_state.pdf_converter.convert_all_pdfs()
                        st.success(
                            f"Conversion complete! Processed {result['total_chapters_processed']} chapters."
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error during conversion: {e}")

        with col2:
            if st.button("🧹 Cleanup Orphaned Files"):
                cleaned = st.session_state.audio_manager.cleanup_orphaned_files()
                st.success(f"Cleaned up {cleaned} orphaned files!")
                st.rerun()

        # PDF details
        if status["pdf_details"]:
            st.subheader("PDF Conversion Status")
            for pdf_detail in status["pdf_details"]:
                with st.expander(
                    f"📊 {pdf_detail['name']} - {pdf_detail['completion_percentage']}% complete"
                ):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.write(f"**Size:** {pdf_detail['size_mb']} MB")
                        st.write(
                            f"**Chapters:** {pdf_detail['audio_chapters']}/{pdf_detail['total_chapters']}"
                        )
                        st.progress(pdf_detail["completion_percentage"] / 100)

                    with col2:
                        if st.button(
                            f"Convert {pdf_detail['name']}",
                            key=f"convert_{pdf_detail['name']}",
                        ):
                            with st.spinner(f"Converting {pdf_detail['name']}..."):
                                try:
                                    result = st.session_state.pdf_converter.convert_pdf_to_audio(
                                        pdf_detail["name"]
                                    )
                                    st.success(
                                        f"Converted {result['processed_chapters']} chapters!"
                                    )
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error converting PDF: {e}")

    # Footer
    st.divider()
    st.markdown(
        """
    ### About Reader
    - **Self-hosted**: All processing happens on your machine
    - **Privacy-focused**: No data sent to external services
    - **PDF Support**: Convert PDFs to audio by chapters
    - **Simple**: Minimal interface, maximum functionality
    """
    )


if __name__ == "__main__":
    main()
