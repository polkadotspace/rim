"""
Unit tests for TikTok Subtitle Scraper
"""

import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from tiktok_scraper.video_creator import VideoCreator
from tiktok_scraper.subtitle_extractor import SubtitleExtractor


class TestVideoCreator(unittest.TestCase):
    """Test VideoCreator class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.creator = VideoCreator(output_dir=self.temp_dir)

    def test_initialization(self):
        """Test VideoCreator initialization."""
        self.assertTrue(Path(self.temp_dir).exists())
        self.assertEqual(str(self.creator.output_dir), self.temp_dir)

    def test_file_not_found(self):
        """Test error handling for missing files."""
        with self.assertRaises(FileNotFoundError):
            self.creator.create_video(
                audio_path="nonexistent.mp3",
                image_path="nonexistent.jpg"
            )


class TestSubtitleExtractor(unittest.TestCase):
    """Test SubtitleExtractor class."""

    def test_format_subtitle(self):
        """Test subtitle formatting."""
        raw_text = "  Hello   world  #hashtag @mention  "
        formatted = SubtitleExtractor.format_subtitle(raw_text)

        self.assertNotIn("#hashtag", formatted)
        self.assertNotIn("@mention", formatted)
        self.assertEqual(formatted, "Hello world")

    def test_format_subtitle_arabic(self):
        """Test subtitle formatting with Arabic text."""
        raw_text = "  مرحبا   بالعالم  #هاشتاق  "
        formatted = SubtitleExtractor.format_subtitle(raw_text)

        self.assertNotIn("#هاشتاق", formatted)
        self.assertEqual(formatted.strip(), "مرحبا بالعالم")

    def test_find_subtitle_in_object(self):
        """Test recursive subtitle extraction from nested objects."""
        extractor = SubtitleExtractor()

        # Test with nested dict
        data = {
            "video": {
                "metadata": {
                    "subtitle": "Test subtitle text"
                }
            }
        }

        result = extractor._find_subtitle_in_object(data)
        self.assertEqual(result, "Test subtitle text")

        # Test with list
        data = {
            "items": [
                {"text": "Short"},
                {"caption": "This is a longer caption text"}
            ]
        }

        result = extractor._find_subtitle_in_object(data)
        self.assertIsNotNone(result)


class TestIntegration(unittest.TestCase):
    """Integration tests."""

    @patch.dict(os.environ, {
        "TIKTOK_USERNAME": "test_user",
        "TIKTOK_PASSWORD": "test_pass"
    })
    def test_scraper_initialization(self):
        """Test scraper initialization with env vars."""
        from tiktok_scraper import TikTokSubtitleScraper

        scraper = TikTokSubtitleScraper()
        self.assertEqual(scraper.username, "test_user")
        self.assertEqual(scraper.password, "test_pass")

    def test_scraper_no_credentials(self):
        """Test scraper fails without credentials."""
        from tiktok_scraper import TikTokSubtitleScraper

        with self.assertRaises(ValueError):
            TikTokSubtitleScraper()


if __name__ == "__main__":
    unittest.main()
