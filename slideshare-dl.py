#!/usr/bin/env python3
"""
slideshare-dl  —  Command-line interface
Usage: python slideshare-dl.py <url> [options]
"""

import argparse
import sys
import os

# Allow running directly from the repo root without installing
sys.path.insert(0, os.path.dirname(__file__))

from slideshare_dl import SlideShareDL


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="slideshare-dl",
        description="Download a SlideShare presentation as a PDF.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Save to current directory (auto filename from title)
  python slideshare-dl.py https://pt.slideshare.net/slideshow/my-talk/12345678

  # Specify output path
  python slideshare-dl.py https://pt.slideshare.net/slideshow/my-talk/12345678 \\
      -o ~/Downloads/my-talk.pdf

  # Copy to Windows Downloads after saving (WSL)
  python slideshare-dl.py https://pt.slideshare.net/slideshow/my-talk/12345678 \\
      -o ~/Downloads/my-talk.pdf --windows-user going

  # Download only the first 10 slides
  python slideshare-dl.py https://pt.slideshare.net/slideshow/my-talk/12345678 \\
      --max-slides 10
        """,
    )
    parser.add_argument("url", help="Full SlideShare presentation URL")
    parser.add_argument(
        "-o", "--output",
        default="",
        help=(
            "Output PDF path. "
            "Defaults to <title>.pdf in the current directory. "
            "Use /mnt/c/Users/<user>/Downloads/file.pdf to save directly to Windows."
        ),
    )
    parser.add_argument(
        "--windows-user",
        default="",
        metavar="USERNAME",
        help=(
            "After saving, copy the PDF to C:\\Users\\<USERNAME>\\Downloads\\ "
            "(WSL only). Example: --windows-user going"
        ),
    )
    parser.add_argument(
        "--max-slides",
        type=int,
        default=0,
        metavar="N",
        help="Download at most N slides (default: all).",
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output.",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        dl = SlideShareDL(args.url, verbose=not args.quiet)
        pdf_path = dl.download(output=args.output, max_slides=args.max_slides)

        if args.windows_user:
            import shutil
            win_path = f"/mnt/c/Users/{args.windows_user}/Downloads/{os.path.basename(pdf_path)}"
            shutil.copy(pdf_path, win_path)
            print(f"Copied to Windows: {win_path}")

        print(f"\nDone! {dl.slide_count} slides → {pdf_path}")

    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
