"""
RoccaGames Video Compressor
Licensed under the MIT License.

Requirements:
    Python 3
    FFmpeg installed and available on PATH

Usage:
    python video_compressor.py input.mp4 output.mp4
    python video_compressor.py input.mkv output.mp4 --quality 23

Lower quality values preserve more detail but produce larger files.
"""

import argparse
import shutil
import subprocess
from pathlib import Path


def compress_video(source, destination, quality=28):
    source = Path(source)
    destination = Path(destination)

    if not source.is_file():
        raise FileNotFoundError("Input video not found.")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output must be different.")

    if destination.exists():
        raise FileExistsError("Output file already exists.")

    if destination.suffix.lower() != ".mp4":
        raise ValueError("Output filename must end in .mp4.")

    if not shutil.which("ffmpeg"):
        raise RuntimeError("Please install FFmpeg first.")

    command = [
        "ffmpeg",
        "-n",
        "-i", str(source),
        "-map", "0:v:0",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", str(quality),
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        str(destination)
    ]

    subprocess.run(command, check=True)

    original = source.stat().st_size
    compressed = destination.stat().st_size

    print("Compression complete.")
    print(f"Original: {original / 1048576:.2f} MB")
    print(f"Output: {compressed / 1048576:.2f} MB")

    if original:
        savings = (1 - compressed / original) * 100
        print(f"Size reduction: {savings:.1f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="RoccaGames Video Compressor"
    )

    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument(
        "--quality",
        type=int,
        choices=range(0, 52),
        default=28
    )

    args = parser.parse_args()

    try:
        compress_video(args.input, args.output, args.quality)
    except (OSError, ValueError, RuntimeError,
            subprocess.CalledProcessError) as error:
        parser.exit(1, f"Error: {error}\n")
