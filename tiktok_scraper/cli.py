"""
Command-line interface for TikTok Subtitle Scraper
"""

import argparse
import sys
import logging
from pathlib import Path
from .scraper import TikTokSubtitleScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="TikTok Voice + Image Subtitle Scraper"
    )

    parser.add_argument(
        "audio",
        help="Path to audio file (mp3, wav, etc.)"
    )

    parser.add_argument(
        "image",
        help="Path to image file (jpg, png, etc.)"
    )

    parser.add_argument(
        "-u", "--username",
        help="TikTok username (or set TIKTOK_USERNAME env var)"
    )

    parser.add_argument(
        "-p", "--password",
        help="TikTok password (or set TIKTOK_PASSWORD env var)"
    )

    parser.add_argument(
        "-c", "--caption",
        default="",
        help="Video caption/description"
    )

    parser.add_argument(
        "-l", "--language",
        default="ar",
        help="Caption language code (default: ar for Arabic)"
    )

    parser.add_argument(
        "-w", "--wait",
        type=int,
        default=60,
        help="Time to wait for subtitle generation in seconds (default: 60)"
    )

    parser.add_argument(
        "--no-delete",
        action="store_true",
        help="Keep video on TikTok (don't delete after extraction)"
    )

    parser.add_argument(
        "--show-browser",
        action="store_true",
        help="Show browser window (not headless)"
    )

    parser.add_argument(
        "-o", "--output",
        help="Output file for subtitle text (default: print to stdout)"
    )

    parser.add_argument(
        "--width",
        type=int,
        default=1080,
        help="Video width (default: 1080)"
    )

    parser.add_argument(
        "--height",
        type=int,
        default=1920,
        help="Video height (default: 1920 for TikTok vertical)"
    )

    args = parser.parse_args()

    # Validate files exist
    if not Path(args.audio).exists():
        print(f"Error: Audio file not found: {args.audio}", file=sys.stderr)
        return 1

    if not Path(args.image).exists():
        print(f"Error: Image file not found: {args.image}", file=sys.stderr)
        return 1

    try:
        # Initialize scraper
        scraper = TikTokSubtitleScraper(
            username=args.username,
            password=args.password,
            headless=not args.show_browser,
            wait_time=args.wait,
            delete_after=not args.no_delete
        )

        # Process video
        print(f"Processing: {args.audio} + {args.image}")
        subtitle = scraper.process(
            audio_path=args.audio,
            image_path=args.image,
            caption=args.caption,
            language=args.language,
            resolution=(args.width, args.height)
        )

        if subtitle:
            # Output subtitle
            if args.output:
                with open(args.output, "w", encoding="utf-8") as f:
                    f.write(subtitle)
                print(f"\nSubtitle saved to: {args.output}")
            else:
                print("\n" + "=" * 60)
                print("EXTRACTED SUBTITLE:")
                print("=" * 60)
                print(subtitle)
                print("=" * 60)

            return 0
        else:
            print("Error: Failed to extract subtitle", file=sys.stderr)
            return 1

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
