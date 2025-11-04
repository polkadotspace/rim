# TikTok Voice + Image Subtitle Scraper

A Python tool that uploads a voice recording with an image to TikTok, extracts the auto-generated Arabic subtitles, and cleans up the video.

## Features

- Combines audio files with static images to create videos
- Uploads videos to TikTok automatically
- Extracts auto-generated Arabic subtitles from TikTok videos
- Automatically deletes the video after subtitle extraction
- Handles the entire workflow end-to-end

## Installation

```bash
pip install -r requirements.txt
```

## Prerequisites

- Python 3.8+
- FFmpeg installed on your system
- TikTok account credentials
- Playwright browsers (will be installed automatically)

## Usage

```python
from tiktok_scraper import TikTokSubtitleScraper

scraper = TikTokSubtitleScraper(
    username="your_tiktok_username",
    password="your_tiktok_password"
)

# Process audio + image and get Arabic subtitles
subtitle = scraper.process(
    audio_path="path/to/audio.mp3",
    image_path="path/to/image.jpg",
    language="ar"  # Arabic
)

print(subtitle)
```

## Project Structure

```
.
├── tiktok_scraper/
│   ├── __init__.py
│   ├── video_creator.py      # Combines audio + image into video
│   ├── tiktok_uploader.py    # Handles TikTok upload
│   ├── subtitle_extractor.py # Extracts subtitles from TikTok
│   └── scraper.py            # Main orchestrator
├── examples/
│   └── example_usage.py
├── tests/
│   └── test_scraper.py
├── requirements.txt
├── .env.example
└── README.md
```

## Configuration

Create a `.env` file based on `.env.example`:

```
TIKTOK_USERNAME=your_username
TIKTOK_PASSWORD=your_password
```

## How It Works

1. **Video Creation**: Combines your audio file with a static image using FFmpeg
2. **Upload**: Logs into TikTok and uploads the video
3. **Wait for Processing**: Waits for TikTok to generate auto-captions
4. **Extract Subtitles**: Scrapes the video page to extract Arabic subtitles
5. **Cleanup**: Deletes the video from your TikTok account

## Disclaimer

This tool is for educational purposes. Use responsibly and in accordance with TikTok's Terms of Service.
