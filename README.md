# Image to jacquard graph

Turns a JPG or PNG into a black and white jacquard graph (1-bit BMP) in the browser.

- One pixel is one hook and one pick. Black means the warp is lifted.
- Reads coloured designs, pencil sketches and plain black and white art.
- Gives each colour or shape its own weave, and ties floats that are too long, including where repeats join.
- Artist style redraws a reference in three colours: solid shapes, one-thread white cuts and light accents. It grows leaves and flowers into empty ground, and can repeat or mirror the design.
- Previews the design in your warp and weft colours.

Images stay on your own device. The page has no server and uploads nothing.

## How it runs

`index.html` is the whole app. On every change to `main`, GitHub Actions runs `test_app.py` and, if it passes, puts the page live on GitHub Pages.

## Run it on your computer

Download `index.html` and open it in a browser.

Weave a small sample before full production.
