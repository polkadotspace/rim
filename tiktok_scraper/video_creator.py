"""
Video Creator Module

Combines audio files with static images to create video files.
"""

import os
from pathlib import Path
from typing import Optional
from moviepy.editor import AudioFileClip, ImageClip, CompositeVideoClip
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoCreator:
    """Creates videos by combining audio and images."""

    def __init__(self, output_dir: str = "temp"):
        """
        Initialize VideoCreator.

        Args:
            output_dir: Directory to store temporary video files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def create_video(
        self,
        audio_path: str,
        image_path: str,
        output_path: Optional[str] = None,
        resolution: tuple = (1080, 1920)  # TikTok vertical format
    ) -> str:
        """
        Create a video by combining audio and a static image.

        Args:
            audio_path: Path to the audio file (mp3, wav, etc.)
            image_path: Path to the image file (jpg, png, etc.)
            output_path: Optional output path. If None, auto-generates one.
            resolution: Video resolution (width, height). Default is TikTok vertical.

        Returns:
            Path to the created video file

        Raises:
            FileNotFoundError: If audio or image file doesn't exist
            Exception: If video creation fails
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")

        logger.info(f"Creating video from audio: {audio_path} and image: {image_path}")

        try:
            # Load audio
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration

            # Load and resize image to fit TikTok format
            image_clip = ImageClip(image_path)
            image_clip = image_clip.resize(resolution)
            image_clip = image_clip.set_duration(duration)

            # Combine audio and image
            video = image_clip.set_audio(audio_clip)

            # Generate output path if not provided
            if output_path is None:
                output_path = self.output_dir / f"tiktok_video_{os.getpid()}.mp4"
            else:
                output_path = Path(output_path)

            # Export video
            logger.info(f"Exporting video to: {output_path}")
            video.write_videofile(
                str(output_path),
                fps=30,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=str(self.output_dir / 'temp-audio.m4a'),
                remove_temp=True,
                logger=None  # Suppress moviepy's verbose output
            )

            # Clean up
            audio_clip.close()
            image_clip.close()
            video.close()

            logger.info(f"Video created successfully: {output_path}")
            return str(output_path)

        except Exception as e:
            logger.error(f"Failed to create video: {str(e)}")
            raise

    def cleanup(self, video_path: str):
        """
        Delete a video file.

        Args:
            video_path: Path to the video file to delete
        """
        try:
            if os.path.exists(video_path):
                os.remove(video_path)
                logger.info(f"Deleted video file: {video_path}")
        except Exception as e:
            logger.error(f"Failed to delete video: {str(e)}")
