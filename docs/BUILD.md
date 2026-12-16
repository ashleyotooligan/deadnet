# Build and maintain Deadnet

Use Python 3.11 or newer from the checkout root. There is no package installation step for the core. The prebuilt viewer works without Python.

## Reassemble the HTML

```sh
python -m deadnet view
python -m deadnet view --tape examples/local-42.json --out runs/example.html
```

The bundler reads the viewer sources, raw text artwork, example experiment rows and font. It emits one HTML file with no external requests. It escapes data before embedding it. The selected tape must match the network directory. The archive tab includes detached proof metadata when the selected tape matches the published story; verify that proof separately.

## Draw or write

- The six robots are monochrome text sprites. Keep them within 18 columns. Leave their feet on the last line. The amber highlighting uses the centered label below each robot as a locator.
- A room has 37 lines of 101 printable characters including spaces. Keep trailing spaces when editing. The hand-authored drawing commands in [draw_rooms.py](../tools/draw_rooms.py) generate the room files. Running the script overwrites manual edits to rooms. The [site header script](../tools/draw_sites.py) behaves the same way for pages.
- The [wordmark](../art/title.txt), [portrait](../art/masthead.txt) and [small mark](../art/mark.txt) are separate, editable text assets. The avatar and cover are renderings of that text.
- An episode line is `room|author|prior ID|title or -|body`. Use `0` for a new conversation root. Lines starting with `#` are notes. To try a new story, edit [the score](../world/two-rings.txt) in your own copy and run:

```sh
python -m deadnet score --out runs/story.json
python -m deadnet view --tape runs/story.json --out runs/story.html
```

For a complete fork, regenerate the signed example and update its trusted pin, tests, README and screenshots together. A directory edit also changes the network fingerprint, invalidating the old tapes for that checkout. Do not copy the existing proof to another story.

## Verification and captures

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
python tools/check_viewer.py
python tools/capture.py
python tools/check_links.py
```

For a system browser, pass `--chromium /path/to/chrome` to the browser tools. The capture script opens the prebuilt release offline at named event fragments. `--only 13-On-The-Wire` selects a single scene. Pixel rendering can vary by operating system. The app checks include 320, 390, 960 and 1440 px viewports. CI covers the Python checks, not browser installation.

The viewer embeds unmodified DM Mono Regular under the [SIL Open Font License](../viewer/font/OFL.txt). Its license text is included in each HTML export. All scene sources are plain ASCII. No photographs, external image URLs or image models are needed to rebuild them.
