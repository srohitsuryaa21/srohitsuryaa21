# Drawing car 21

The number on the nose comes from my GitHub handle. The Silverstone project inspired the car, and the vermilion, ink and warm paper come from [my portfolio](https://rohitsuryaa.com).

[studio.py](studio.py) draws the open-wheel racer from above. I drew one side of the suspension, wings and bodywork, mirrored those parts across the centreline, then added the cockpit and lettering. The painted kerbs repeat every 120 SVG units. Moving them by that distance creates a seamless loop while the car stays still.

## Make the prints

Run from this repository with Python 3.11 or newer in a virtual environment.

```sh
python -m pip install fonttools==4.63.0 brotli==1.2.0
python studio.py
git diff --stat -- assets
```

The script converts the bundled Manrope subset to paths. No web font, rendering service or account key is needed. A fixed seed keeps the asphalt texture stable. The README switches posters with a `picture` element. Motion only starts when the viewer's browser reports no reduced-motion preference.

| Drawing | Output |
| --- | --- |
| `poster()` and `car()` | [Light](assets/grid-light.svg) · [Dark](assets/grid-dark.svg) |
| `panels()` | [GuardCart](assets/spend.svg) · [Laser trim](assets/laser.svg) · [Blade pitch](assets/pitch.svg) |

To change a project, update its illustration, destination and alt text together in [README.md](README.md). The earlier [skyline generator](paint.py) draws a separate set of files for the [city edition](https://github.com/srohitsuryaa21/srohitsuryaa21/tree/06ffc5bd9466e5ee1a3f4af6f914ce7b3b92f12e).
