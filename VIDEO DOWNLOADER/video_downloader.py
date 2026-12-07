#!/usr/bin/env python3
"""
Simple interactive video downloader using yt-dlp.
Run it, paste a URL, pick a format -> it downloads automatically.

Setup (one time):
    pip install yt-dlp

Also install ffmpeg (needed for merging HD video + audio):
    Windows: winget install ffmpeg
    (or download from https://ffmpeg.org and add to PATH)
"""

import subprocess
import sys
import os

def check_yt_dlp():
    try:
        import yt_dlp  # noqa
        return True
    except ImportError:
        return False

def download(url, choice):
    # Save to a "Downloads_YT" folder next to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_folder = os.path.join(script_dir, "Downloads_YT")
    os.makedirs(out_folder, exist_ok=True)
    out_template = os.path.join(out_folder, "%(title)s.%(ext)s")

    base = [sys.executable, "-m", "yt_dlp"]

    if choice == "1":
        # Best quality video (up to 4K if available), merged with best audio
        cmd = base + ["-f", "bv*+ba/b", "--merge-output-format", "mp4", "-o", out_template, url]
    elif choice == "2":
        # 1080p max (HD, smaller file than best)
        cmd = base + ["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4", "-o", out_template, url]
    elif choice == "3":
        # 720p (good balance, smaller size)
        cmd = base + ["-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4", "-o", out_template, url]
    elif choice == "4":
        # 480p (low size, quick share)
        cmd = base + ["-f", "bv*[height<=480]+ba/b[height<=480]", "--merge-output-format", "mp4", "-o", out_template, url]
    elif choice == "5":
        # Audio only - mp3
        cmd = base + ["-x", "--audio-format", "mp3", "-o", out_template, url]
    elif choice == "6":
        # Subtitles/transcript only, no video
        cmd = base + ["--write-auto-sub", "--skip-download", "--sub-lang", "en", "-o", out_template, url]
    else:
        print("Invalid choice, defaulting to best quality video.")
        cmd = base + ["-f", "bv*+ba/b", "--merge-output-format", "mp4", "-o", out_template, url]

    print("\nDownloading... this may take a moment depending on file size.\n")
    subprocess.run(cmd)
    print(f"\nDone! Check the folder: {out_folder}\n")

def main():
    if not check_yt_dlp():
        print("yt-dlp is not installed. Run this first:\n    pip install yt-dlp\n")
        sys.exit(1)

    print("=" * 50)
    print("  QUICK VIDEO DOWNLOADER")
    print("=" * 50)

    url = input("\nPaste the video URL: ").strip()
    if not url:
        print("No URL entered, exiting.")
        sys.exit(1)

    print("""
What do you want?
  1. Best quality video (highest available, largest file)
  2. HD video (1080p)
  3. Medium video (720p)
  4. Low size video (480p)
  5. Audio only (mp3)
  6. Subtitles/transcript only (text file, no video)
""")
    choice = input("Enter choice (1-6): ").strip()
    download(url, choice)

if __name__ == "__main__":
    main()