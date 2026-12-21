# 💗 Ribbon Heart

**A heart drawn with light, out of twisting neon ribbons in drifting smoke, written entirely in letters.**

Threads of light rise from the bottom of the frame. They become 25 glowing ribbons that sweep and curl until they form a heart. The ribbons keep twisting and shimmering, waves of light run along them, sparkles flicker around them, and pink smoke drifts behind. Every frame is printed onto a grid of monospace letters, in one Python file.

<p align="center">
  <img src="assets/preview.webp" width="360" alt="Animated preview of the ribbon heart: threads of light rise, ribbons draw a heart, then it glows and pulses in pink smoke">
</p>

<p align="center"><sub>Preview at reduced size and frame rate. The real render is 1440×2560 at 30 FPS.</sub></p>

## The 15-second loop

| Spark | Draw | Shape | Glow | Pulse |
| :---: | :---: | :---: | :---: | :---: |
| <img src="assets/1-spark.png" width="150" alt="Threads of light rising"> | <img src="assets/2-draw.png" width="150" alt="Ribbons being drawn"> | <img src="assets/3-shape.png" width="150" alt="The heart taking shape"> | <img src="assets/4-glow.png" width="150" alt="The finished heart glowing with sparkles"> | <img src="assets/5-pulse.png" width="150" alt="A wave of light running along the heart"> |
| Threads of light rise from below | The first ribbons sweep up and out | The two halves curl into a heart | The heart is complete and sparkles appear | A wave of light runs along the ribbons |

The first 4 seconds draw the heart. The next 11 seconds loop: the ribbons twist and shimmer, the glow breathes, and two waves of light run around the heart.

## Written in words

Look closely and the picture is made of words. The ribbons are written in **love**, the rising threads in **light**, and the smoke in **smoke**. Sparkles use `*`, `+` and `·`, and the edges of every shape are traced with characters such as `/ \ | ( ) < >` chosen to match their direction.

<p align="center">
  <img src="assets/closeup.png" width="640" alt="Close-up of the heart showing the ribbons written in the word love and the smoke written in the word smoke">
</p>

<p align="center"><sub>A close-up of one ribbon at full resolution.</sub></p>

## Features

- **Made of letters.** Each frame is a grid of around 46,000 monospace characters.
- **Drawn with light.** 25 ribbon strokes appear one after another, each with a bright head, as if drawn by a light pen.
- **Living ribbons.** Each ribbon twists, waves and has fine hair-like strands along it, with light flowing along its length.
- **Pulses of light.** Twice per loop, a wave of light runs around the whole heart.
- **Smoke and glow.** Pink smoke drifts behind the heart, and a soft bloom makes the ribbons glow like neon. The glow slowly breathes.
- **Extras.** 54 rising threads of light, 38 spinning shards and 64 twinkling sparkles.
- **Live preview and video export.** Watch it in a window, or save an MP4 that's ready for Instagram, TikTok or YouTube Shorts.
- **Fast.** Frames are rendered in parallel on up to 6 CPU cores.

## Requirements

- Python 3 (tested with Python 3.13)
- [NumPy](https://numpy.org/), [pygame-ce](https://pyga.me/) and [imageio with ffmpeg](https://imageio.readthedocs.io/)

## Setup

```bash
py -m pip install numpy pygame-ce "imageio[ffmpeg]"
```

Or install from the requirements file:

```bash
py -m pip install -r requirements.txt
```

> On macOS or Linux, use `python3` in place of `py`.

## Live preview

```bash
py python/ribbon_heart.py
```

The window opens straight away and shows a progress bar while frames are prepared. Playback starts once enough frames are ready to play smoothly.

| Key | Action |
| --- | --- |
| `Space` | Pause or resume |
| `R` | Restart from the beginning |
| `S` | Record a lossless video |
| `Shift` + `S` | Record a video for social media |
| `Esc` | Quit |

## Record the video

```bash
py python/ribbon_heart.py --export social
```

This renders the full 15-second loop without opening a window and saves it to `video/ribbon_heart.mp4`. The first frame takes 15 to 30 seconds, so give it a moment.

| Option | What it does |
| --- | --- |
| `--export social` | H.264 MP4 (yuv420p, CRF 18, fast start), plays everywhere and is ready to upload |
| `--export lossless` | Lossless H.264 RGB MP4 for editing, saved as `video/ribbon_heart_lossless.mp4` |
| `--scale 2` | Render at 4K (2160×3840). Any value from 0.2 to 4 works. The default is 1.333 (1440×2560). |

For example, a 4K social video:

```bash
py python/ribbon_heart.py --export social --scale 2
```

## How it works

1. **Trace the strokes.** Each ribbon starts as a list of points. The script turns it into a smooth, evenly spaced path, then fills it with thousands of tiny points across its width, plus thin strands that wander along it.
2. **Animate them.** For each moment in time it works out how much of each stroke has been drawn, how the ribbon twists and waves, and where the waves of light are.
3. **Add smoke.** Layered noise creates swirling smoke that gathers around the ribbons and drifts over time, with a soft glow inside the heart.
4. **Colour and glow.** Brightness is mapped onto a neon ramp from deep wine through hot pink to near white, and a bloom pass adds the glow.
5. **Turn it into letters.** The image is sampled cell by cell. Each cell gets a letter from the word for what's there (love, light or smoke), or an edge character that matches the shape, tinted with the colour underneath.
6. **Play or save.** Frames are rendered in parallel worker processes, then shown in the pygame window or written to MP4 with ffmpeg.

## Make it your own

All the settings are plain constants at the top of `python/ribbon_heart.py`. A few worth playing with:

| Setting | What it changes |
| --- | --- |
| `USERNAME` | The signature in the bottom-left corner |
| `WORDS` | The words each part is written in. Try your own, like a name. |
| `LIGHT_COLORS` | The neon colour ramp of the ribbons |
| `SMOKE_ROSE`, `SMOKE_WINE`, `SMOKE_CREST` | Smoke colours |
| `BACKGROUND` | Background colour |
| `CHAR_SIZE` | Letter size. Smaller means more letters and more detail. |
| `STROKES` | The ribbon paths, with their width, brightness and when each is drawn |
| `SPARKLES`, `SHARDS`, `FIBERS` | How many sparkles, shards and threads of light |
| `INTRO_SECONDS`, `LOOP_SECONDS`, `FPS` | Length and frame rate of the animation |

## Project structure

```
ribbon-heart/
├── python/
│   └── ribbon_heart.py   # the whole animation: ribbons, smoke, letters, preview, export
├── assets/               # images used in this README
├── video/                # exported videos are saved here (not committed)
├── requirements.txt
├── LICENSE
└── README.md
```

## Notes

- The messages the script prints in the terminal are in Turkish.
- Exported videos go to the `video/` folder next to `python/`, which `.gitignore` keeps out of the repository.

## License

Released under the [MIT License](LICENSE). You're free to use, change and share this project, including in your own work, as long as you keep the copyright notice.
