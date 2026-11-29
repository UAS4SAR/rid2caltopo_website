#!/usr/bin/env python3
"""Render the RID2Caltopo animated Mutual Aid package tutorial."""

from __future__ import annotations

import math
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SRC = HERE.parent  # tutorials/src
ASSET_DIR = SRC / "_shared" / "assets"
BUILD_ROOT = Path(os.environ.get("TUTORIAL_BUILD_DIR", SRC.parent / "build"))
OUT = BUILD_ROOT / "prepare-mutual-aid-package"  # rendered output; ignored by git
sys.path.insert(0, str(SRC / "dronescout-bridge-setup"))

from render_video import (  # noqa: E402
    AMBER,
    BLUE,
    CREAM,
    F_BODY,
    F_BODY_B,
    F_H1,
    F_H2,
    F_SMALL,
    F_SMALL_B,
    F_TINY,
    F_TITLE,
    GREEN,
    INK,
    MUTED,
    NAVY,
    NAVY_2,
    ORANGE,
    WHITE,
    W,
    H,
    FPS,
    base_frame,
    clamp,
    draw_tablet,
    draw_wrapped,
    duration_of,
    ease,
    scene_cue_window,
    fade_value,
    fit_cover,
    round_rect,
    run,
)

sys.path.insert(0, str(SRC / "_shared"))
import captions  # noqa: E402


@dataclass(frozen=True)
class Scene:
    slug: str
    title: str
    narration: str
    min_duration: float


SCENES = [
    Scene(
        "title",
        "Prepare a Mutual Aid Package",
        "This field guide shows how to prepare and export a Mutual Aid package with R I D Two Cal Topo. Prepare it the night before, or the morning before Mutual Aid teams arrive, so the map cache is ready and package generation is as fast as possible. Distribute the finished package peer to peer over local wireless, or on a U S B C storage device, to keep Starlink and cellular traffic to a minimum.",
        25.0,
    ),
    Scene(
        "purpose",
        "What the package provides",
        "A Mutual Aid package gives an assisting team the incident configuration and already-downloaded operational map data it needs in the field. A Digital Elevation Model, or D E M, provides ground elevation data that R I D Two Cal Topo uses to estimate and display a drone's Above Ground Level, or A G L, altitude. Preparing early moves the large map download out of the arrival window, leaving only quick local package generation and transfer. Use an authorized Mutual Aid account, limit it to the search area, and set an expiration at the end of the next operational period.",
        21.0,
    ),
    Scene(
        "teams",
        "Designate the Mutual Aid folder",
        "Begin in the Cal Topo Teams administration page. Under the Teams hierarchy, create or select the folder your organization uses for Mutual Aid incidents. Record the Team I D and the credential assigned to that folder. Use an agency-controlled demonstration account when training, and never expose the credential secret in a tutorial or screenshot.",
        27.0,
    ),
    Scene(
        "credentials",
        "Configure RID2Caltopo",
        "In R I D Two Cal Topo Settings, open the Mutual Aid Account section. Enter the Team I D, credential I D, credential secret, domain and port, source organization label, and target folder hint. Save the Mutual Aid account. The source label should clearly identify the organization providing the package.",
        27.0,
    ),
    Scene(
        "bookmark",
        "Bookmark and open the incident",
        "In Cal Topo, bookmark the incident map inside the designated Mutual Aid folder. Then, in R I D Two Cal Topo, choose that Mutual Aid account and open the bookmarked incident. Confirm the incident title and map I D before preparing offline data.",
        22.0,
    ),
    Scene(
        "frame",
        "Frame the operational area",
        "Open the real-time view, then select Map Pane. Pan and zoom until the complete search-area perimeter is visible with a small working margin. The current Map Pane viewport can become the package boundary, so exclude distant areas that the assisting team will not need.",
        23.0,
    ),
    Scene(
        "layers",
        "Choose the map layers",
        "Open the Map Pane Settings menu and select Layer. Choose the desired base map, then turn contours on or off for the mission. Return to Settings and select Download Map. The package can export only map and elevation data that has already been cached on the device.",
        24.0,
    ),
    Scene(
        "download",
        "Download the map locally",
        "In Download Map, verify the area, detail preset, D E M selection, contour selection, storage estimate, and offline-package readiness. Leave Include D E M on when the receiving team needs Above Ground Level altitude estimates. Select Start. Keep R I D Two Cal Topo active until every required tile finishes downloading and the readiness message confirms the selected map data is fully cached.",
        27.0,
    ),
    Scene(
        "export_menu",
        "Open Export MA Package",
        "When the download is complete, open Map Pane Settings, choose Map Management, then Export M A Package. Confirm the incident, operational period, map, and package boundary. Use Map Pane extents when the visible viewport is the area you intend to share.",
        24.0,
    ),
    Scene(
        "prepare",
        "Set the expiration and prepare",
        "Set the package expiration to the end of the next operational period. Review the display name and source organization, then select Prepare M A Package. R I D Two Cal Topo prepares the package and opens the transfer screen on both Android and i O S. Share the result only through your organization's approved process.",
        29.0,
    ),
    Scene(
        "done",
        "Ready for Mutual Aid",
        "Before transfer, verify the package name, incident, map coverage, and expiration one final time. The receiving team should import the package before it expires and confirm the incident and cached map while connectivity is still available.",
        18.0,
    ),
]


MAP_IMAGE = ASSET_DIR / "rid2caltopo-live-map.png"


def add_header(draw: ImageDraw.ImageDraw, index: int, title: str, dark: bool = True) -> None:
    color = WHITE if dark else INK
    draw.text((60, 35), "RID2Caltopo  •  FIELD GUIDE", font=F_SMALL_B, fill=ORANGE)
    draw.text((60, 75), title, font=F_H1, fill=color)
    draw.text(
        (1218, 44),
        f"{index + 1:02d} / {len(SCENES):02d}",
        font=F_SMALL_B,
        fill=MUTED if dark else NAVY_2,
        anchor="ra",
    )


def add_progress(draw: ImageDraw.ImageDraw, index: int, fraction: float, dark: bool = True) -> None:
    x0, x1, y = 60, 1220, 686
    draw.rounded_rectangle((x0, y, x1, y + 5), 3, fill="#345064" if dark else "#D9D3C8")
    progress = (index + clamp(fraction)) / len(SCENES)
    draw.rounded_rectangle((x0, y, x0 + (x1 - x0) * progress, y + 5), 3, fill=ORANGE)


def check(draw: ImageDraw.ImageDraw, center: tuple[int, int], visible: bool = True) -> None:
    x, y = center
    draw.ellipse((x - 18, y - 18, x + 18, y + 18), fill=GREEN if visible else "#526A7A")
    if visible:
        draw.line((x - 8, y, x - 1, y + 8, x + 11, y - 10), fill=WHITE, width=4)


def browser_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    x0, y0, x1, y1 = box
    round_rect(draw, box, 20, WHITE, "#D8D1C7", 2)
    draw.rectangle((x0, y0, x1, y0 + 48), fill="#ECE7DE")
    for offset, color in ((22, "#F16D64"), (48, "#F6BD4F"), (74, "#58C36A")):
        draw.ellipse((x0 + offset, y0 + 16, x0 + offset + 14, y0 + 30), fill=color)
    draw.text(((x0 + x1) / 2, y0 + 24), title, font=F_SMALL_B, fill=INK, anchor="mm")


def phone_form(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    x0, y0, x1, y1 = box
    draw_tablet(draw, box, WHITE, "#F9F7F2")
    draw.rectangle((x0 + 12, y0 + 12, x1 - 12, y0 + 66), fill=NAVY)
    draw.text((x0 + 34, y0 + 39), title, font=F_SMALL_B, fill=WHITE, anchor="lm")


def scene_title(t: float, duration: float, map_image: Image.Image) -> Image.Image:
    bg = fit_cover(map_image, zoom=1.12 + 0.03 * clamp(t / duration), pan=(0.5, 0.45)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (7, 25, 39, 142)))
    d = ImageDraw.Draw(bg, "RGBA")
    rise = int(28 * (1 - ease(t / 1.2)))
    round_rect(d, (58, 300 + rise, 1175, 650 + rise), 24, (10, 31, 47, 224))
    d.text((92, 338 + rise), "MUTUAL AID", font=F_SMALL_B, fill=ORANGE)
    d.text((92, 380 + rise), "Prepare an MA Package", font=F_TITLE, fill=WHITE)
    d.text((92, 455 + rise), "with RID2Caltopo", font=F_H2, fill=CREAM)
    round_rect(d, (92, 510 + rise, 560, 608 + rise), 14, (244, 123, 32, 32), ORANGE, 2)
    d.text((118, 535 + rise), "PREP EARLY", font=F_TINY, fill=NAVY)
    d.text((118, 570 + rise), "Night before or morning before team arrival", font=F_SMALL_B, fill=WHITE)
    round_rect(d, (590, 510 + rise, 1135, 608 + rise), 14, (76, 195, 138, 28), GREEN, 2)
    d.text((616, 535 + rise), "TRANSFER LOCALLY", font=F_TINY, fill=NAVY)
    d.text((616, 570 + rise), "P2P or USB-C device • Save Starlink and cellular", font=F_SMALL_B, fill=WHITE)
    return bg


def scene_purpose(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 1, "What the package provides")
    cards = [
        (80, "INCIDENT", "Mutual Aid credentials and map identity"),
        (455, "OFFLINE MAP + ALTITUDE", "Cached map and Digital Elevation Model (DEM) data"),
        (830, "CONTROLLED", "Defined boundary and time-limited access"),
    ]
    for idx, (x, label, copy) in enumerate(cards):
        reveal = ease((t - idx * 0.3) / 0.8)
        y = 205 + int(25 * (1 - reveal))
        round_rect(d, (x, y, x + 330, y + 310), 22, NAVY_2, "#3D5A6F", 2)
        d.ellipse((x + 112, y + 35, x + 218, y + 141), fill=(244, 123, 32, 32), outline=ORANGE, width=4)
        if idx == 0:
            d.rounded_rectangle((x + 140, y + 70, x + 190, y + 115), 6, fill=ORANGE)
            d.line((x + 165, y + 54, x + 165, y + 130), fill=WHITE, width=5)
        elif idx == 1:
            d.line((x + 130, y + 112, x + 165, y + 65, x + 200, y + 112), fill=ORANGE, width=6)
            d.line((x + 135, y + 93, x + 195, y + 93), fill=WHITE, width=4)
        else:
            d.rounded_rectangle((x + 138, y + 75, x + 192, y + 123), 8, outline=ORANGE, width=5)
            d.arc((x + 148, y + 50, x + 182, y + 90), 180, 360, fill=ORANGE, width=5)
        d.text((x + 165, y + 180), label, font=F_SMALL_B, fill=ORANGE, anchor="ma")
        draw_wrapped(d, copy, (x + 34, y + 205), 265, F_BODY_B, WHITE, 6)
    d.text((640, 610), "Package only what the assisting team needs — and only for as long as it needs it.", font=F_SMALL, fill=MUTED, anchor="ma")
    add_progress(d, 1, t / duration)
    return im


def scene_teams(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 2, "Designate the Mutual Aid folder", dark=False)
    browser_panel(d, (55, 150, 820, 635), "caltopo.com  •  Teams Administration")
    d.text((90, 225), "TEAM HIERARCHY", font=F_TINY, fill=ORANGE)
    rows = [
        (0, "Nevada County SAR", True),
        (1, "Operations", False),
        (1, "Training", False),
        (1, "Mutual Aid", True),
        (2, "2026 Incidents", False),
    ]
    for idx, (indent, label, selected) in enumerate(rows):
        y = 270 + idx * 58
        if selected and label == "Mutual Aid":
            round_rect(d, (85 + indent * 34, y - 8, 785, y + 40), 10, "#FFF0E5", ORANGE, 2)
        d.text((105 + indent * 34, y + 12), "▾" if selected else "›", font=F_BODY_B, fill=NAVY, anchor="lm")
        d.text((140 + indent * 34, y + 12), label, font=F_BODY_B, fill=INK, anchor="lm")
    round_rect(d, (860, 175, 1215, 560), 20, NAVY, "#35546B", 2)
    d.text((895, 210), "MUTUAL AID ACCESS", font=F_TINY, fill=ORANGE)
    fields = [("Team ID", "T-4821"), ("Credential ID", "MA-CREW"), ("Credential secret", "••••••••"), ("Folder", "Mutual Aid")]
    for idx, (key, value) in enumerate(fields):
        y = 260 + idx * 65
        d.text((895, y), key, font=F_SMALL, fill=MUTED)
        d.text((1175, y), value, font=F_SMALL_B, fill=WHITE, anchor="ra")
        d.line((895, y + 27, 1175, y + 27), fill="#3E586C", width=1)
    d.text((1038, 610), "Use agency-controlled training credentials", font=F_SMALL_B, fill=NAVY, anchor="ma")
    add_progress(d, 2, t / duration, dark=False)
    return im


def scene_credentials(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 3, "Configure RID2Caltopo")
    phone_form(d, (70, 145, 760, 650), "Settings  ›  Mutual Aid Account")
    fields = [
        ("Team ID", "T-4821"),
        ("Credential ID", "MA-CREW"),
        ("Credential secret", "••••••••••"),
        ("Domain and port", "caltopo.com"),
        ("Source organization label", "Nevada County SAR"),
        ("Target folder hint", "Mutual Aid"),
    ]
    for idx, (label, value) in enumerate(fields):
        col, row = idx % 2, idx // 2
        x = 105 + col * 315
        y = 240 + row * 105
        d.text((x, y), label, font=F_TINY, fill="#596A75")
        round_rect(d, (x, y + 24, x + 275, y + 76), 8, WHITE, "#CFC7BC", 2)
        d.text((x + 15, y + 50), value, font=F_SMALL_B, fill=INK, anchor="lm")
    round_rect(d, (535, 568, 715, 620), 10, ORANGE)
    d.text((625, 594), "SAVE ACCOUNT", font=F_SMALL_B, fill=WHITE, anchor="mm")
    notes = ["Match the CalTopo folder credential", "Identify the source organization", "Keep the secret off-screen"]
    for idx, note in enumerate(notes):
        y = 260 + idx * 100
        show = ease((t - 0.4 - idx * 0.45) / 0.8) > 0.45
        check(d, (840, y), show)
        draw_wrapped(d, note, (880, y - 18), 300, F_BODY_B, WHITE, 5)
    add_progress(d, 3, t / duration)
    return im


def scene_bookmark(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 4, "Bookmark and open the incident", dark=False)
    browser_panel(d, (55, 155, 720, 625), "CalTopo Teams  •  Mutual Aid")
    d.text((90, 225), "MUTUAL AID / 2026 INCIDENTS", font=F_TINY, fill=ORANGE)
    incidents = ["Training — Lost Hiker", "Pine Ridge Search", "River Canyon Exercise"]
    for idx, name in enumerate(incidents):
        y = 275 + idx * 82
        selected = idx == 1
        round_rect(d, (90, y, 680, y + 62), 10, "#FFF0E5" if selected else WHITE, ORANGE if selected else "#D8D1C7", 2)
        d.text((115, y + 31), "★" if selected else "☆", font=F_BODY_B, fill=ORANGE, anchor="lm")
        d.text((160, y + 31), name, font=F_BODY_B, fill=INK, anchor="lm")
    d.text((385, 555), "Bookmark the incident inside the Mutual Aid folder", font=F_SMALL_B, fill=NAVY, anchor="ma")
    phone_form(d, (790, 155, 1215, 625), "RID2Caltopo  ›  Maps")
    d.text((830, 245), "Account", font=F_TINY, fill="#596A75")
    round_rect(d, (830, 270, 1170, 330), 10, WHITE, "#CFC7BC", 2)
    d.text((850, 300), "Nevada County SAR — Mutual Aid", font=F_SMALL_B, fill=INK, anchor="lm")
    d.text((830, 370), "Bookmarked incident", font=F_TINY, fill="#596A75")
    round_rect(d, (830, 395, 1170, 470), 10, "#FFF0E5", ORANGE, 2)
    d.text((850, 430), "Pine Ridge Search", font=F_BODY_B, fill=INK, anchor="lm")
    round_rect(d, (930, 520, 1140, 575), 10, ORANGE)
    d.text((1035, 548), "OPEN MAP", font=F_SMALL_B, fill=WHITE, anchor="mm")
    add_progress(d, 4, t / duration, dark=False)
    return im


def scene_frame(t: float, duration: float, map_image: Image.Image) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 5, "Frame the operational area")
    d.text((60, 132), "LIVE VIEW  ›  MAP PANE", font=F_SMALL_B, fill=ORANGE)
    draw_tablet(d, (65, 165, 965, 650), WHITE, WHITE)
    crop = fit_cover(map_image, (868, 453), zoom=1.0, pan=(0.5, 0.45)).convert("RGBA")
    im.alpha_composite(crop, (81, 181))
    d = ImageDraw.Draw(im, "RGBA")
    margin = int(18 * math.sin(t * 1.2))
    boundary = [(260, 520), (290, 350), (430, 255), (650, 280), (795, 420), (690, 555), (445, 585)]
    d.line(boundary + [boundary[0]], fill=ORANGE, width=7, joint="curve")
    for x, y in boundary:
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=ORANGE, outline=WHITE, width=2)
    d.rounded_rectangle((210 - margin, 220 - margin, 845 + margin, 610 + margin), 14, outline=WHITE, width=5)
    d.text((1090, 255), "CENTER", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    d.text((1090, 305), "the full search", font=F_BODY_B, fill=WHITE, anchor="ma")
    d.text((1090, 343), "perimeter", font=F_BODY_B, fill=WHITE, anchor="ma")
    d.text((1090, 430), "LEAVE", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    d.text((1090, 480), "a small working", font=F_BODY_B, fill=WHITE, anchor="ma")
    d.text((1090, 518), "margin", font=F_BODY_B, fill=WHITE, anchor="ma")
    add_progress(d, 5, t / duration)
    return im


def scene_layers(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 6, "Choose the map layers", dark=False)
    phone_form(d, (80, 150, 660, 640), "Map Pane  ›  Settings")
    items = ["Layer: Imagery", "Predictive Head: Off", "Download Map...", "Map Folders...", "Map Management..."]
    for idx, item in enumerate(items):
        y = 245 + idx * 68
        selected = idx in (0, 2)
        round_rect(d, (120, y, 620, y + 52), 9, "#FFF0E5" if selected else WHITE, ORANGE if selected else "#D8D1C7", 2)
        d.text((145, y + 26), item, font=F_BODY_B, fill=INK, anchor="lm")
    round_rect(d, (720, 185, 1190, 515), 20, NAVY, "#35546B", 2)
    d.text((755, 220), "LAYER", font=F_TINY, fill=ORANGE)
    layers = [("OpenStreetMap", False), ("Imagery", True), ("Contours: On", True)]
    for idx, (label, selected) in enumerate(layers):
        y = 275 + idx * 75
        d.ellipse((760, y - 14, 790, y + 16), outline=GREEN if selected else MUTED, width=3)
        if selected:
            d.ellipse((768, y - 6, 782, y + 8), fill=GREEN)
        d.text((815, y + 1), label, font=F_BODY_B, fill=WHITE, anchor="lm")
    d.text((955, 570), "Download only the layers needed for the assignment", font=F_SMALL_B, fill=NAVY, anchor="ma")
    add_progress(d, 6, t / duration, dark=False)
    return im


def scene_download(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 7, "Download the map locally")
    round_rect(d, (55, 145, 835, 650), 22, WHITE)
    d.text((90, 185), "Download Map", font=F_H2, fill=NAVY)
    rows = [
        ("Area", "Current visible map"),
        ("Detail", "Ops (z12–z16)"),
        ("Base layer", "Imagery"),
        ("Include DEM", "On"),
        ("Include contours", "On"),
        ("Estimate", "1,284 tiles  •  186 MB"),
    ]
    for idx, (label, value) in enumerate(rows):
        y = 245 + idx * 52
        d.text((95, y), label, font=F_SMALL_B, fill=INK)
        d.text((790, y), value, font=F_SMALL_B, fill=GREEN if value == "On" else NAVY_2, anchor="ra")
        d.line((90, y + 25, 795, y + 25), fill="#E1DAD0", width=1)
    progress = clamp((t - 5.0) / max(1.0, duration - 9.0))
    d.text((95, 570), "Offline package readiness", font=F_TINY, fill="#596A75")
    d.rounded_rectangle((95, 596, 630, 612), 8, fill="#D9E0E4")
    d.rounded_rectangle((95, 596, 95 + 535 * progress, 612), 8, fill=GREEN)
    d.text((650, 604), f"{int(progress * 100)}%", font=F_SMALL_B, fill=NAVY, anchor="lm")
    round_rect(d, (875, 200, 1200, 305), 18, ORANGE)
    d.text((1037, 252), "START", font=F_H2, fill=WHITE, anchor="mm")
    d.text((1037, 340), "DEM = DIGITAL ELEVATION MODEL", font=F_TINY, fill=ORANGE, anchor="ma")
    d.text((1037, 372), "Supports drone altitude estimates", font=F_SMALL_B, fill=WHITE, anchor="ma")
    d.text((1037, 400), "Above Ground Level (AGL)", font=F_SMALL_B, fill=WHITE, anchor="ma")
    steps = ["Verify area and detail", "Check layers and storage", "Wait for fully cached"]
    for idx, value in enumerate(steps):
        y = 450 + idx * 60
        check(d, (900, y), progress >= (idx + 1) / 3)
        d.text((935, y), value, font=F_SMALL_B, fill=WHITE, anchor="lm")
    add_progress(d, 7, t / duration)
    return im


def scene_export_menu(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 8, "Open Export MA Package", dark=False)
    d.text((640, 155), "MAP PANE SETTINGS", font=F_TINY, fill=ORANGE, anchor="ma")
    boxes = [
        (70, "SETTINGS", ["Layer: Imagery", "Download Map...", "Map Management..."]),
        (470, "MAP MANAGEMENT", ["Reload Map", "Maximum Tile Age", "Export MA Package..."]),
        (870, "EXPORT", ["Incident verified", "Map verified", "Package boundary verified"]),
    ]
    for idx, (x, heading, rows) in enumerate(boxes):
        round_rect(d, (x, 205, x + 340, 560), 20, WHITE if idx < 2 else NAVY, ORANGE if idx == 2 else "#D8D1C7", 2)
        d.text((x + 28, 240), heading, font=F_TINY, fill=ORANGE)
        for ridx, row in enumerate(rows):
            y = 300 + ridx * 76
            selected = (idx == 0 and ridx == 2) or (idx == 1 and ridx == 2)
            if idx < 2:
                round_rect(d, (x + 24, y - 20, x + 316, y + 34), 9, "#FFF0E5" if selected else "#F8F5EF", ORANGE if selected else "#DDD5CA", 2)
                d.text((x + 42, y + 7), row, font=F_SMALL_B, fill=INK, anchor="lm")
            else:
                check(d, (x + 52, y), ease((t - ridx * 0.4) / 0.8) > 0.45)
                draw_wrapped(d, row, (x + 82, y - 18), 220, F_SMALL_B, WHITE, 4)
        if idx < 2:
            d.text((x + 320, 535), "→", font=F_H2, fill=ORANGE, anchor="mm")
    add_progress(d, 8, t / duration, dark=False)
    return im


def scene_prepare(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 9, "Set the expiration and prepare")
    round_rect(d, (55, 145, 815, 650), 22, WHITE)
    d.text((90, 185), "Export MA Package", font=F_H2, fill=NAVY)
    fields = [
        ("Display name", "Pine Ridge — MA"),
        ("Source org", "Nevada County SAR"),
        ("Incident", "Pine Ridge Search"),
        ("Op period", "OP 2"),
        ("Map", "Pine Ridge Search Area"),
        ("Use MapPane extents", "On"),
        ("Expires", "End of next operational period"),
    ]
    for idx, (label, value) in enumerate(fields):
        y = 240 + idx * 48
        d.text((92, y), label, font=F_SMALL_B, fill=INK)
        d.text((775, y), value, font=F_SMALL_B, fill=GREEN if value == "On" else NAVY_2, anchor="ra")
        d.line((90, y + 23, 780, y + 23), fill="#E1DAD0", width=1)
    round_rect(d, (875, 210, 1200, 335), 18, ORANGE)
    d.text((1037, 255), "PREPARE", font=F_H2, fill=WHITE, anchor="mm")
    d.text((1037, 298), "MA PACKAGE", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((1037, 385), "ANDROID + iOS", font=F_TINY, fill=ORANGE, anchor="ma")
    d.text((1037, 430), "SAME FINAL ACTION", font=F_SMALL_B, fill=NAVY, anchor="ma")
    d.text((1037, 485), "PREPARE", font=F_BODY_B, fill=WHITE, anchor="ma")
    d.text((1037, 525), "MA PACKAGE", font=F_BODY_B, fill=WHITE, anchor="ma")
    d.text((1037, 585), "Then select an approved transfer method", font=F_SMALL_B, fill=GREEN, anchor="ma")
    add_progress(d, 9, t / duration)
    return im


def scene_done(t: float, duration: float, _map_image: Image.Image) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 10, "Ready for Mutual Aid", dark=False)
    pulse = 8 * math.sin(t * 1.8)
    d.ellipse((105 - pulse, 170 - pulse, 405 + pulse, 470 + pulse), fill="#E8F6EF", outline=GREEN, width=5)
    d.rounded_rectangle((180, 245, 330, 385), 18, fill=NAVY)
    d.rectangle((205, 215, 305, 260), fill=ORANGE)
    d.text((255, 320), "MA", font=F_H1, fill=WHITE, anchor="mm")
    d.text((255, 520), "PACKAGE READY", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    checklist = [
        "Correct incident and map coverage",
        "Expiration ends after next op period",
        "Approved transfer method selected",
        "Receiver verifies import before deployment",
    ]
    for idx, label in enumerate(checklist):
        y = 225 + idx * 82
        check(d, (520, y), ease((t - 0.3 - idx * 0.45) / 0.8) > 0.45)
        d.text((560, y), label, font=F_BODY_B, fill=INK, anchor="lm")
    round_rect(d, (500, 575, 1185, 635), 14, NAVY)
    d.text((842, 605), "Verify while connectivity is available — then deploy offline.", font=F_SMALL_B, fill=WHITE, anchor="mm")
    add_progress(d, 10, t / duration, dark=False)
    return im


RENDERERS = [
    scene_title,
    scene_purpose,
    scene_teams,
    scene_credentials,
    scene_bookmark,
    scene_frame,
    scene_layers,
    scene_download,
    scene_export_menu,
    scene_prepare,
    scene_done,
]


def make_narration(scene: Scene, audio_path: Path) -> None:
    run(["say", "-v", "Samantha", "-r", "176", "-o", str(audio_path), scene.narration])
    if audio_path.stat().st_size < 10_000 or duration_of(audio_path) < 0.5:
        raise RuntimeError(
            f"Narration generation produced no usable audio for {scene.slug}; "
            "run with access to the macOS speech service."
        )


def render_scene(
    index: int,
    scene: Scene,
    duration: float,
    audio: Path,
    map_image: Image.Image,
    output: Path,
) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex",
        f"[1:a]adelay=550|550,apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},"
        f"afade=t=out:st={max(0, duration - .45):.3f}:d=0.45[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-t", f"{duration:.3f}", str(output),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    renderer = RENDERERS[index]
    assert proc.stdin is not None
    for frame_number in range(int(math.ceil(duration * FPS))):
        t = frame_number / FPS
        frame = renderer(t, duration, map_image)
        opacity = fade_value(t, duration)
        if opacity < 1:
            frame = Image.blend(Image.new("RGBA", (W, H), NAVY), frame, opacity)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed while rendering {scene.slug}")


def main() -> None:
    narration_dir = OUT / "narration"
    scenes_dir = OUT / "scenes"
    narration_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir.mkdir(parents=True, exist_ok=True)
    map_image = Image.open(MAP_IMAGE).convert("RGB")
    scene_files: list[Path] = []
    cues = []
    offset = 0.0
    for index, scene in enumerate(SCENES):
        audio = narration_dir / f"{index:02d}_{scene.slug}.aiff"
        output = scenes_dir / f"{index:02d}_{scene.slug}.mp4"
        print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        make_narration(scene, audio)
        audio_seconds = duration_of(audio)
        duration = max(scene.min_duration, audio_seconds + 1.5)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, map_image, output)
        scene_files.append(output)
        start, end = scene_cue_window(offset, duration, audio_seconds)
        cues += captions.scene_cues(start, end, scene.narration, strict=False)
        offset += duration
    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in scene_files))
    final = OUT / "prepare-mutual-aid-package.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    poster = OUT / "prepare-mutual-aid-package-poster.jpg"
    scene_title(2.0, SCENES[0].min_duration, map_image).convert("RGB").save(poster, quality=92)
    captions.write_vtt(OUT / "prepare-mutual-aid-package.vtt", cues)
    print(final)
    print(poster)


if __name__ == "__main__":
    main()
