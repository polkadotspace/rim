# Examples

This directory contains example usage scripts for the TikTok Subtitle Scraper.

## Prerequisites

1. Install dependencies:
```bash
pip install -r ../requirements.txt
playwright install chromium
```

2. Set up credentials in `.env` file:
```bash
cp ../.env.example ../.env
# Edit .env and add your TikTok credentials
```

## Running Examples

### Basic Usage

```python
from tiktok_scraper import TikTokSubtitleScraper

scraper = TikTokSubtitleScraper()
subtitle = scraper.process(
    audio_path="audio.mp3",
    image_path="image.jpg",
    language="ar"
)
print(subtitle)
```

### With Credentials

```python
scraper = TikTokSubtitleScraper(
    username="your_username",
    password="your_password"
)
```

### Batch Processing

```python
files = [
    ("audio1.mp3", "image1.jpg"),
    ("audio2.mp3", "image2.jpg"),
]

results = scraper.process_batch(files, language="ar")
```

## Important Notes

- TikTok may require 2FA or captcha verification
- Wait times can vary depending on TikTok's processing speed
- Videos are automatically deleted by default after subtitle extraction
- Use responsibly and respect TikTok's Terms of Service
