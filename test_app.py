"""Checks the app in a real browser before it goes live."""
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).with_name("index.html").resolve().as_uri()


def longest_float(graph):
    """Longest run of equal cells per line, reading each line as a ring."""
    best = 0
    for lines in (graph, graph.T):
        for line in lines:
            turns = np.flatnonzero(line != np.roll(line, 1))
            gaps = np.diff(np.r_[turns, turns[0] + len(line)]) if len(turns) else [len(line)]
            best = max(best, max(gaps))
    return best


def png(image):
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


def main():
    art = Image.new("RGB", (360, 360), "white")
    ImageDraw.Draw(art).ellipse((60, 60, 300, 300), fill="black")
    with sync_playwright() as p:
        page = p.chromium.launch().new_page(viewport={"width": 1100, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE)
        page.wait_for_timeout(1000)

        def graph():
            page.wait_for_timeout(1000)
            with page.expect_download() as d:
                page.click("#one")
            return np.array(Image.open(d.value.path()))

        page.check("#bind")
        assert longest_float(graph()) <= 8, "a float is longer than 8"

        page.set_input_files("#file", {"name": "circle.png", "mimeType": "image/png", "buffer": png(art)})
        page.wait_for_timeout(500)
        page.click("#mB")
        page.uncheck("#bind")
        assert (graph() == (np.array(art.convert("L")) > 127)).all(), "pixels do not match the image"

        page.click("#mS")
        assert longest_float(graph()) <= 8, "sketch mode leaves a long float"

        page.set_viewport_size({"width": 390, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth") <= 390, "page is too wide for a phone"
        assert not errors, errors
    print("All checks passed")


if __name__ == "__main__":
    main()
