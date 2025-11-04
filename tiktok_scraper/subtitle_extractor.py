"""
Subtitle Extractor Module

Extracts auto-generated subtitles from TikTok videos.
"""

import json
import re
import time
import logging
from typing import Optional, List, Dict
from playwright.sync_api import Page
import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SubtitleExtractor:
    """Extracts subtitles from TikTok videos."""

    def __init__(self, page: Optional[Page] = None):
        """
        Initialize Subtitle Extractor.

        Args:
            page: Optional Playwright page object. If provided, will use browser automation.
        """
        self.page = page

    def extract_from_page(
        self,
        video_url: str,
        wait_time: int = 30,
        language: str = "ar"
    ) -> Optional[str]:
        """
        Extract subtitles from a TikTok video using browser automation.

        Args:
            video_url: URL of the TikTok video
            wait_time: Time to wait for captions to be generated (seconds)
            language: Expected language code (default: 'ar' for Arabic)

        Returns:
            Extracted subtitle text, or None if not found
        """
        if not self.page:
            logger.error("No Playwright page provided for browser-based extraction")
            return None

        try:
            logger.info(f"Extracting subtitles from: {video_url}")

            # Navigate to video
            self.page.goto(video_url)
            time.sleep(3)

            # Wait for video to load
            self.page.wait_for_selector('video', timeout=10000)

            # Wait for captions to be processed
            logger.info(f"Waiting {wait_time} seconds for TikTok to generate captions...")
            time.sleep(wait_time)

            # Try multiple methods to extract subtitles

            # Method 1: Look for caption/subtitle data in page HTML
            subtitle_text = self._extract_from_html()
            if subtitle_text:
                return subtitle_text

            # Method 2: Check for caption elements in the DOM
            subtitle_text = self._extract_from_dom()
            if subtitle_text:
                return subtitle_text

            # Method 3: Extract from video metadata/API calls
            subtitle_text = self._extract_from_network()
            if subtitle_text:
                return subtitle_text

            logger.warning("Could not find subtitles using any method")
            return None

        except Exception as e:
            logger.error(f"Failed to extract subtitles: {str(e)}")
            return None

    def _extract_from_html(self) -> Optional[str]:
        """Extract subtitles from page HTML/script tags."""
        try:
            # Get page content
            content = self.page.content()

            # Look for __UNIVERSAL_DATA_FOR_REHYDRATION__ or similar script tags
            scripts = re.findall(r'<script[^>]*>([^<]+)</script>', content)

            for script in scripts:
                # Look for subtitle/caption data
                if 'subtitle' in script.lower() or 'caption' in script.lower():
                    # Try to parse as JSON
                    try:
                        # Extract JSON objects
                        json_matches = re.findall(r'\{[^\{\}]*"subtitle[s]?"[^\}]*\}', script)
                        for match in json_matches:
                            data = json.loads(match)
                            if 'subtitles' in data or 'subtitle' in data:
                                subtitle_data = data.get('subtitles') or data.get('subtitle')
                                if isinstance(subtitle_data, str):
                                    return subtitle_data
                                elif isinstance(subtitle_data, dict):
                                    # Look for text content
                                    for key in ['text', 'content', 'data', 'url']:
                                        if key in subtitle_data:
                                            return str(subtitle_data[key])
                    except json.JSONDecodeError:
                        pass

            return None

        except Exception as e:
            logger.debug(f"HTML extraction failed: {str(e)}")
            return None

    def _extract_from_dom(self) -> Optional[str]:
        """Extract subtitles from DOM elements."""
        try:
            # Look for caption container elements (common selectors)
            caption_selectors = [
                '[data-e2e="browse-video-desc"]',
                '.video-meta-caption',
                '[class*="caption"]',
                '[class*="subtitle"]',
                '.tiktok-caption',
                'span.caption'
            ]

            for selector in caption_selectors:
                elements = self.page.query_selector_all(selector)
                for element in elements:
                    text = element.inner_text().strip()
                    if text and len(text) > 10:  # Basic validation
                        logger.info(f"Found caption using selector: {selector}")
                        return text

            # Try to get caption from video metadata
            video_desc = self.page.query_selector('[data-e2e="browse-video-desc"]')
            if video_desc:
                text = video_desc.inner_text().strip()
                if text:
                    return text

            return None

        except Exception as e:
            logger.debug(f"DOM extraction failed: {str(e)}")
            return None

    def _extract_from_network(self) -> Optional[str]:
        """Extract subtitles from network requests/API responses."""
        try:
            # This would require capturing network traffic during page load
            # For now, we'll try to extract from the page's data layer

            # Execute JavaScript to get subtitle data
            subtitle_data = self.page.evaluate("""
                () => {
                    // Try to find subtitle data in window objects
                    if (window.__UNIVERSAL_DATA_FOR_REHYDRATION__) {
                        const data = window.__UNIVERSAL_DATA_FOR_REHYDRATION__;
                        const jsonData = JSON.stringify(data);
                        return jsonData;
                    }
                    return null;
                }
            """)

            if subtitle_data:
                # Parse and extract subtitle info
                data = json.loads(subtitle_data)
                # Navigate through the data structure to find subtitles
                subtitle_text = self._find_subtitle_in_object(data)
                if subtitle_text:
                    return subtitle_text

            return None

        except Exception as e:
            logger.debug(f"Network extraction failed: {str(e)}")
            return None

    def _find_subtitle_in_object(self, obj, depth=0, max_depth=10) -> Optional[str]:
        """
        Recursively search for subtitle data in nested objects.

        Args:
            obj: Object to search
            depth: Current recursion depth
            max_depth: Maximum recursion depth

        Returns:
            Subtitle text if found
        """
        if depth > max_depth:
            return None

        if isinstance(obj, dict):
            # Check for subtitle-related keys
            subtitle_keys = ['subtitle', 'subtitles', 'caption', 'captions', 'text', 'transcript']
            for key in subtitle_keys:
                if key in obj:
                    value = obj[key]
                    if isinstance(value, str) and len(value) > 10:
                        return value
                    elif isinstance(value, (dict, list)):
                        result = self._find_subtitle_in_object(value, depth + 1, max_depth)
                        if result:
                            return result

            # Recursively search all values
            for value in obj.values():
                if isinstance(value, (dict, list)):
                    result = self._find_subtitle_in_object(value, depth + 1, max_depth)
                    if result:
                        return result

        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, str) and len(item) > 10:
                    return item
                elif isinstance(item, (dict, list)):
                    result = self._find_subtitle_in_object(item, depth + 1, max_depth)
                    if result:
                        return result

        return None

    def extract_from_api(self, video_id: str, language: str = "ar") -> Optional[str]:
        """
        Extract subtitles using TikTok API (if available).

        Args:
            video_id: TikTok video ID
            language: Language code

        Returns:
            Subtitle text if found
        """
        try:
            # Note: This is a placeholder for potential API-based extraction
            # TikTok's official API may have subtitle endpoints
            logger.warning("API-based extraction not yet implemented")
            return None

        except Exception as e:
            logger.error(f"API extraction failed: {str(e)}")
            return None

    @staticmethod
    def format_subtitle(text: str) -> str:
        """
        Format and clean subtitle text.

        Args:
            text: Raw subtitle text

        Returns:
            Cleaned and formatted subtitle text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())

        # Remove common TikTok artifacts
        text = re.sub(r'#\w+', '', text)  # Remove hashtags
        text = re.sub(r'@\w+', '', text)  # Remove mentions

        # Clean up
        text = text.strip()

        return text
