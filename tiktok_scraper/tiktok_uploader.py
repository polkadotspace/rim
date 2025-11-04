"""
TikTok Uploader Module

Handles uploading videos to TikTok using browser automation.
"""

import time
import logging
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright, Page, Browser

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TikTokUploader:
    """Uploads videos to TikTok using browser automation."""

    def __init__(self, username: str, password: str, headless: bool = True):
        """
        Initialize TikTok Uploader.

        Args:
            username: TikTok username or email
            password: TikTok password
            headless: Run browser in headless mode
        """
        self.username = username
        self.password = password
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.page = None

    def __enter__(self):
        """Context manager entry."""
        self.start_browser()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close_browser()

    def start_browser(self):
        """Start the Playwright browser."""
        logger.info("Starting browser...")
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.page = self.browser.new_page()
        logger.info("Browser started successfully")

    def close_browser(self):
        """Close the browser and cleanup."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("Browser closed")

    def login(self) -> bool:
        """
        Log into TikTok.

        Returns:
            True if login successful, False otherwise
        """
        try:
            logger.info("Logging into TikTok...")
            self.page.goto("https://www.tiktok.com/login/phone-or-email/email")

            # Wait for login form
            self.page.wait_for_selector('input[name="username"]', timeout=10000)

            # Fill in credentials
            self.page.fill('input[name="username"]', self.username)
            time.sleep(1)
            self.page.fill('input[type="password"]', self.password)
            time.sleep(1)

            # Click login button
            self.page.click('button[type="submit"]')

            # Wait for successful login (check for user profile or upload button)
            self.page.wait_for_timeout(5000)

            # Check if we're logged in by looking for upload button
            if self.page.query_selector('[href="/upload"]') or self.page.query_selector('a[href*="upload"]'):
                logger.info("Login successful!")
                return True
            else:
                logger.warning("Login may have failed or requires additional verification")
                return False

        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            return False

    def upload_video(
        self,
        video_path: str,
        caption: str = "",
        enable_captions: bool = True,
        language: str = "ar"
    ) -> Optional[str]:
        """
        Upload a video to TikTok.

        Args:
            video_path: Path to the video file
            caption: Video caption/description
            enable_captions: Enable auto-generated captions
            language: Caption language code (default: 'ar' for Arabic)

        Returns:
            Video URL if successful, None otherwise
        """
        try:
            if not Path(video_path).exists():
                raise FileNotFoundError(f"Video file not found: {video_path}")

            logger.info(f"Uploading video: {video_path}")

            # Navigate to upload page
            self.page.goto("https://www.tiktok.com/upload")
            self.page.wait_for_timeout(3000)

            # Upload file
            logger.info("Selecting video file...")
            file_input = self.page.wait_for_selector('input[type="file"]', timeout=10000)
            file_input.set_input_files(video_path)

            # Wait for upload to process
            logger.info("Waiting for video to process...")
            self.page.wait_for_timeout(10000)

            # Add caption
            if caption:
                logger.info("Adding caption...")
                caption_area = self.page.wait_for_selector('[contenteditable="true"]', timeout=5000)
                caption_area.fill(caption)
                time.sleep(1)

            # Enable auto captions if available
            if enable_captions:
                try:
                    logger.info("Enabling auto-generated captions...")
                    # Look for caption/subtitle toggle
                    caption_toggle = self.page.query_selector('text=Auto captions')
                    if caption_toggle:
                        caption_toggle.click()
                        time.sleep(1)

                        # Try to select Arabic language if language selector appears
                        language_selector = self.page.query_selector('select[name="language"]')
                        if language_selector:
                            language_selector.select_option(language)
                            logger.info(f"Set caption language to: {language}")
                except Exception as e:
                    logger.warning(f"Could not enable captions: {str(e)}")

            # Post the video
            logger.info("Posting video...")
            post_button = self.page.wait_for_selector('button:has-text("Post")', timeout=5000)
            post_button.click()

            # Wait for upload to complete and get video URL
            logger.info("Waiting for upload to complete...")
            self.page.wait_for_timeout(10000)

            # Try to extract video URL from the success page
            try:
                # Wait for redirect to video page or profile
                self.page.wait_for_load_state('networkidle', timeout=30000)
                current_url = self.page.url

                # If we're on the video page, return the URL
                if '/video/' in current_url:
                    logger.info(f"Video uploaded successfully: {current_url}")
                    return current_url
                else:
                    # Try to find the video URL in the page
                    video_links = self.page.query_selector_all('a[href*="/video/"]')
                    if video_links:
                        video_url = video_links[0].get_attribute('href')
                        if not video_url.startswith('http'):
                            video_url = f"https://www.tiktok.com{video_url}"
                        logger.info(f"Video uploaded successfully: {video_url}")
                        return video_url

                logger.warning("Could not extract video URL, but upload may have succeeded")
                return None

            except Exception as e:
                logger.warning(f"Could not get video URL: {str(e)}")
                return None

        except Exception as e:
            logger.error(f"Upload failed: {str(e)}")
            return None

    def delete_video(self, video_url: str) -> bool:
        """
        Delete a video from TikTok.

        Args:
            video_url: URL of the video to delete

        Returns:
            True if deletion successful, False otherwise
        """
        try:
            logger.info(f"Deleting video: {video_url}")

            # Navigate to video
            self.page.goto(video_url)
            self.page.wait_for_timeout(3000)

            # Click on three-dot menu
            menu_button = self.page.wait_for_selector('[data-e2e="video-more-btn"]', timeout=5000)
            menu_button.click()
            time.sleep(1)

            # Click delete option
            delete_button = self.page.wait_for_selector('text=Delete', timeout=5000)
            delete_button.click()
            time.sleep(1)

            # Confirm deletion
            confirm_button = self.page.wait_for_selector('button:has-text("Delete")', timeout=5000)
            confirm_button.click()

            logger.info("Video deleted successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to delete video: {str(e)}")
            return False
