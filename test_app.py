"""Checks the app in a real browser before it goes live."""
import io
import json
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

        # Artist style: three colours, solid shapes, an exact repeat, short floats
        sketch = Image.new("RGB", (300, 300), "white")
        pen = ImageDraw.Draw(sketch)
        pen.ellipse((60, 60, 160, 160), outline="black", width=3)
        pen.line((90, 110, 130, 110), fill="black", width=3)
        page.set_input_files("#file", {"name": "leaf.png", "mimeType": "image/png", "buffer": png(sketch)})
        page.wait_for_timeout(1500)
        assert page.is_visible("#cover") and page.is_disabled("#two"), "an unchecked design was released"
        page.uncheck("#gate")
        page.select_option("#ax", "2,1,0")
        assert longest_float(graph()) <= 8, "artist style leaves a long float"
        with page.expect_download() as d:
            page.click("#two")
        design = np.array(Image.open(d.value.path()))
        assert design.shape == (300, 600) and set(np.unique(design)) == {0, 1, 2}, "wrong size or colours"
        assert (design[:, :300] == design[:, 300:]).all(), "the repeat is not exact"
        assert design[80, 110] == 1 and design[110, 110] == 2, "shape or accent is missing"

        # Colour art: narrow openings stay open, a mirrored picture comes out mirrored
        rings = Image.new("RGB", (300, 300), "white")
        pen = ImageDraw.Draw(rings)
        for x in range(20, 280, 40):
            for y in range(20, 280, 40):
                pen.ellipse((x - 14, y - 14, x + 14, y + 14), outline=(150, 40, 30) if y % 80 else (30, 40, 90), width=9)
        page.set_input_files("#file", {"name": "rings.png", "mimeType": "image/png", "buffer": png(rings)})
        page.wait_for_timeout(2000)
        with page.expect_download() as d:
            page.click("#two")
        design = np.array(Image.open(d.value.path()))
        assert all(design[y, x] != 1 and design[y, x - 9] == 1 for x in range(20, 280, 40) for y in range(20, 280, 40)), "openings were closed"
        page.set_input_files("#file", {"name": "leaf.png", "mimeType": "image/png", "buffer": png(sketch)})
        page.wait_for_timeout(1500)

        # AI review, with a stand-in for the API: a correction is applied and the key is not kept
        calls = []

        def reply(route):
            body = json.loads(route.request.post_data)
            calls.append(body)
            first = len(calls) == 1
            marks = dict.fromkeys(["shapes", "borders", "accents", "balance", "likeness"], 50 if first else 92)
            answer = {"subject": "A leaf", "scores": marks, "blockers": ["x"] if first else [], "summary": "ok",
                      "issues": [], "cuts": [], "line_strength_change": 0, "lesson": "l",
                      "changes": [{"id": n, "role": "ground"} for n in range(1, 9)] if first else []}
            route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"},
                          body=json.dumps({"content": [{"type": "text", "text": json.dumps(answer)}], "usage": {}}))

        page.route("https://api.anthropic.com/**", reply)
        page.select_option("#ax", "1,1,0")
        page.check("#gate")
        assert page.is_disabled("#two"), "the gate did not lock"
        page.fill("#secretkey", "stand-in")
        page.select_option("#meth", "trace")
        page.click("#go")
        page.wait_for_function("!document.querySelector('#go').disabled")
        assert len(calls) == 2 and "approved" in page.inner_text("#rank"), page.inner_text("#aisay")
        assert page.is_enabled("#two") and not page.is_visible("#cover"), "an approved design stayed locked"

        def dark():
            with page.expect_download() as d:
                page.click("#two")
            return (np.array(Image.open(d.value.path())) == 1).mean()

        fixed = dark()
        page.click("#back")
        assert page.is_disabled("#two"), "a changed design was released"
        page.uncheck("#gate")
        assert dark() > fixed * 1.5, "the correction was not applied or not undone"
        assert not page.evaluate("Object.keys(localStorage).includes('jqKey')"), "the key was kept without consent"

        # Redraw: a script becomes whole, even, mirrored shapes, and a report is answered with edits
        script = ("<drawing mirror=yes>\nstem 50,10 50,190 w=3 g=a once\nsprig 50,180 20,40 w=2 n=4 len=12 wd=5 g=a\n"
                  "bird 24,150 size=34\nleaf 10,20 30,30\ndot 20,60 r=3\n</drawing>")
        turns = [script, 50, "<edits>\nadd flower 20,100 r=8\n</edits>", 92]

        def draws(route):
            turn = turns.pop(0)
            if isinstance(turn, int):
                marks = dict.fromkeys(["shapes", "borders", "accents", "balance", "likeness"], turn)
                turn = json.dumps({"subject": "s", "scores": marks, "blockers": ["no flower"] if turn < 85 else [],
                                   "summary": "ok", "issues": [], "cuts": [], "line_strength_change": 0, "lesson": "l", "changes": []})
            route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"},
                          body=json.dumps({"content": [{"type": "text", "text": turn}], "usage": {}}))

        page.unroute("https://api.anthropic.com/**")
        page.route("https://api.anthropic.com/**", draws)
        page.check("#gate")
        page.select_option("#meth", "draw")
        page.click("#go")
        page.wait_for_function("!document.querySelector('#go').disabled")
        assert not turns and "approved" in page.inner_text("#rank"), page.inner_text("#aisay")
        with page.expect_download() as d:
            page.click("#two")
        design = np.array(Image.open(d.value.path()))
        assert (design == design[:, ::-1]).all(), "a mirrored drawing is not symmetrical"
        page.uncheck("#gate")

        page.click("#mS")
        assert longest_float(graph()) <= 8, "sketch mode leaves a long float"

        page.set_viewport_size({"width": 390, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth") <= 390, "page is too wide for a phone"
        assert not errors, errors
    print("All checks passed")


if __name__ == "__main__":
    main()
