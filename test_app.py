"""Checks the app in a real browser before it goes live."""
import io
import base64
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).with_name("index.html").resolve().as_uri()


PIXEL = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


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

        # Redraw: components are listed and locked, a bird drawn as a flower is caught and only that one is redrawn
        listed = ("<parts>\n1 bird 8,130 40,170 face=right bird\n2 plant 30,10 70,120 plant\n3 flower 6,60 26,80 flower\n4 ring 40,190 60,200 ring on the join\n</parts>")
        good = {1: "bird 24,150 size=30", 2: "sprig 50,120 50,12 w=2 n=5 len=12 wd=5 once", 3: "flower 16,70 r=9 n=8", 4: "ring 50,200 r=9 w=3 once"}
        asked = []

        def draws(route):
            body = json.loads(route.request.post_data)
            text = "\n".join(c.get("text", "") for c in body["messages"][0]["content"])
            if "Before anyone draws" in body["system"]:
                answer = listed
            elif "puts a finished block into repeat" in body["system"]:
                answer = "<parts></parts><drawing></drawing>"
            elif "locked components and draw each one" in body["system"]:
                ids = [int(line.split()[0]) for line in text.split("Draw these locked components:\n")[1].split("\n") if line]
                asked.append(ids)
                fixing = "What is wrong" in text
                answer = "<drawing>\n" + "\n".join(
                    f"#{n}\n" + ("flower 24,150 r=10 n=8" if n == 1 and not fixing else good[n]) for n in ids) + "\n</drawing>"
            else:
                marks = dict.fromkeys(["shapes", "borders", "accents", "balance", "likeness"], 92)
                answer = json.dumps({"subject": "s", "summary": "ok", "scores": marks, "wrong": [], "lesson": ""})
            route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"},
                          body=json.dumps({"content": [{"type": "text", "text": answer}], "usage": {}}))

        page.unroute("https://api.anthropic.com/**")
        page.route("https://api.anthropic.com/**", draws)
        page.evaluate("""() => { const c = document.createElement('canvas'); c.width = 100; c.height = 200; const x = c.getContext('2d');
            x.fillStyle = '#fff'; x.fillRect(0, 0, 100, 200); x.fillStyle = '#a02'; x.fillRect(46, 10, 8, 110); x.fillRect(42, 192, 16, 8);
            x.fillRect(10, 135, 20, 30); x.fillRect(70, 135, 20, 30); window.testPicture = c.toDataURL().split(',')[1]; }""")
        page.check("#gate")
        page.select_option("#meth", "draw")
        page.set_input_files("#file", {"name": "bird.png", "mimeType": "image/png",
                                       "buffer": base64.b64decode(page.evaluate("window.testPicture"))})
        page.wait_for_timeout(800)
        page.wait_for_function("!document.querySelector('#go').disabled")
        assert "approved" in page.inner_text("#rank"), page.inner_text("#aisay") + page.inner_text("#iss")
        assert asked[-1] == [1], f"redrew {asked}, expected only the bird"
        assert page.inner_text("#cmt").startswith("4 of 4"), page.inner_text("#cmt")
        with page.expect_download() as d:
            page.click("#two")
        design = np.array(Image.open(d.value.path()))
        assert (design == np.roll(design[:, ::-1], 1, 1)).all(), "the halves do not meet on a centre thread"

        # Repeat: a ring that leaves the bottom comes in at the top, as on endless cloth
        page.evaluate("document.querySelectorAll('#cml details').forEach(d => d.open = true)")
        assert page.is_visible("#rpc") and "stop dead" not in page.inner_text("#rpm"), page.inner_text("#rpm")
        assert design[:4].any() and design[-4:].any(), "nothing crosses the join on endless cloth"

        # Library: an artist motif is placed thread for thread, with no AI drawing
        library = {"examples": [{"k": "line", "n": "", "a": PIXEL, "b": PIXEL}], "lessons": [],
                   "library": [{"n": "test_flower", "k": "flower", "f": "", "w": 19, "h": 19, "d": "19b" + "b17ab" * 17 + "19b"}]}
        page.set_input_files("#exl", {"name": "e.json", "mimeType": "application/json", "buffer": json.dumps(library).encode()})
        page.wait_for_function("document.querySelectorAll('#lbl li').length == 1")
        card = page.locator("#cml li", has_text="3. flower")
        card.locator("summary").click()
        before = len(asked)
        card.locator("select").nth(1).select_option("test_flower")
        page.wait_for_timeout(500)
        page.uncheck("#gate")
        with page.expect_download() as d:
            page.click("#two")
        design = np.array(Image.open(d.value.path()))
        square = np.zeros((19, 19), int); square[[0, -1]] = 1; square[:, [0, -1]] = 1
        found = any((design[y:y + 19, x:x + 19] == square).all() for y in range(50, 75) for x in range(0, 20))
        assert len(asked) == before and found, "the artist motif was not placed as it is"
        page.check("#gate")

        # Artist final: a file holding the block four times gives one clean block in three tones
        half = np.zeros((40, 21), "uint8"); half[5:30, 3:12] = 1; half[10:20, 5:9] = 2; half[:, 20] = 1
        block = np.zeros((40, 40), "uint8"); block[:, :21] = half; block[:, 21:] = half[:, 19:0:-1]
        tones = np.array([[250, 253, 250], [35, 90, 35], [45, 155, 30]])
        noisy = np.clip(tones[np.tile(block, (2, 2))] + np.random.default_rng(1).integers(-12, 13, (80, 80, 3)), 0, 255).astype("uint8")
        page.evaluate("document.querySelector('#cutd0').open = true")
        page.set_input_files("#cute", {"name": "final.png", "mimeType": "image/png", "buffer": png(Image.fromarray(noisy))})
        page.wait_for_selector("#finbmp")
        with page.expect_download() as d:
            page.click("#finbmp")
        clean = np.array(Image.open(d.value.path()))
        assert clean.shape == (40, 40) and (clean == block).all(), "the clean BMP is not the artist's block"
        page.uncheck("#gate")

        page.click("#mS")
        assert longest_float(graph()) <= 8, "sketch mode leaves a long float"

        page.set_viewport_size({"width": 390, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth") <= 390, "page is too wide for a phone"
        assert not errors, errors
    print("All checks passed")


if __name__ == "__main__":
    main()
