#!/usr/bin/env python3
"""Render the RID2Caltopo DroneScout Bridge animated field-setup video."""

from __future__ import annotations

import math
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


HERE = Path(__file__).resolve().parent
SRC = HERE.parent  # tutorials/src
ASSET_DIR = SRC / "_shared" / "assets"
BUILD_ROOT = Path(os.environ.get("TUTORIAL_BUILD_DIR", SRC.parent / "build"))
OUT = BUILD_ROOT / "dronescout-bridge-setup"  # rendered output; ignored by git
sys.path.insert(0, str(SRC / "_shared"))
import captions  # noqa: E402
import pacing  # noqa: E402
import speech  # noqa: E402
ASSETS = {
    "bridge": ASSET_DIR / "DronescoutBridge.jpg",
    "map": ASSET_DIR / "rid2caltopo-live-map.png",
}

W, H = 1280, 720
FPS = 30
NAVY = "#102437"
NAVY_2 = "#17384F"
CREAM = "#F5F0E8"
WHITE = "#FFFFFF"
ORANGE = "#F47B20"
AMBER = "#FFB547"
BLUE = "#2E91F7"
GREEN = "#4CC38A"
MUTED = "#AFC0CC"
INK = "#18232C"

def _first_existing(*candidates: str | None) -> str:
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    raise FileNotFoundError(
        "No usable font found; set TUTORIAL_FONT_REGULAR / TUTORIAL_FONT_BOLD. "
        "The published videos were rendered with macOS Arial."
    )


FONT_REG_PATH = _first_existing(
    os.environ.get("TUTORIAL_FONT_REGULAR"),
    "/System/Library/Fonts/Supplemental/Arial.ttf",  # macOS (used for the published videos)
    "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
)
FONT_BOLD_PATH = _first_existing(
    os.environ.get("TUTORIAL_FONT_BOLD"),
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_REG_PATH, size)


F_TITLE = font(58, True)
F_H1 = font(45, True)
F_H2 = font(31, True)
F_BODY = font(25)
F_BODY_B = font(25, True)
F_SMALL = font(18)
F_SMALL_B = font(18, True)
F_TINY = font(14, True)


@dataclass(frozen=True)
class Scene:
    slug: str
    title: str
    narration: str
    min_duration: float


SCENES = [
    Scene(
        "title",
        "DroneScout Bridge Setup",
        "This is a quick field guide to setting up a DroneScout Bridge with R I D Two Cal Topo. | It covers choosing a bridge, what to bring, setting it up, placing it, and checking that it works.",
        8.0,
    ),
    Scene(
        "purpose",
        "Why use the bridge?",
        "The bridge receives Remote I D broadcasts that a phone or tablet may not reliably receive on its own. | It then relays those observations over Bluetooth, so R I D Two Cal Topo can display and record the drone. | In short, the drone broadcasts, the bridge listens, and the R I D Two Cal Topo app on your tablet or phone shows the result.",
        18.0,
    ),
    Scene(
        "receivers",
        "Choose the right receiver",
        "Two bridges are available. | The D S one hundred receives Bluetooth and two point four gigahertz Wi-Fi Beacon and Wi-Fi N A N broadcasts, and suits most drones. | For the Skydio X ten, or any drone that broadcasts Remote I D over Wi-Fi N A N at five or five point eight gigahertz, you need the D S one ten. Only the D S one ten can receive those higher frequencies. || Some drones do not need a bridge at all. The next section covers D J I Enterprise drones.",
        32.0,
    ),
    Scene(
        "dji",
        "DJI Enterprise: no bridge needed",
        "Here is a case where you do not need a bridge. || D J I Enterprise drones are flown with the D J I Pilot Two app on the remote controller. | When Pilot Two streams video to R I D Two Cal Topo using R T M P, it also embeds the drone's position and camera information in that stream, interleaved with the video frames. || R I D Two Cal Topo reads the position from the video stream, so a bridge is not required for these drones. | You still enter the R I D Two Cal Topo R T M P address in Pilot Two, with the drone designator at the end. The stream tutorial shows how. || R I D Two Cal Topo uses the position from the stream while fresh samples keep arriving. | If the stream does not provide a usable position, it falls back to Remote I D, which may need a bridge.",
        40.0,
    ),
    Scene(
        "kit",
        "What to bring",
        "Before you leave for the field, gather your equipment. | For a typical field deployment, bring a D S one hundred or D S one ten bridge and antenna, a U S B C cable, a charged battery bank, a phone or tablet running R I D Two Cal Topo, and a known Remote I D drone for the preflight check.",
        18.0,
    ),
    Scene(
        "configure",
        "One-time preparation",
        "This step happens on the bridge itself, not in R I D Two Cal Topo, and you only need to do it once before field use. | Power the bridge, then use a phone or laptop to join the bridge's configuration Wi-Fi network and open its configuration page in a web browser. || Check for current firmware, and confirm wireless relay mode. | Our R I D Two Cal Topo field profile uses W L A N reception, balanced scanning, U S channels one through eleven, inserted Self I D, and relay ping on. | Relay ping lets R I D Two Cal Topo confirm that the bridge is powered before flight. || Save the settings and return the bridge to normal operation. | These settings are shown on a D S one hundred. For a D S one ten, check its own configuration page for the matching options.",
        30.0,
    ),
    Scene(
        "deploy",
        "Follow the pilot's radio path",
        "Next, think about where to put the bridge. || Line of sight matters more than a mast. | Part one oh seven pilots normally keep the drone in visual line of sight, so placing the bridge near the controller is usually enough. | In authorized beyond visual line of sight operations, the controller still needs a reliable command and telemetry path, even when the drone may operate up to a mile away. | Use a mast or tripod only when a little elevation helps clear a local obstruction.",
        31.0,
    ),
    Scene(
        "pairing",
        "No Bluetooth pairing",
        "Now connect the bridge to your device. || Do not pair the bridge in the tablet's Bluetooth settings. | Just power the bridge and open R I D Two Cal Topo. | In wireless relay mode, the bridge automatically rebroadcasts observations in a format the app can receive. | Keep the device that runs R I D Two Cal Topo within about ten meters of its bridge.",
        17.0,
    ),
    Scene(
        "verify",
        "Verify before flight operations",
        "Now test the setup in the field. | Launch a known Remote I D drone safely. | The bridge light should flash when it detects a drone. || Then, in R I D Two Cal Topo on your tablet or phone, open the main menu and choose the reception panel. | Confirm that Remote I D monitoring is active, that the drone appears, and that the bridge R S S I signal meter shows reception. | Also confirm that the drone's position and timestamp keep updating. | When the team is connected to a map, confirm that the track reaches the incident map.",
        30.0,
    ),
    Scene(
        "zones",
        "Mountain terrain needs multiple stations",
        "A taller mast cannot see through a mountain ridge. | For rough or mountainous terrain, deploy multiple R Two C stations, where each station has a bridge and the R I D Two Cal Topo app. | Network the stations through R Two C Tracker so observations can be coordinated across the incident. | Place each station where it has a useful radio view of its assigned flight area.",
        28.0,
    ),
    Scene(
        "checklist",
        "Review Checklist:",
        "Before operations begin, review this checklist. | Confirm power, that the antenna is vertical, useful line of sight, scanner status, and live drone updates. | In R I D Two Cal Topo, verify the bridge R S S I. | Then confirm tracker or map publishing. || R I D Two Cal Topo supports situational awareness, but always visually verify that a received track corresponds to the drone in the field.",
        20.0,
    ),
]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease(v: float) -> float:
    v = clamp(v)
    return v * v * (3 - 2 * v)


def fade_value(t: float, duration: float) -> float:
    return min(ease(t / 0.7), ease((duration - t) / 0.7))


def alpha_color(hex_color: str, alpha: int) -> tuple[int, int, int, int]:
    value = hex_color.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def round_rect(draw: ImageDraw.ImageDraw, box, radius: int, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def fit_cover(image: Image.Image, size=(W, H), zoom: float = 1.0, pan=(0.5, 0.5)) -> Image.Image:
    iw, ih = image.size
    sw, sh = size
    scale = max(sw / iw, sh / ih) * zoom
    nw, nh = int(iw * scale), int(ih * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    max_x, max_y = max(0, nw - sw), max(0, nh - sh)
    left = int(max_x * clamp(pan[0]))
    top = int(max_y * clamp(pan[1]))
    return resized.crop((left, top, left + sw, top + sh))


def draw_wrapped(draw, text, xy, max_width, fnt, fill, spacing=8, anchor=None):
    words = text.split()
    lines, line = [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    x, y = xy
    for idx, value in enumerate(lines):
        draw.text((x, y), value, font=fnt, fill=fill, anchor=anchor)
        y += fnt.size + spacing
    return y


def add_header(draw: ImageDraw.ImageDraw, scene_index: int, title: str, dark=True):
    color = WHITE if dark else INK
    draw.text((60, 35), "RID2Caltopo  •  FIELD GUIDE", font=F_SMALL_B, fill=ORANGE)
    draw.text((60, 75), title, font=F_H1, fill=color)
    total = len(SCENES)
    draw.text((1218, 44), f"{scene_index + 1:02d} / {total:02d}", font=F_SMALL_B,
              fill=MUTED if dark else NAVY_2, anchor="ra")


def add_progress(draw: ImageDraw.ImageDraw, scene_index: int, scene_progress: float, dark=True):
    x0, x1, y = 60, 1220, 686
    draw.rounded_rectangle((x0, y, x1, y + 5), 3, fill="#345064" if dark else "#D9D3C8")
    total_progress = (scene_index + scene_progress) / len(SCENES)
    draw.rounded_rectangle((x0, y, x0 + (x1 - x0) * total_progress, y + 5), 3, fill=ORANGE)


def draw_radio(draw, center, phase, color=ORANGE, max_radius=90):
    cx, cy = center
    for i in range(3):
        p = (phase + i / 3) % 1.0
        radius = 18 + p * max_radius
        a = int(210 * (1 - p))
        draw.arc((cx - radius, cy - radius, cx + radius, cy + radius), 210, 330,
                 fill=alpha_color(color, a), width=5)
        draw.arc((cx - radius, cy - radius, cx + radius, cy + radius), 30, 150,
                 fill=alpha_color(color, a), width=5)


def draw_drone(draw, center, scale=1.0, color=WHITE):
    cx, cy = center
    s = scale
    draw.ellipse((cx - 16*s, cy - 10*s, cx + 16*s, cy + 10*s), fill=color)
    for dx, dy in [(-40, -22), (40, -22), (-40, 22), (40, 22)]:
        draw.line((cx, cy, cx + dx*s, cy + dy*s), fill=color, width=max(2, int(5*s)))
        draw.ellipse((cx + (dx-13)*s, cy + (dy-5)*s, cx + (dx+13)*s, cy + (dy+5)*s), outline=color,
                     width=max(2, int(4*s)))


def draw_bridge(draw, center, scale=1.0, color=WHITE):
    cx, cy = center
    s = scale
    draw.line((cx, cy - 60*s, cx, cy + 65*s), fill=color, width=max(3, int(8*s)))
    draw.line((cx - 55*s, cy + 65*s, cx + 55*s, cy + 65*s), fill=color, width=max(3, int(8*s)))
    draw.rounded_rectangle((cx - 14*s, cy - 65*s, cx + 14*s, cy - 8*s), radius=int(6*s), fill=ORANGE)
    draw.line((cx, cy - 65*s, cx, cy - 105*s), fill=color, width=max(2, int(5*s)))


def draw_tablet(draw, box, color=WHITE, screen=NAVY_2):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=22, fill=color)
    draw.rounded_rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), radius=14, fill=screen)
    draw.ellipse((x1 - 9, (y0 + y1) / 2 - 3, x1 - 3, (y0 + y1) / 2 + 3), fill=MUTED)


def base_frame(color=NAVY) -> Image.Image:
    return Image.new("RGBA", (W, H), color)


def scene_title(t, duration, photo):
    pan = (0.50, 0.18 + 0.08 * clamp(t / duration))
    bg = fit_cover(photo, zoom=1.02 + 0.035 * clamp(t / duration), pan=pan).convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (8, 27, 41, 125))
    bg.alpha_composite(overlay)
    d = ImageDraw.Draw(bg, "RGBA")
    rise = 30 * (1 - ease(t / 1.2))
    d.rounded_rectangle((58, 382 + rise, 790, 612 + rise), 24, fill=(10, 31, 47, 215))
    d.text((92, 414 + rise), "FIELD SETUP", font=F_SMALL_B, fill=ORANGE)
    d.text((92, 454 + rise), "DroneScout Bridge", font=F_TITLE, fill=WHITE)
    d.text((92, 526 + rise), "with RID2Caltopo", font=F_H2, fill=CREAM)
    d.text((92, 577 + rise), "POWER  •  PLACE  •  VERIFY", font=F_SMALL_B, fill=MUTED)
    return bg


def scene_purpose(t, duration, _photo):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 1, "Why use the bridge?")
    y = 360
    positions = [(170, y), (640, y), (1080, y)]
    draw_drone(d, positions[0], 1.1, WHITE)
    draw_bridge(d, positions[1], 1.15, WHITE)
    draw_tablet(d, (1000, 260, 1160, 470), WHITE, "#E9E3D8")
    d.line((220, y, 570, y), fill="#42647A", width=4)
    d.line((710, y, 1000, y), fill="#42647A", width=4)
    p = (t * 0.58) % 1
    for start, end in [(220, 570), (710, 1000)]:
        x = start + (end - start) * p
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=ORANGE)
    draw_radio(d, (170, y), (t * .4) % 1, ORANGE, 80)
    draw_radio(d, (640, y), (t * .4 + .45) % 1, BLUE, 75)
    labels = [(170, 515, "DRONE", "Remote ID broadcast"), (640, 515, "BRIDGE", "Receives and relays"),
              (1080, 515, "RID2CALTOPO", "Displays and records")]
    for x, yy, label, sub in labels:
        d.text((x, yy), label, font=F_SMALL_B, fill=ORANGE, anchor="ma")
        d.text((x, yy + 30), sub, font=F_SMALL, fill=CREAM, anchor="ma")
    add_progress(d, 1, t / duration)
    return im


def scene_receivers(t, duration, _photo):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 2, "Choose the right receiver")
    cards = [
        (60, "DS100", "MOST DRONES", ["Bluetooth", "2.4 GHz Wi-Fi Beacon", "2.4 GHz Wi-Fi NAN"], False),
        (665, "DS110", "SKYDIO X10 AND OTHER 5 / 5.8 GHZ NAN", ["Triple band", "Required for 5 and 5.8 GHz", "Wi-Fi NAN"], True),
    ]
    for idx, (x, name, tag, lines, strong) in enumerate(cards):
        local = ease((t - idx * .35) / .8)
        y = 150 + int(24 * (1 - local))
        round_rect(d, (x, y, x + 555, y + 330), 22, NAVY_2, ORANGE if strong else "#35546B", 4 if strong else 2)
        d.text((x + 32, y + 28), name, font=F_TITLE, fill=WHITE)
        d.text((x + 32, y + 104), tag, font=F_SMALL_B, fill=ORANGE)
        for k, line in enumerate(lines):
            yy = y + 160 + k * 52
            d.ellipse((x + 32, yy, x + 62, yy + 30), fill=GREEN)
            d.line((x + 40, yy + 15, x + 46, yy + 22, x + 55, yy + 8), fill=WHITE, width=3)
            d.text((x + 82, yy + 15), line, font=F_BODY_B, fill=WHITE, anchor="lm")
    round_rect(d, (60, 510, 1220, 650), 22, WHITE)
    d.text((95, 538), "SOME DRONES NEED NO BRIDGE", font=F_SMALL_B, fill=ORANGE)
    draw_wrapped(d, "Next: DJI Enterprise drones flown with the DJI Pilot 2 app.",
                 (95, 572), 1090, F_BODY_B, INK, 4)
    add_progress(d, 2, t / duration)
    return im


def _arrow(d, x0, x1, y, color=ORANGE, width=4):
    d.line((x0, y, x1 - 8, y), fill=color, width=width)
    d.polygon([(x1, y), (x1 - 16, y - 9), (x1 - 16, y + 9)], fill=color)


def scene_dji(t, duration, _photo):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 3, "DJI Enterprise: no bridge needed")
    show = lambda frac: ease((t - frac * duration) / .8)
    # 1. drone
    a = show(0.005)
    draw_drone(d, (150, 285), 1.5, alpha_color(WHITE, int(255 * a)))
    d.text((150, 380), "DJI Enterprise", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((150, 404), "drone", font=F_SMALL_B, fill=WHITE, anchor="mm")
    # 2. remote controller running Pilot 2
    a = show(0.07)
    if a > 0.05:
        _arrow(d, 235, 320, 285)
        round_rect(d, (335, 225, 535, 345), 18, NAVY_2, "#35546B", 3)
        round_rect(d, (355, 243, 515, 308), 8, NAVY, ORANGE, 2)
        d.text((435, 275), "DJI Pilot 2", font=F_SMALL_B, fill=WHITE, anchor="mm")
        d.ellipse((365, 318, 389, 336), fill=MUTED)
        d.ellipse((481, 318, 505, 336), fill=MUTED)
        d.text((435, 380), "Remote controller", font=F_SMALL_B, fill=WHITE, anchor="mm")
        d.text((435, 404), "running DJI Pilot 2", font=F_SMALL_B, fill=WHITE, anchor="mm")
    # 3. RTMP stream with telemetry interleaved with the video frames
    a = show(0.19)
    if a > 0.05:
        _arrow(d, 545, 575, 285)
        round_rect(d, (580, 240, 900, 330), 14, NAVY_2, ORANGE, 3)
        shift = (t * 70) % 56
        for k in range(-1, 7):
            x = 590 + k * 56 + shift
            if x < 588 or x > 880:
                continue
            round_rect(d, (x, 262, x + 34, 296), 5, None, WHITE, 2)
            if x + 44 < 894:
                d.rectangle((x + 42, 274, x + 50, 284), fill=ORANGE)
        d.text((740, 222), "RTMP", font=F_SMALL_B, fill=ORANGE, anchor="mm")
        d.text((740, 380), "RTMP video stream", font=F_SMALL_B, fill=WHITE, anchor="mm")
        d.text((740, 404), "Telemetry interleaved", font=F_SMALL, fill=MUTED, anchor="mm")
        d.text((740, 426), "with the video frames", font=F_SMALL, fill=MUTED, anchor="mm")
        round_rect(d, (600, 305, 615, 320), 3, None, WHITE, 2)
        d.text((624, 313), "video frame", font=F_TINY, fill=MUTED, anchor="lm")
        d.rectangle((728, 308, 736, 318), fill=ORANGE)
        d.text((744, 313), "telemetry", font=F_TINY, fill=MUTED, anchor="lm")
    # 4. RID2Caltopo device
    a = show(0.40)
    if a > 0.05:
        _arrow(d, 905, 960, 285)
        draw_tablet(d, (975, 215, 1175, 355))
        d.text((1075, 285), "RID2Caltopo", font=F_SMALL_B, fill=WHITE, anchor="mm")
        d.text((1075, 380), "RID2Caltopo device", font=F_SMALL_B, fill=WHITE, anchor="mm")
        d.text((1075, 404), "reads the position", font=F_SMALL, fill=MUTED, anchor="mm")
        d.text((1075, 426), "from the stream", font=F_SMALL, fill=MUTED, anchor="mm")
    # summary
    round_rect(d, (60, 470, 1220, 655), 22, WHITE)
    lines = [
        "Pilot 2 embeds position and camera data in the video stream",
        "RID2Caltopo reads the drone's position from the stream",
        "No bridge is needed for these drones",
    ]
    for k, line in enumerate(lines):
        yy = 492 + k * 46
        if ease((t - (0.20, 0.43, 0.53)[k] * duration) / .7) > .3:
            d.ellipse((95, yy, 125, yy + 30), fill=GREEN)
            d.line((103, yy + 15, 109, yy + 22, 118, yy + 8), fill=WHITE, width=3)
            d.text((142, yy + 15), line, font=F_BODY_B, fill=INK, anchor="lm")
    d.text((95, 632), "The drone designator still goes at the end of the RTMP address.", font=F_SMALL, fill="#61737F", anchor="lm")
    add_progress(d, 3, t / duration)
    return im


def scene_kit(t, duration, _photo):
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 4, "What to bring", dark=False)
    items = [
        ("DS100 or DS110 + antenna", "BRIDGE"), ("USB-C cable", "POWER"),
        ("Charged battery bank", "POWER"), ("RID2Caltopo device", "APP"),
        ("Known RID drone", "TEST"),
    ]
    for i, (label, tag) in enumerate(items):
        col = i % 3
        row = i // 3
        x = 65 + col * 405
        y = 180 + row * 210
        local = ease((t - i * .18) / .8)
        y += int(25 * (1 - local))
        round_rect(d, (x, y, x + 365, y + 165), 22, WHITE, "#DED6CA", 2)
        d.ellipse((x + 25, y + 26, x + 93, y + 94), fill=NAVY)
        d.text((x + 59, y + 60), f"{i + 1}", font=F_H2, fill=ORANGE, anchor="mm")
        d.text((x + 116, y + 37), tag, font=F_TINY, fill=ORANGE)
        draw_wrapped(d, label, (x + 116, y + 68), 220, F_BODY_B, INK, 5)
    add_progress(d, 4, t / duration, dark=False)
    return im


def scene_configure(t, duration, _photo):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 5, "One-time preparation")
    round_rect(d, (55, 155, 735, 635), 22, WHITE)
    d.rectangle((55, 155, 735, 210), fill="#EDE8DF")
    d.ellipse((78, 176, 94, 192), fill="#F16D64")
    d.ellipse((103, 176, 119, 192), fill="#F6BD4F")
    d.ellipse((128, 176, 144, 192), fill="#58C36A")
    d.text((395, 182), "192.168.50.1", font=F_SMALL, fill=INK, anchor="mm")
    d.text((85, 235), "DroneScout Bridge", font=F_H2, fill=NAVY)
    d.text((85, 275), "Recommended RID2Caltopo field profile", font=F_SMALL, fill="#5C6972")
    settings = [
        ("Mode", "Wireless relay"), ("Reception", "WLAN"), ("Scanning", "Balanced"),
        ("US channels", "1–11"), ("Insert Self ID", "On"), ("Relay ping", "On"),
    ]
    for i, (key, value) in enumerate(settings):
        yy = 320 + i * 47
        if yy > 590:
            break
        d.text((88, yy), key, font=F_SMALL_B, fill=INK)
        d.text((690, yy), value, font=F_SMALL_B, fill=GREEN if value in ("On", "Wireless relay", "Balanced") else NAVY_2, anchor="ra")
        d.line((85, yy + 31, 700, yy + 31), fill="#E3DDD3", width=1)
    round_rect(d, (790, 182, 1215, 565), 22, NAVY_2, "#35546B", 2)
    steps = ["Power the bridge", "Press CONFIG", "Join DroneScout_Bridge Wi-Fi",
             "Open 192.168.50.1", "Save and exit configuration"]
    for i, value in enumerate(steps):
        yy = 220 + i * 64
        revealed = ease((t - .5 - i * .35) / .6)
        color = GREEN if revealed > .5 else "#5B7181"
        d.ellipse((820, yy, 850, yy + 30), fill=color)
        if revealed > .5:
            d.line((828, yy + 15, 836, yy + 23, 843, yy + 8), fill=WHITE, width=3)
        d.text((870, yy + 15), value, font=F_SMALL_B, fill=WHITE, anchor="lm")
    d.text((1002, 603), "Shown on a DS100; check the DS110 page", font=F_SMALL, fill=MUTED, anchor="mm")
    add_progress(d, 5, t / duration)
    return im


def scene_deploy(t, duration, _photo):
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 6, "Follow the pilot's radio path", dark=False)

    # Operating-area panel: bridge sits beside the controller and shares its clear radio path.
    round_rect(d, (55, 150, 1225, 520), 24, WHITE, "#DDD5CA", 2)
    d.text((85, 178), "MOST OPERATIONS", font=F_TINY, fill=ORANGE)
    # Low rolling terrain.
    terrain = [(55, 470), (160, 452), (260, 466), (390, 430), (520, 446),
               (660, 420), (790, 448), (930, 425), (1070, 452), (1225, 435), (1225, 520), (55, 520)]
    d.polygon(terrain, fill="#D8D1C4")
    # Pilot/controller and nearby bridge.
    d.ellipse((155, 300, 200, 345), fill=NAVY)
    d.line((178, 344, 178, 430), fill=NAVY, width=10)
    d.line((178, 370, 140, 405), fill=NAVY, width=7)
    d.line((178, 370, 220, 395), fill=NAVY, width=7)
    round_rect(d, (205, 372, 270, 415), 8, NAVY_2)
    draw_bridge(d, (325, 390), .52, NAVY)
    draw_drone(d, (1050, 248), .82, NAVY)
    # Shared clear path with animated traffic.
    d.line((265, 360, 1000, 260), fill=ORANGE, width=5)
    p = (t * .17) % 1
    px = 265 + (1000 - 265) * p
    py = 360 + (260 - 360) * p
    d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=ORANGE, outline=WHITE, width=2)
    d.text((170, 460), "PILOT + CONTROLLER", font=F_TINY, fill=NAVY, anchor="ma")
    d.text((325, 460), "BRIDGE NEARBY", font=F_TINY, fill=NAVY, anchor="ma")
    d.text((1035, 190), "DRONE", font=F_TINY, fill=NAVY, anchor="ma")

    # Bottom guidance cards.
    cards = [
        (55, "VLOS", "Bridge near the controller is usually enough"),
        (450, "AUTHORIZED BVLOS", "Preserve command and telemetry line of sight"),
        (845, "MAST / TRIPOD", "Optional help for a local obstruction"),
    ]
    for x, label, copy in cards:
        round_rect(d, (x, 545, x + 360, 650), 18, NAVY)
        d.text((x + 20, 566), label, font=F_TINY, fill=ORANGE)
        draw_wrapped(d, copy, (x + 20, 594), 320, F_SMALL_B, WHITE, 3)
    add_progress(d, 6, t / duration, dark=False)
    return im


def scene_pairing(t, duration, _photo):
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 7, "No Bluetooth pairing", dark=False)
    cx, cy = 310, 385
    d.ellipse((cx - 132, cy - 132, cx + 132, cy + 132), fill=WHITE, outline="#DDD5CA", width=3)
    d.text((cx, cy - 15), "Bluetooth", font=F_H2, fill=NAVY, anchor="mm")
    d.text((cx, cy + 30), "settings", font=F_BODY, fill=NAVY_2, anchor="mm")
    d.line((cx - 105, cy - 105, cx + 105, cy + 105), fill="#D84D4D", width=14)
    d.line((cx + 105, cy - 105, cx - 105, cy + 105), fill="#D84D4D", width=14)
    draw_bridge(d, (710, 390), 1.05, NAVY)
    draw_tablet(d, (960, 275, 1150, 520), NAVY, WHITE)
    draw_radio(d, (730, 365), (t * .45) % 1, BLUE, 100)
    d.line((795, 390, 955, 390), fill="#B5C7D3", width=3)
    moving_x = 795 + 160 * ((t * .55) % 1)
    d.ellipse((moving_x - 8, 382, moving_x + 8, 398), fill=ORANGE)
    d.text((830, 563), "POWER ON", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    d.text((1060, 563), "OPEN RID2CALTOPO", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    d.text((800, 623), "The bridge relays automatically.", font=F_H2, fill=INK, anchor="ma")
    add_progress(d, 7, t / duration, dark=False)
    return im


def draw_flight_track(d, t, path=None):
    """Flight path on the map, as RID2Caltopo draws it: each update adds a vertex, the line grows
    along the path, and the live position dot leads it. Shared by the bridge and team tutorials."""
    path = path or [(225, 475), (280, 438), (338, 454), (397, 396), (455, 420), (518, 350), (575, 382)]
    cycle = (t * .17) % 1.0
    scaled = cycle * (len(path) - 1)
    segment = min(len(path) - 2, int(scaled))
    local = scaled - segment
    completed = path[: segment + 1]
    tx = path[segment][0] + (path[segment + 1][0] - path[segment][0]) * local
    ty = path[segment][1] + (path[segment + 1][1] - path[segment][1]) * local
    line_points = completed + [(tx, ty)]
    if len(line_points) > 1:
        d.line(line_points, fill=ORANGE, width=7, joint="curve")
    for vx, vy in completed:
        d.ellipse((vx - 7, vy - 7, vx + 7, vy + 7), fill=WHITE, outline=ORANGE, width=4)
    d.ellipse((tx - 14, ty - 14, tx + 14, ty + 14), fill=ORANGE, outline=WHITE, width=3)


def scene_verify(t, duration, map_image):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 8, "Verify before flight operations")
    # Tablet with a real RID2Caltopo map capture.
    tablet_box = (65, 150, 690, 648)
    draw_tablet(d, tablet_box, WHITE, WHITE)
    crop = fit_cover(map_image, (593, 466), zoom=1.0, pan=(.5, .42))
    crop = crop.resize((593, 466), Image.Resampling.LANCZOS)
    im.alpha_composite(crop.convert("RGBA"), (81, 166))
    d = ImageDraw.Draw(im, "RGBA")
    draw_flight_track(d, t)
    checks = ["Monitoring active", "Drone appears", "Position and time update", "Incident map receives track"]
    for i, label in enumerate(checks):
        yy = 220 + i * 86
        show = ease((t - .6 - i * .5) / .8)
        fill = GREEN if show > .5 else "#436075"
        d.ellipse((770, yy, 814, yy + 44), fill=fill)
        if show > .5:
            d.line((782, yy + 23, 792, yy + 33, 804, yy + 12), fill=WHITE, width=4)
        d.text((840, yy + 22), label, font=F_BODY_B, fill=WHITE, anchor="lm")
    d.text((790, 560), "Main menu  >  Aircraft and Reception", font=F_SMALL_B, fill=ORANGE)
    d.text((790, 598), "Bridge light flashes when a drone is detected", font=F_SMALL, fill=MUTED)
    add_progress(d, 8, t / duration)
    return im


def scene_zones(t, duration, _photo):
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 9, "Mountain terrain needs multiple stations", dark=False)
    # Terrain contour lines.
    for j in range(7):
        pts = []
        for x in range(0, W + 1, 30):
            y = 170 + j * 65 + 18 * math.sin(x / 120 + j * .7)
            pts.append((x, y))
        d.line(pts, fill="#DDD7CD", width=2)
    zones = [(245, 400, "R2C STATION A"), (1035, 400, "R2C STATION B")]
    for idx, (cx, cy, label) in enumerate(zones):
        pulse = .5 + .5 * math.sin(t * 2.2 + idx)
        r = 125 + 14 * pulse
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=alpha_color(BLUE, 20), outline=alpha_color(BLUE, 110), width=4)
        draw_bridge(d, (cx, cy - 20), .75, NAVY)
        draw_tablet(d, (cx + 75, cy + 45, cx + 145, cy + 135), NAVY, WHITE)
        d.text((cx, 565), label, font=F_SMALL_B, fill=NAVY, anchor="ma")
        d.text((cx, 594), "Bridge + RID2Caltopo", font=F_SMALL, fill=NAVY_2, anchor="ma")
    # Mountain ridge blocks a single receiver, while tracker networking spans the incident.
    d.polygon([(425, 515), (570, 250), (675, 420), (760, 285), (875, 515)], fill="#B9B1A4")
    d.polygon([(520, 342), (570, 250), (615, 325)], fill=WHITE)
    d.polygon([(720, 345), (760, 285), (805, 350)], fill=WHITE)
    d.arc((240, 140, 1040, 520), 205, 335, fill=BLUE, width=5)
    for offset in (0.0, .33, .66):
        p = (t * .12 + offset) % 1
        angle = math.radians(205 + 130 * p)
        cx, cy, rx, ry = 640, 330, 400, 190
        px, py = cx + rx * math.cos(angle), cy + ry * math.sin(angle)
        d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=BLUE)
    round_rect(d, (500, 146, 780, 210), 16, NAVY)
    d.text((640, 178), "NETWORKED BY r2c-tracker", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((640, 634), "A mast cannot see through a ridge — position stations around the terrain", font=F_BODY_B, fill=INK, anchor="ma")
    add_progress(d, 9, t / duration, dark=False)
    return im


def scene_checklist(t, duration, _photo):
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 10, "Review Checklist:")
    items = ["Bridge powered", "Antenna vertical", "Useful line of sight", "Drone updates live", "Verify Bridge RSSI", "Tracker / map verified"]
    for i, label in enumerate(items):
        x = 95 + (i % 3) * 390
        y = 170 + (i // 3) * 145
        reveal = ease((t - .3 - i * .35) / .65)
        round_rect(d, (x, y, x + 345, y + 110), 18, NAVY_2, "#35546B", 2)
        d.ellipse((x + 25, y + 29, x + 77, y + 81), fill=GREEN if reveal > .5 else "#4A6375")
        if reveal > .5:
            d.line((x + 38, y + 56, x + 49, y + 67, x + 66, y + 43), fill=WHITE, width=4)
        draw_wrapped(d, label, (x + 95, y + 31), 220, F_SMALL_B, WHITE, 3)
    round_rect(d, (95, 493, 1185, 635), 20, (244, 123, 32, 35), ORANGE, 2)
    d.text((130, 528), "FIELD SAFETY", font=F_SMALL_B, fill=ORANGE)
    draw_wrapped(d, "Always visually verify that a received track corresponds to the drone in the field.",
                 (130, 566), 985, F_BODY_B, WHITE, 5)
    add_progress(d, 10, t / duration)
    return im


RENDERERS = [scene_title, scene_purpose, scene_receivers, scene_dji, scene_kit, scene_configure, scene_deploy,
             scene_pairing, scene_verify, scene_zones, scene_checklist]


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def duration_of(path: Path) -> float:
    value = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    for line in value.splitlines():
        if line and line != "N/A":
            return float(line)
    # AIFF files from macOS `say` may expose only sample count and sample rate.
    details = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=duration_ts,time_base",
        "-of", "default=noprint_wrappers=1", str(path)
    ], text=True)
    fields = dict(line.split("=", 1) for line in details.splitlines() if "=" in line)
    duration_ts = float(fields["duration_ts"])
    num, den = (float(part) for part in fields["time_base"].split("/"))
    return duration_ts * num / den


# Narration starts this long after the scene starts (the adelay in render_scene).
NARRATION_DELAY = pacing.NARRATION_DELAY
RATE = pacing.RATE_AUGUST
ADELAY_MS = int(round(NARRATION_DELAY * 1000))


def ensure_narration(scene, audio_path: Path, rate: int | None = None) -> list[tuple[float, float, str]]:
    """Synthesize the scene narration sentence by sentence (pauses from pacing.py).

    Returns [(start, end, sentence)] in seconds from the start of the audio; cached on disk
    and re-synthesized only when the text, rate or pause settings change.
    """
    return speech.synthesize(scene.narration, audio_path, rate or RATE)


def scene_length(scene, audio_seconds: float) -> float:
    """Scene length follows the audio: start delay + narration + a hold before the next scene.

    The scene's min_duration (its animation time) can extend the hold by at most
    pacing.MAX_EXTRA_HOLD seconds, so a short narration never leaves long dead air.
    """
    natural = NARRATION_DELAY + audio_seconds + pacing.SCENE_TAIL
    return max(natural, min(scene.min_duration, natural + pacing.MAX_EXTRA_HOLD))


def render_scene(index: int, scene: Scene, duration: float, audio: Path,
                 bridge_photo: Image.Image, map_image: Image.Image, output: Path, k: float = 1.0) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay={ADELAY_MS}|{ADELAY_MS},apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},afade=t=out:st={max(0,duration-.45):.3f}:d=0.45[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-t", f"{duration:.3f}", str(output)
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    frames = int(math.ceil(duration * FPS))
    renderer = RENDERERS[index]
    asset = map_image if scene.slug == "verify" else bridge_photo
    assert proc.stdin is not None
    for n in range(frames):
        t = n / FPS
        frame = renderer(t * k, duration * k, asset)
        opacity = fade_value(t, duration)
        if opacity < 1:
            black = Image.new("RGBA", (W, H), NAVY)
            frame = Image.blend(black, frame, opacity)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed while rendering {scene.slug}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    narration_dir = OUT / "narration"
    scenes_dir = OUT / "scenes"
    narration_dir.mkdir(exist_ok=True)
    scenes_dir.mkdir(exist_ok=True)

    bridge_photo = Image.open(ASSETS["bridge"]).convert("RGB")
    map_image = Image.open(ASSETS["map"]).convert("RGB")

    scene_files = []
    cues = []
    offset = 0.0
    for index, scene in enumerate(SCENES):
        audio = narration_dir / f"{index:02d}_{scene.slug}.aiff"
        output = scenes_dir / f"{index:02d}_{scene.slug}.mp4"
        print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        timings = ensure_narration(scene, audio)
        audio_seconds = duration_of(audio)
        duration = scene_length(scene, audio_seconds)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, bridge_photo, map_image, output, k=pacing.animation_scale(scene.min_duration, timings, RATE, duration))
        scene_files.append(output)
        cues += captions.timed_cues(offset + NARRATION_DELAY, timings)
        offset += duration

    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in scene_files))
    final = OUT / "dronescout-bridge-setup.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final)
    ])
    captions.write_vtt(OUT / "dronescout-bridge-setup.vtt", cues)
    captions.write_transcript(OUT / "dronescout-bridge-setup.transcript.txt", [sc.narration for sc in SCENES])
    scene_title(2.0, SCENES[0].min_duration, bridge_photo).convert("RGB").save(
        OUT / "dronescout-bridge-setup-poster.jpg", quality=88)
    print(final)
    print(f"Total {offset:.1f}s")


if __name__ == "__main__":
    main()
