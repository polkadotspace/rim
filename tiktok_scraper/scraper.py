"""
Main Scraper Orchestrator

Coordinates the entire workflow: video creation, upload, subtitle extraction, and cleanup.
"""

import os
import time
import logging
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

from .video_creator import VideoCreator
from .tiktok_uploader import TikTokUploader
from .subtitle_extractor import SubtitleExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class TikTokSubtitleScraper:
    """
    Main class that orchestrates the entire TikTok subtitle scraping workflow.
    """

    def __init__(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None,
        headless: bool = True,
        temp_dir: str = "temp",
        wait_time: int = 60,
        delete_after: bool = True
    ):
        """
        Initialize TikTok Subtitle Scraper.

        Args:
            username: TikTok username (or from TIKTOK_USERNAME env var)
            password: TikTok password (or from TIKTOK_PASSWORD env var)
            headless: Run browser in headless mode
            temp_dir: Directory for temporary files
            wait_time: Time to wait for subtitle generation (seconds)
            delete_after: Whether to delete video after extracting subtitles
        """
        self.username = username or os.getenv("TIKTOK_USERNAME")
        self.password = password or os.getenv("TIKTOK_PASSWORD")

        if not self.username or not self.password:
            raise ValueError(
                "TikTok credentials required. Provide username/password or set "
                "TIKTOK_USERNAME and TIKTOK_PASSWORD environment variables."
            )

        self.headless = headless
        self.temp_dir = temp_dir
        self.wait_time = int(os.getenv("TIKTOK_WAIT_TIME", wait_time))
        self.delete_after = os.getenv("DELETE_AFTER_SCRAPE", str(delete_after)).lower() == "true"

        self.video_creator = VideoCreator(output_dir=temp_dir)
        self.uploader = None
        self.subtitle_extractor = None

    def process(
        self,
        audio_path: str,
        image_path: str,
        caption: str = "",
        language: str = "ar",
        resolution: tuple = (1080, 1920)
    ) -> Optional[str]:
        """
        Complete workflow: create video, upload, extract subtitles, and cleanup.

        Args:
            audio_path: Path to audio file
            image_path: Path to image file
            caption: Video caption
            language: Caption language (default: 'ar' for Arabic)
            resolution: Video resolution (width, height)

        Returns:
            Extracted subtitle text, or None if failed
        """
        video_path = None
        video_url = None

        try:
            # Step 1: Create video
            logger.info("=" * 60)
            logger.info("STEP 1: Creating video from audio and image")
            logger.info("=" * 60)
            video_path = self.video_creator.create_video(
                audio_path=audio_path,
                image_path=image_path,
                resolution=resolution
            )
            logger.info(f"Video created: {video_path}")

            # Step 2: Upload to TikTok
            logger.info("=" * 60)
            logger.info("STEP 2: Uploading video to TikTok")
            logger.info("=" * 60)

            with TikTokUploader(self.username, self.password, self.headless) as uploader:
                # Login
                if not uploader.login():
                    logger.error("Failed to log into TikTok")
                    return None

                # Upload video
                video_url = uploader.upload_video(
                    video_path=video_path,
                    caption=caption,
                    enable_captions=True,
                    language=language
                )

                if not video_url:
                    logger.error("Failed to upload video or get video URL")
                    # Try to get the latest video from profile
                    video_url = self._get_latest_video_url(uploader.page)

                if not video_url:
                    logger.error("Could not determine video URL")
                    return None

                logger.info(f"Video uploaded: {video_url}")

                # Step 3: Wait and extract subtitles
                logger.info("=" * 60)
                logger.info(f"STEP 3: Waiting {self.wait_time}s for subtitle generation")
                logger.info("=" * 60)
                time.sleep(self.wait_time)

                # Extract subtitles
                logger.info("Extracting subtitles...")
                self.subtitle_extractor = SubtitleExtractor(page=uploader.page)
                subtitle_text = self.subtitle_extractor.extract_from_page(
                    video_url=video_url,
                    wait_time=10,  # Additional wait after navigation
                    language=language
                )

                if subtitle_text:
                    subtitle_text = SubtitleExtractor.format_subtitle(subtitle_text)
                    logger.info("=" * 60)
                    logger.info("SUBTITLES EXTRACTED SUCCESSFULLY:")
                    logger.info("=" * 60)
                    logger.info(subtitle_text)
                    logger.info("=" * 60)
                else:
                    logger.warning("No subtitles found")

                # Step 4: Delete video if requested
                if self.delete_after and video_url:
                    logger.info("=" * 60)
                    logger.info("STEP 4: Deleting video from TikTok")
                    logger.info("=" * 60)
                    if uploader.delete_video(video_url):
                        logger.info("Video deleted successfully")
                    else:
                        logger.warning("Failed to delete video")

                return subtitle_text

        except Exception as e:
            logger.error(f"Process failed: {str(e)}")
            return None

        finally:
            # Cleanup local video file
            if video_path and os.path.exists(video_path):
                try:
                    self.video_creator.cleanup(video_path)
                    logger.info(f"Cleaned up local video file: {video_path}")
                except Exception as e:
                    logger.error(f"Failed to cleanup local video: {str(e)}")

    def _get_latest_video_url(self, page) -> Optional[str]:
        """
        Try to get the latest video URL from the user's profile.

        Args:
            page: Playwright page object

        Returns:
            Video URL if found
        """
        try:
            # Navigate to profile
            page.goto("https://www.tiktok.com/foryou")
            time.sleep(3)

            # Click on profile
            profile_link = page.query_selector('[data-e2e="nav-profile"]')
            if profile_link:
                profile_link.click()
                time.sleep(3)

                # Get the first video
                video_links = page.query_selector_all('a[href*="/video/"]')
                if video_links:
                    video_url = video_links[0].get_attribute('href')
                    if not video_url.startswith('http'):
                        video_url = f"https://www.tiktok.com{video_url}"
                    return video_url

        except Exception as e:
            logger.debug(f"Could not get latest video URL: {str(e)}")

        return None

    def process_batch(
        self,
        files: list,
        caption: str = "",
        language: str = "ar"
    ) -> dict:
        """
        Process multiple audio/image pairs.

        Args:
            files: List of tuples [(audio_path, image_path), ...]
            caption: Caption for all videos
            language: Caption language

        Returns:
            Dictionary mapping file pairs to extracted subtitles
        """
        results = {}

        for i, (audio_path, image_path) in enumerate(files, 1):
            logger.info(f"Processing file {i}/{len(files)}")

            subtitle = self.process(
                audio_path=audio_path,
                image_path=image_path,
                caption=f"{caption} {i}" if caption else f"Video {i}",
                language=language
            )

            results[(audio_path, image_path)] = subtitle

            # Wait between uploads to avoid rate limiting
            if i < len(files):
                wait_time = 30
                logger.info(f"Waiting {wait_time}s before next upload...")
                time.sleep(wait_time)

        return results
