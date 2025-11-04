"""
Example usage of TikTok Subtitle Scraper
"""

import os
from pathlib import Path
from tiktok_scraper import TikTokSubtitleScraper


def example_basic_usage():
    """Basic usage example with single audio/image pair."""

    # Initialize the scraper
    scraper = TikTokSubtitleScraper(
        username="your_tiktok_username",  # Or set TIKTOK_USERNAME env var
        password="your_tiktok_password",  # Or set TIKTOK_PASSWORD env var
        headless=False,  # Set to True to hide browser
        wait_time=60,  # Wait 60 seconds for subtitle generation
        delete_after=True  # Delete video after extracting subtitles
    )

    # Process audio and image to get Arabic subtitles
    subtitle = scraper.process(
        audio_path="path/to/your/audio.mp3",
        image_path="path/to/your/image.jpg",
        caption="Testing Arabic subtitles",
        language="ar"  # Arabic
    )

    if subtitle:
        print("Extracted Subtitle:")
        print(subtitle)

        # Save to file
        with open("subtitle.txt", "w", encoding="utf-8") as f:
            f.write(subtitle)
    else:
        print("Failed to extract subtitle")


def example_with_env_vars():
    """Example using environment variables for credentials."""

    # Make sure .env file exists with:
    # TIKTOK_USERNAME=your_username
    # TIKTOK_PASSWORD=your_password

    scraper = TikTokSubtitleScraper()

    subtitle = scraper.process(
        audio_path="audio.mp3",
        image_path="image.jpg",
        language="ar"
    )

    return subtitle


def example_batch_processing():
    """Example of processing multiple files."""

    scraper = TikTokSubtitleScraper()

    # List of (audio, image) pairs
    files = [
        ("audio1.mp3", "image1.jpg"),
        ("audio2.mp3", "image2.jpg"),
        ("audio3.mp3", "image3.jpg"),
    ]

    # Process all files
    results = scraper.process_batch(
        files=files,
        caption="Batch processing test",
        language="ar"
    )

    # Print results
    for (audio, image), subtitle in results.items():
        print(f"\nFile: {audio} + {image}")
        print(f"Subtitle: {subtitle}")


def example_without_deletion():
    """Example that keeps videos on TikTok."""

    scraper = TikTokSubtitleScraper(
        delete_after=False  # Keep video on TikTok
    )

    subtitle = scraper.process(
        audio_path="audio.mp3",
        image_path="image.jpg",
        language="ar"
    )

    return subtitle


def example_custom_resolution():
    """Example with custom video resolution."""

    scraper = TikTokSubtitleScraper()

    subtitle = scraper.process(
        audio_path="audio.mp3",
        image_path="image.jpg",
        language="ar",
        resolution=(720, 1280)  # Custom resolution (width, height)
    )

    return subtitle


if __name__ == "__main__":
    # Run basic example
    print("Running basic usage example...")

    # Uncomment to run:
    # example_basic_usage()
    # example_with_env_vars()
    # example_batch_processing()

    print("\nNote: Update the file paths and credentials before running!")
