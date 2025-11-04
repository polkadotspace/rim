"""
Setup script for TikTok Subtitle Scraper
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="tiktok-subtitle-scraper",
    version="1.0.0",
    description="Upload voice with image to TikTok and extract auto-generated Arabic subtitles",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/tiktok-subtitle-scraper",
    packages=find_packages(),
    install_requires=[
        "playwright>=1.40.0",
        "moviepy>=1.0.3",
        "Pillow>=10.1.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.2",
        "lxml>=4.9.3",
        "TikTokApi>=6.2.0",
        "playwright-stealth>=1.0.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    entry_points={
        "console_scripts": [
            "tiktok-scraper=tiktok_scraper.cli:main",
        ],
    },
)
