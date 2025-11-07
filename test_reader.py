#!/usr/bin/env python3
"""
Test script for Reader - Text-to-Speech Assistant
Verifies TTS functionality and audio player components.
"""

import os
import sys
import time
import logging
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from tts_module import SimpleTTS
from audio_player import AudioPlayer, test_audio_player

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def test_tts_basic():
    """Test basic TTS functionality."""
    print("=" * 50)
    print("Testing TTS Module")
    print("=" * 50)

    try:
        # Test TTS initialization
        print("1. Initializing TTS model...")
        tts = SimpleTTS()
        print("✅ TTS model initialized successfully")

        # Test text generation
        print("\n2. Testing text-to-speech generation...")
        test_text = "Hello! This is a test of the Reader text-to-speech system."
        audio_path = tts.read_text(test_text)

        if os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            print(f"✅ Audio generated successfully: {audio_path}")
            print(f"   File size: {file_size} bytes")
        else:
            print("❌ Audio file not found")
            return False

        return True

    except Exception as e:
        print(f"❌ TTS test failed: {e}")
        return False


def test_audio_player():
    """Test audio player functionality."""
    print("\n" + "=" * 50)
    print("Testing Audio Player")
    print("=" * 50)

    try:
        # Test player initialization
        print("1. Initializing audio player...")
        player = AudioPlayer()
        print("✅ Audio player initialized successfully")

        # Test status
        status = player.get_status()
        print(f"   Initial status: {status}")

        # Cleanup
        player.cleanup()
        print("✅ Audio player cleaned up successfully")

        return True

    except Exception as e:
        print(f"❌ Audio player test failed: {e}")
        return False


def test_integration():
    """Test integration between TTS and audio player."""
    print("\n" + "=" * 50)
    print("Testing Integration")
    print("=" * 50)

    try:
        # Initialize components
        print("1. Initializing components...")
        tts = SimpleTTS()
        player = AudioPlayer()
        print("✅ Components initialized")

        # Generate audio
        print("\n2. Generating test audio...")
        test_text = "This is an integration test of the Reader system."
        audio_path = tts.read_text(test_text)
        print(f"✅ Audio generated: {audio_path}")

        # Load and play audio
        print("\n3. Testing audio playback...")
        if player.load_audio(audio_path):
            print("✅ Audio loaded successfully")

            # Test playback controls
            print("   Testing play...")
            if player.play():
                print("✅ Play started")
                time.sleep(2)  # Let it play for 2 seconds

                print("   Testing pause...")
                if player.pause():
                    print("✅ Pause successful")
                    time.sleep(1)

                    print("   Testing resume...")
                    if player.play():
                        print("✅ Resume successful")
                        time.sleep(2)

                        print("   Testing stop...")
                        if player.stop():
                            print("✅ Stop successful")
                        else:
                            print("❌ Stop failed")
                    else:
                        print("❌ Resume failed")
                else:
                    print("❌ Pause failed")
            else:
                print("❌ Play failed")
        else:
            print("❌ Failed to load audio")
            return False

        # Cleanup
        player.cleanup()
        print("\n✅ Integration test completed successfully")

        # Clean up test file
        if os.path.exists(audio_path):
            os.remove(audio_path)
            print("✅ Test file cleaned up")

        return True

    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False


def run_all_tests():
    """Run all tests and report results."""
    print("🧪 Reader - Test Suite")
    print("=" * 50)

    tests = [
        ("TTS Basic", test_tts_basic),
        ("Audio Player", test_audio_player),
        ("Integration", test_integration),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("Test Results Summary")
    print("=" * 50)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Reader is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False


def main():
    """Main test function."""
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()

        if test_name == "tts":
            test_tts_basic()
        elif test_name == "player":
            test_audio_player()
        elif test_name == "integration":
            test_integration()
        else:
            print("Usage: python test_reader.py [tts|player|integration]")
            print("Run without arguments to run all tests.")
    else:
        run_all_tests()


if __name__ == "__main__":
    main()
