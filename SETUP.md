# How the profile is made

[voyage.py](voyage.py) renders the sunset scene, the bounty poster and the 15 chart panels in `assets/voyage`. Sky, sea, ship, terrain and paper are all computed with NumPy. Every panel links to that project’s live demo, and each island’s outline hints at its project.

```sh
python -m pip install numpy scipy pillow
python voyage.py          # or one part: splash, poster, chart
```

The sailing game in [game](game) is one small page with no libraries. It runs on GitHub Pages and keeps the best score in the visitor’s browser. `python game/art.py` renders its sprites.

The theme is a fan’s nod to One Piece, and all artwork is original. The lettering uses Goudy Old Style and Rockwell, which come with Windows and Office.

Earlier versions of the profile are still in this folder. The notes below belong to one of them.

## Silverstone 2026

The plot compares lap times for Charles Leclerc and Lewis Hamilton in the [race data](https://github.com/srohitsuryaa21/SOC-Silverstone-2026/blob/4e3d885d308c31fd28aac0c7fdce7c39634e6eff/data/processed/stint_laps.csv) from my [Silverstone project](https://github.com/srohitsuryaa21/SOC-Silverstone-2026).

Both drivers were on medium tyres in their first stint. I skipped the standing start and took the next 20 laps, from lap 2 through lap 21. Every dot represents a lap. The lines connect consecutive observations without smoothing. Lower values mean faster laps.

Hamilton’s only quicker lap in this window was lap 19. His 94.606 seconds beat Leclerc’s 94.660 by 0.054 seconds. The chart describes their pace over this window. Traffic, strategy and fuel load can also affect lap times, so it cannot tell us why the gap changed.

### Reproduce the plot

[The Python script](silverstone.py) contains the 40 lap times in integer milliseconds, transcribed from the `LapTimeSeconds` column. It uses the Manrope subset and vector drawing helpers in [studio.py](studio.py). Run with Python 3.11 or newer in a virtual environment.

```sh
python -m pip install fonttools==4.63.0 brotli==1.2.0
python silverstone.py
```

The [light](assets/laps-light.svg) and [dark](assets/laps-dark.svg) versions use the same scales. The animation runs once. Browsers with reduced motion enabled show the completed chart immediately.
