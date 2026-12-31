# Image to jacquard graph

Turns a JPG or PNG into a black and white jacquard graph (1-bit BMP) in the browser.

- One pixel is one hook and one pick. Black means the warp is lifted.
- Reads coloured designs, pencil sketches and plain black and white art.
- Gives each colour or shape its own weave, and ties floats that are too long, including where repeats join.
- Artist style redraws a reference in three colours: solid shapes, one-thread white cuts and light accents. It grows leaves and flowers into empty ground, and can repeat or mirror the design.
- Previews the design in your warp and weft colours.

## AI review

Paste your own Claude API key and drop in a reference. In Artist style, Claude compares the graph with the reference and with approved examples of the same kind (hand drawing, line drawing or colour picture). It scores shapes, borders, accents, balance and likeness, lists faults a buyer would see, and corrects them for up to four rounds.

**Nothing is released until it passes.** The graph stays covered and the downloads stay locked until there is no blocking fault and the score reaches the pass mark. Changing an approved design locks it again. The switch "Release only designs the AI approves" turns this off. Weave graph, Line sketch and Plain black and white are not checked by the AI.

**Redraw like the artist** (the default) does not trace. Claude reads the enlarged reference on a numbered thread grid and writes the design as a list of stems, matched leaves, flowers, ribbons, birds, animals and eyes. The tool draws each element at one even thickness, keeps a white thread between pieces and mirrors symmetrical designs exactly. Claude then inspects the result and corrects its own list, for up to three rounds. Saved good examples keep their list, so later drawings can learn from it. **Trace and correct** is the older method.

**Study the artist pairs** compares three pictures of each job: the reference, this tool's own draft and the artist's final. Claude writes general rules on white space and motifs from the differences. The rules can be read and removed, and go with every later review of that kind.

Examples and lessons are kept in your browser. Save them as a file to back them up or move them. Do not add an artist's work to this public repository.

The key is never part of this code. It is typed by you, stays in your browser and goes only to Anthropic.

Without an AI review, images stay on your own device. With one, the design and your examples go to the Claude API.

## How it runs

`index.html` is the whole app. On every change to `main`, GitHub Actions runs `test_app.py` and, if it passes, puts the page live on GitHub Pages.

## Run it on your computer

Download `index.html` and open it in a browser.

Weave a small sample before full production.
