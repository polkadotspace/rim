# TikTok Subtitle Scraper - Complete Usage Guide

This guide provides detailed instructions for using the TikTok Subtitle Scraper to extract Arabic auto-generated subtitles.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Usage Methods](#usage-methods)
5. [API Reference](#api-reference)
6. [Troubleshooting](#troubleshooting)

## Quick Start

```bash
# 1. Install
pip install -r requirements.txt
playwright install chromium

# 2. Configure
cp .env.example .env
# Edit .env with your TikTok credentials

# 3. Run
python -c "
from tiktok_scraper import TikTokSubtitleScraper
scraper = TikTokSubtitleScraper()
subtitle = scraper.process('audio.mp3', 'image.jpg', language='ar')
print(subtitle)
"
```

## Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg (for video processing)
- TikTok account

### Install FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html

### Install Python Dependencies

```bash
# Install from requirements.txt
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Or install as a package
pip install -e .
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Required
TIKTOK_USERNAME=your_username_or_email
TIKTOK_PASSWORD=your_password

# Optional
TIKTOK_WAIT_TIME=60        # Seconds to wait for subtitle generation
DELETE_AFTER_SCRAPE=true   # Delete video after extracting subtitles
```

### Security Notes

- Never commit `.env` to version control
- Use app-specific passwords if available
- Consider using a dedicated test account

## Usage Methods

### Method 1: Python API

```python
from tiktok_scraper import TikTokSubtitleScraper

# Initialize
scraper = TikTokSubtitleScraper()

# Process single file
subtitle = scraper.process(
    audio_path="path/to/audio.mp3",
    image_path="path/to/image.jpg",
    caption="Optional caption",
    language="ar"  # Arabic
)

print(subtitle)
```

### Method 2: Command Line

```bash
# Basic usage
python -m tiktok_scraper.cli audio.mp3 image.jpg

# With options
python -m tiktok_scraper.cli \
    audio.mp3 \
    image.jpg \
    --caption "My video" \
    --language ar \
    --wait 90 \
    --output subtitle.txt

# Show browser (for debugging)
python -m tiktok_scraper.cli audio.mp3 image.jpg --show-browser
```

### Method 3: Batch Processing

```python
from tiktok_scraper import TikTokSubtitleScraper

scraper = TikTokSubtitleScraper()

files = [
    ("audio1.mp3", "image1.jpg"),
    ("audio2.mp3", "image2.jpg"),
    ("audio3.mp3", "image3.jpg"),
]

results = scraper.process_batch(files, language="ar")

for (audio, image), subtitle in results.items():
    print(f"{audio}: {subtitle}")
```

## API Reference

### TikTokSubtitleScraper

Main class for the scraper.

#### Constructor

```python
TikTokSubtitleScraper(
    username=None,          # TikTok username (or from env)
    password=None,          # TikTok password (or from env)
    headless=True,          # Run browser in background
    temp_dir="temp",        # Directory for temporary files
    wait_time=60,           # Time to wait for subtitle generation
    delete_after=True       # Delete video after extraction
)
```

#### Methods

##### process()

Process a single audio/image pair.

```python
subtitle = scraper.process(
    audio_path: str,        # Path to audio file
    image_path: str,        # Path to image file
    caption: str = "",      # Video caption
    language: str = "ar",   # Caption language code
    resolution: tuple = (1080, 1920)  # Video resolution
) -> Optional[str]
```

**Returns:** Extracted subtitle text or None

##### process_batch()

Process multiple audio/image pairs.

```python
results = scraper.process_batch(
    files: list,            # List of (audio_path, image_path) tuples
    caption: str = "",      # Base caption for videos
    language: str = "ar"    # Caption language
) -> dict
```

**Returns:** Dictionary mapping file pairs to subtitles

### VideoCreator

Create videos from audio and images.

```python
from tiktok_scraper.video_creator import VideoCreator

creator = VideoCreator(output_dir="temp")
video_path = creator.create_video(
    audio_path="audio.mp3",
    image_path="image.jpg",
    resolution=(1080, 1920)
)
```

## Troubleshooting

### Issue: Login Failed

**Solution:**
- Verify credentials in `.env`
- Check for 2FA requirements
- Try logging in manually first
- Use `--show-browser` to see what's happening

### Issue: No Subtitles Found

**Possible causes:**
- TikTok hasn't generated captions yet (increase `wait_time`)
- Audio quality too poor for auto-captioning
- Language not supported by TikTok
- Caption feature not available in your region

**Solution:**
```python
scraper = TikTokSubtitleScraper(wait_time=120)  # Wait longer
```

### Issue: Upload Failed

**Possible causes:**
- Video format not supported
- File size too large
- Network issues
- Rate limiting

**Solution:**
- Check video file is created properly
- Try smaller resolution
- Wait between uploads

### Issue: Video Creation Failed

**Possible causes:**
- FFmpeg not installed
- Invalid audio/image format
- Insufficient disk space

**Solution:**
```bash
# Check FFmpeg
ffmpeg -version

# Check file formats
file audio.mp3
file image.jpg
```

### Issue: Browser Not Found

**Solution:**
```bash
# Reinstall Playwright browsers
playwright install chromium
```

## Advanced Usage

### Custom Video Resolution

```python
# Square video (Instagram style)
scraper.process(
    audio_path="audio.mp3",
    image_path="image.jpg",
    resolution=(1080, 1080)
)

# Horizontal video (YouTube style)
scraper.process(
    audio_path="audio.mp3",
    image_path="image.jpg",
    resolution=(1920, 1080)
)
```

### Keep Videos on TikTok

```python
scraper = TikTokSubtitleScraper(delete_after=False)
subtitle = scraper.process("audio.mp3", "image.jpg")
# Video remains on your TikTok account
```

### Debug Mode

```python
# Show browser to debug issues
scraper = TikTokSubtitleScraper(headless=False)
```

### Multiple Languages

```python
# English subtitles
scraper.process("audio.mp3", "image.jpg", language="en")

# Spanish subtitles
scraper.process("audio.mp3", "image.jpg", language="es")

# Arabic subtitles (default)
scraper.process("audio.mp3", "image.jpg", language="ar")
```

## Best Practices

1. **Rate Limiting**: Don't upload too many videos too quickly
   ```python
   import time
   for file in files:
       scraper.process(*file)
       time.sleep(60)  # Wait between uploads
   ```

2. **Error Handling**: Always handle potential failures
   ```python
   try:
       subtitle = scraper.process(audio, image)
       if subtitle:
           save_subtitle(subtitle)
       else:
           log_error("No subtitle found")
   except Exception as e:
       log_error(f"Processing failed: {e}")
   ```

3. **Cleanup**: Ensure temporary files are cleaned
   ```python
   import shutil
   try:
       subtitle = scraper.process(audio, image)
   finally:
       shutil.rmtree("temp", ignore_errors=True)
   ```

4. **Logging**: Enable detailed logging for debugging
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

## Performance Tips

- Use headless mode for faster execution
- Adjust `wait_time` based on audio length
- Process multiple files in batches
- Use SSD for temporary files
- Close browser between batches to free memory

## Legal & Ethical Considerations

- Use only with your own TikTok account
- Respect TikTok's Terms of Service
- Don't abuse the platform with spam or excessive uploads
- This tool is for educational purposes
- Consider privacy implications of auto-generated subtitles

## Support

For issues and questions:
- Check this guide first
- Review example scripts in `examples/`
- Check GitHub issues
- Enable debug logging to diagnose problems
