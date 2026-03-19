"""
slideshare_dl/downloader.py
Core downloader — works with SlideShare's current HTML structure (2025+).
"""

import os
import re
import json
import shutil
import tempfile
import requests
from bs4 import BeautifulSoup
from PIL import Image as PILImage


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

SLIDE_PATTERN = re.compile(
    r"(https://image\.slidesharecdn\.com/.+?-)(\d+)(-\d+\.jpg)"
)


class SlideShareDL:
    """
    Downloads a SlideShare presentation and saves it as a PDF.

    Parameters
    ----------
    url : str
        Full SlideShare URL, e.g.
        'https://pt.slideshare.net/slideshow/my-talk/12345678'
    verbose : bool
        Print progress messages (default True).
    """

    def __init__(self, url: str, verbose: bool = True):
        self.url = url
        self.verbose = verbose

        self._log("Fetching page...")
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        self._html = response.text

        soup = BeautifulSoup(self._html, "html.parser")
        self.title = self._get_title(soup)
        self.author = self._get_author(soup)
        self.slide_count = None  # filled after download

        self._base_url, self._suffix = self._extract_slide_pattern()
        self._log(f"Title  : {self.title}")
        self._log(f"Author : {self.author}")
        self._log(f"Pattern: {self._base_url}N{self._suffix}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def download(self, output: str = "", max_slides: int = 0) -> str:
        """
        Download all slides and save as a PDF.

        Parameters
        ----------
        output : str
            Destination path for the PDF.  If empty, saves in the current
            directory using a sanitised version of the presentation title.
        max_slides : int
            Stop after this many slides (0 = download all).

        Returns
        -------
        str
            Absolute path of the generated PDF.
        """
        if not output:
            safe = re.sub(r"[^\w\s-]", "", self.title).strip().replace(" ", "_")
            output = os.path.join(os.getcwd(), f"{safe}.pdf")

        output = os.path.abspath(output)
        os.makedirs(os.path.dirname(output), exist_ok=True)

        with tempfile.TemporaryDirectory() as tmp_dir:
            slide_files = self._download_slides(tmp_dir, max_slides)
            self.slide_count = len(slide_files)
            self._log(f"\nConverting {self.slide_count} slides to PDF...")
            self._to_pdf(slide_files, output)

        self._log(f"PDF saved: {output}")
        return output

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_title(self, soup: BeautifulSoup) -> str:
        try:
            data = self._next_data(soup)
            if data:
                # Next.js hydration data — walk common paths
                for path in [
                    ["props", "pageProps", "slideshow", "title"],
                    ["props", "pageProps", "data", "slideshow", "title"],
                ]:
                    val = _nested_get(data, path)
                    if val:
                        return str(val)
            # Fallback: first <h1>
            h1 = soup.find("h1")
            if h1:
                return h1.get_text(strip=True)
        except Exception:
            pass
        return "presentation"

    def _get_author(self, soup: BeautifulSoup) -> str:
        try:
            data = self._next_data(soup)
            if data:
                for path in [
                    ["props", "pageProps", "slideshow", "username"],
                    ["props", "pageProps", "data", "slideshow", "username"],
                    ["props", "pageProps", "slideshow", "authorName"],
                ]:
                    val = _nested_get(data, path)
                    if val:
                        return str(val)
            el = soup.find("a", attrs={"class": lambda c: c and "author" in c.lower()})
            if el:
                return el.get_text(strip=True)
        except Exception:
            pass
        return "Unknown"

    def _next_data(self, soup: BeautifulSoup):
        """Parse the __NEXT_DATA__ JSON blob embedded by Next.js."""
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if tag and tag.string:
            return json.loads(tag.string)
        return None

    def _extract_slide_pattern(self):
        """Return (base_url, suffix) for slide image URLs."""
        all_imgs = re.findall(
            r"https://image\.slidesharecdn\.com/[^\"'\\]+\.jpg", self._html
        )
        for img in all_imgs:
            m = SLIDE_PATTERN.match(img)
            if m:
                return m.group(1), m.group(3)
        raise ValueError(
            "Could not detect slide image pattern. "
            "The presentation may be private or the page structure has changed."
        )

    def _download_slides(self, tmp_dir: str, max_slides: int) -> list:
        """Download slides sequentially; stop on first 404."""
        self._log("Downloading slides...")
        slide_files = []
        n = 1
        while True:
            if max_slides and n > max_slides:
                self._log(f"  Reached max_slides limit ({max_slides}).")
                break
            slide_url = f"{self._base_url}{n}{self._suffix}"
            resp = requests.get(slide_url, headers=HEADERS, timeout=30)
            if resp.status_code == 404:
                self._log(
                    f"  Slide {n} → 404. Done ({n - 1} slides total)."
                )
                break
            resp.raise_for_status()
            path = os.path.join(tmp_dir, f"slide_{n:04d}.jpg")
            with open(path, "wb") as f:
                f.write(resp.content)
            self._log(
                f"  Slide {n:3d}  {len(resp.content) // 1024:4d} KB", end="\r"
            )
            slide_files.append(path)
            n += 1
        return slide_files

    def _to_pdf(self, slide_files: list, output: str):
        """Merge JPEGs into a single PDF using Pillow."""
        images = [PILImage.open(f).convert("RGB") for f in slide_files]
        if not images:
            raise RuntimeError("No slides downloaded — cannot create PDF.")
        first, rest = images[0], images[1:]
        first.save(output, save_all=True, append_images=rest)

    def _log(self, msg: str, **kwargs):
        if self.verbose:
            print(msg, **kwargs)


# ------------------------------------------------------------------
# Utility
# ------------------------------------------------------------------

def _nested_get(d: dict, keys: list):
    """Safely traverse a nested dict by a list of keys."""
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d
