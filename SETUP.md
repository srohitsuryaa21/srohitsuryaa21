# After hours

The banner hides a couple of clues to the work below it. The car on the monitor links the scene to my Silverstone analysis, and the turbines on the ridge are a nod to my blade pitch research. The pizza is there for late-night debugging.

The [workspace illustration](assets/after-hours.png) was created with OpenAI image generation. The six project sprites are drawn separately in [Python](arcade.py). They're standalone SVGs with a small CSS animation each. Each image links directly to a repository.

## Rebuild the six project tiles

Run these commands in a virtual environment with Python 3.11 or newer.

```sh
python -m pip install fonttools==4.63.0 brotli==1.2.0
python arcade.py
git diff --stat -- assets
```

Each character in a sprite represents one coloured pixel. The renderer groups neighbouring pixels into SVG paths. For type, it uses the bundled Manrope subset and the drawing functions in [studio.py](studio.py). The motion rules only run when the browser reports no preference for reduced motion.

Edit `WORK` in [arcade.py](arcade.py) to change the labels, colours or illustration for each tile. Update the corresponding link, alt text and plain-text list in [README.md](README.md), then regenerate the artwork.

## Earlier editions

[Car 21](https://github.com/srohitsuryaa21/srohitsuryaa21/tree/94508d45bfbcb981e0b5a543d0b012e28e110919) · [City at dusk](https://github.com/srohitsuryaa21/srohitsuryaa21/tree/06ffc5bd9466e5ee1a3f4af6f914ce7b3b92f12e)
