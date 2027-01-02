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

**Redraw by components** (the default) works in three steps.

1. Claude lists every component of the reference: birds, animals, vines, plants, flowers, ribbons, medallions. Each has a kind, a name and a box. The list is locked, shown on the page and can be corrected.
2. Claude draws the components a few at a time from a kit of stems, leaves, flowers, ribbons and animals. The tool never lets one component erase another, and birds and animals keep clear ground around them.
3. The page matches every component with the list at no cost: present, the same kind, in its place, whole, with its eyes. Only those that fail are drawn again. Claude then compares the result with the reference once more.

**Artist's motifs.** A motif is a piece cut thread for thread from a finished artist design. Where a component is the same thing as a motif, the page places the artist's own piece and no AI draws it. To add one, open an artist final on the page and draw a loop around the motif. Each component also has a card with the reference, the design and a better idea. A taught idea goes with every later design. Motifs and ideas live in your browser and your examples file, never in this repository.

**Repeat.** The block is drawn on endless cloth: what leaves one edge comes in on the other. The page lays four blocks together, finds strokes that stop at a join and holes that open there, and rings them. Claude then adds what finishes the cloth, such as a small motif where four blocks meet. Choose Single piece for a design that does not repeat.

**The artist's hand.** Plants, small flowers and birds come from the artist's library first. Leaves are long, slim and close. Open ground is filled with whole small motifs, then leaves, until about half the cloth is motif. Ribbons of a frame meet at the corner. Mirrored halves meet on a centre thread. A piece that is crowded out is moved or made a little smaller by the page at no cost.

**Artist finals.** Open a finished design to save one exact block as a clean three-tone BMP, or to see it beside the software's design with every differing pixel marked.

The number of leaves or petals may differ. The kind of thing may not. Haiku 5.5 is the default model and spending stops at a limit you set. **Trace and correct** is the older method.

**Study the artist pairs** compares three pictures of each job: the reference, this tool's own draft and the artist's final. Claude writes general rules on white space and motifs from the differences. The rules can be read and removed, and go with every later review of that kind.

Examples and lessons are kept in your browser. Save them as a file to back them up or move them. Do not add an artist's work to this public repository.

The key is never part of this code. It is typed by you, stays in your browser and goes only to Anthropic.

Without an AI review, images stay on your own device. With one, the design and your examples go to the Claude API.

## How it runs

`index.html` is the whole app. On every change to `main`, GitHub Actions runs `test_app.py` and, if it passes, puts the page live on GitHub Pages.

## Run it on your computer

Download `index.html` and open it in a browser.

Weave a small sample before full production.
