#!/usr/bin/env python3
"""Render the RID2Caltopo drone-video streaming and clue-capture tutorial."""

from __future__ import annotations

import importlib.util
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SRC = HERE.parent  # tutorials/src
ASSET_DIR = SRC / "_shared" / "assets"
BUILD_ROOT = Path(os.environ.get("TUTORIAL_BUILD_DIR", SRC.parent / "build"))
OUT = BUILD_ROOT / "stream-drone-video-to-rid2caltopo"  # rendered output; ignored by git
BASE_PATH = SRC / "dronescout-bridge-setup" / "render_video.py"
SPEC = importlib.util.spec_from_file_location("dronescout_video_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Unable to load the shared video renderer")
b = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = b
SPEC.loader.exec_module(b)

W, H, FPS = b.W, b.H, b.FPS
NAVY, NAVY_2, CREAM = b.NAVY, b.NAVY_2, b.CREAM
WHITE, ORANGE, BLUE = b.WHITE, b.ORANGE, b.BLUE
GREEN, AMBER, MUTED, INK = b.GREEN, b.AMBER, b.MUTED, b.INK
F_TITLE, F_H1, F_H2 = b.F_TITLE, b.F_H1, b.F_H2
F_BODY, F_BODY_B = b.F_BODY, b.F_BODY_B
F_SMALL, F_SMALL_B, F_TINY = b.F_SMALL, b.F_SMALL_B, b.F_TINY


SCENES = [
    b.Scene(
        "title",
        "Stream Drone Video to RID2Caltopo",
        "This guide shows how to stream real-time drone video to an R I D Two Cal Topo device, pair it automatically with Remote I D telemetry, and submit picture waypoints to the Cal Topo incident map.",
        11.0,
    ),
    b.Scene(
        "purpose",
        "Give the squinter a better view",
        "The pilot keeps flying from the controller while a squinter follows the real-time camera on a larger phone or tablet. The squinter can watch for clues, compare video with the map, and create a picture waypoint without crowding the pilot's controller display.",
        22.0,
    ),
    b.Scene(
        "network",
        "Put both devices on one network",
        "Connect the drone controller and the R I D Two Cal Topo device to the same local Wi-Fi network. The controller must be able to reach the tablet's displayed address. Avoid guest networks or access points that isolate connected devices. Keep the network local and operationally controlled.",
        24.0,
    ),
    b.Scene(
        "live_view",
        "Open Live View",
        "On the R I D Two Cal Topo device, open the main menu and select Lyve View. Before a stream arrives, the video pane shows the R T M P ingest address and the current Wi-Fi network. Use the exact address displayed on that device.",
        22.0,
    ),
    b.Scene(
        "designator",
        "Append the drone designator",
        "The address ends with a drone designator placeholder. Replace that placeholder with the exact drone designator created in the previous tutorial. For example, the configured designator one S A R seven min four p becomes the final path in the R T M P address. Spelling matters, although matching is not case sensitive.",
        27.0,
    ),
    b.Scene(
        "controller",
        "Enter the address in the controller",
        "In the drone controller, open its video streaming or custom R T M P settings. Menu names vary by manufacturer. Enter the complete address from R I D Two Cal Topo, including the drone designator at the end. Start the controller's video stream after the aircraft and tablet are ready.",
        25.0,
    ),
    b.Scene(
        "binding",
        "Video and telemetry meet automatically",
        "The controller publishes video under that designator. Separately, R I D Two Cal Topo receives the aircraft's Remote I D telemetry. Because the designator matches the configured team-drone entry, the app automatically associates position, heading, altitude, and identity with the correct video tile.",
        26.0,
    ),
    b.Scene(
        "verify",
        "Verify the paired live stream",
        "Confirm that the video tile turns healthy, shows the expected drone label, and displays updating telemetry. If the designator does not match, the app may ask you to pair the stream manually. Correcting the controller address is preferred because the configured designator then works on every authorized team device.",
        28.0,
    ),
    b.Scene(
        "squinter",
        "Work from video and map together",
        "The squinter can use the split video and map view, focus one stream, or select Enter Full Screen for a larger image. The incident map displayed in R I D Two Cal Topo also shows search assignments, allowing the squinter to keep track of where the drone is relative to its assignment. The pilot remains responsible for flight safety and control. The squinter concentrates on the video, communicates observations, and avoids distracting the pilot during critical maneuvers.",
        32.0,
    ),
    b.Scene(
        "clue",
        "Create a picture waypoint",
        "When the stream is paired with telemetry, double tap the video to capture the current frame. In Submit Clue, enter a useful title and description, and confirm the camera gimbal angle. R I D Two Cal Topo combines the frame with the drone position, heading, altitude, and gimbal angle to estimate the clue location. Select Submit to publish the picture waypoint to the chosen Cal Topo incident map.",
        37.0,
    ),
    b.Scene(
        "ready",
        "Ready for a squinter-assisted flight",
        "Before launch, verify the shared network, the exact R T M P address, the drone designator, streaming video, paired telemetry, and the selected Cal Topo incident map. Test one picture waypoint in a safe area so the pilot and squinter both understand the workflow before an operational search.",
        25.0,
    ),
]


def header(draw: ImageDraw.ImageDraw, index: int, title: str, dark: bool = True) -> None:
    color = WHITE if dark else INK
    draw.text((60, 35), "RID2Caltopo  •  FIELD GUIDE", font=F_SMALL_B, fill=ORANGE)
    draw.text((60, 75), title, font=F_H1, fill=color)
    draw.text((1218, 44), f"{index + 1:02d} / {len(SCENES):02d}", font=F_SMALL_B,
              fill=MUTED if dark else NAVY_2, anchor="ra")


def progress(draw: ImageDraw.ImageDraw, index: int, p: float, dark: bool = True) -> None:
    x0, x1, y = 60, 1220, 686
    draw.rounded_rectangle((x0, y, x1, y + 5), 3, fill="#345064" if dark else "#D9D3C8")
    total = (index + b.clamp(p)) / len(SCENES)
    draw.rounded_rectangle((x0, y, x0 + (x1 - x0) * total, y + 5), 3, fill=ORANGE)


def check(draw: ImageDraw.ImageDraw, center, enabled: bool = True, radius: int = 19) -> None:
    cx, cy = center
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                 fill=GREEN if enabled else "#536B7B")
    if enabled:
        draw.line((cx - 9, cy, cx - 2, cy + 8, cx + 11, cy - 9), fill=WHITE, width=4)


def arrow(draw: ImageDraw.ImageDraw, start, end, color=ORANGE, width: int = 5) -> None:
    x0, y0 = start
    x1, y1 = end
    draw.line((x0, y0, x1, y1), fill=color, width=width)
    angle = math.atan2(y1 - y0, x1 - x0)
    size = 15
    points = [(x1, y1)]
    for delta in (2.55, -2.55):
        points.append((x1 + size * math.cos(angle + delta), y1 + size * math.sin(angle + delta)))
    draw.polygon(points, fill=color)


def device(draw: ImageDraw.ImageDraw, box, label: str, icon: str, selected: bool = False) -> None:
    x0, y0, x1, y1 = box
    b.round_rect(draw, box, 24, ORANGE if selected else NAVY_2, "#466278", 2)
    cx = (x0 + x1) / 2
    cy = y0 + (y1 - y0) * .43
    if icon == "drone":
        b.draw_drone(draw, (cx, cy), .8, WHITE)
        draw.rounded_rectangle((cx - 72, cy + 70, cx + 72, cy + 125), 10, outline=WHITE, width=4)
        draw.ellipse((cx - 11, cy + 90, cx + 11, cy + 112), outline=WHITE, width=3)
    elif icon == "tablet":
        draw.rounded_rectangle((cx - 58, cy - 82, cx + 58, cy + 82), 14, fill=WHITE)
        draw.rectangle((cx - 47, cy - 65, cx + 47, cy + 59), fill=NAVY)
        draw.ellipse((cx - 6, cy + 66, cx + 6, cy + 78), fill=NAVY)
    elif icon == "video":
        draw.rounded_rectangle((cx - 78, cy - 58, cx + 58, cy + 58), 14, outline=WHITE, width=5)
        draw.polygon([(cx + 58, cy - 32), (cx + 98, cy - 54), (cx + 98, cy + 54), (cx + 58, cy + 32)], fill=WHITE)
        draw.polygon([(cx - 18, cy - 26), (cx - 18, cy + 26), (cx + 26, cy)], fill=ORANGE)
    else:
        draw.text((cx, cy), icon, font=F_H1, fill=WHITE, anchor="mm")
    draw.text(((x0 + x1) / 2, y1 - 42), label, font=F_SMALL_B, fill=WHITE, anchor="mm")


def scene_title(t, duration, map_image):
    bg = b.fit_cover(map_image, zoom=1.08 + .02 * b.clamp(t / duration), pan=(.5, .42)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (8, 27, 41, 178)))
    d = ImageDraw.Draw(bg, "RGBA")
    rise = 25 * (1 - b.ease(t / 1.1))
    b.round_rect(d, (55, 342 + rise, 1040, 625 + rise), 24, (10, 31, 47, 230))
    d.text((90, 380 + rise), "FIELD TUTORIAL", font=F_SMALL_B, fill=ORANGE)
    d.text((90, 425 + rise), "Stream Drone Video", font=F_TITLE, fill=WHITE)
    d.text((90, 503 + rise), "to RID2Caltopo", font=F_H1, fill=CREAM)
    d.text((90, 575 + rise), "STREAM  •  PAIR  •  CAPTURE", font=F_SMALL_B, fill=MUTED)
    return bg


def scene_purpose(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 1, "Give the squinter a better view")
    device(d, (45, 215, 300, 570), "PILOT CONTROLLER", "drone")
    arrow(d, (310, 390), (390, 390))

    # Make the tablet itself dominant, not just its surrounding card.
    b.round_rect(d, (405, 130, 985, 610), 26, ORANGE, "#FFAA68", 2)
    d.rounded_rectangle((485, 165, 905, 570), 24, fill=WHITE)
    d.rounded_rectangle((505, 185, 885, 525), 12, fill="#657D68")
    d.polygon([(505, 480), (600, 370), (690, 430), (780, 330), (885, 400),
               (885, 525), (505, 525)], fill="#384F42")
    d.ellipse((748, 378, 772, 402), fill=ORANGE, outline=WHITE, width=3)
    d.text((695, 550), "SQUINTER RID2CALTOPO TABLET", font=F_SMALL_B, fill=NAVY, anchor="mm")

    b.round_rect(d, (1010, 160, 1235, 595), 22, NAVY_2, "#35546B", 2)
    benefits = ["Larger live image", "Video beside map", "Dedicated clue search", "Picture waypoints"]
    for i, value in enumerate(benefits):
        y = 230 + i * 88
        check(d, (1040, y), t > .4 + i * .35, 15)
        b.draw_wrapped(d, value, (1068, y - 17), 145, F_SMALL_B, WHITE, 3)
    d.text((640, 640), "The pilot flies. The squinter studies the image.", font=F_BODY_B, fill=WHITE, anchor="mm")
    progress(d, 1, t / duration)
    return im


def scene_network(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 2, "Put both devices on one network", dark=False)
    device(d, (85, 225, 360, 560), "DRONE CONTROLLER", "drone")
    device(d, (920, 225, 1195, 560), "RID2CALTOPO", "tablet")
    cx, cy = 640, 365
    for r in (45, 80, 115):
        d.arc((cx - r, cy - r, cx + r, cy + r), 205, 335, fill=ORANGE, width=9)
    d.ellipse((cx - 12, cy + 90, cx + 12, cy + 114), fill=ORANGE)
    arrow(d, (375, 390), (505, 390), BLUE)
    arrow(d, (775, 390), (905, 390), BLUE)
    b.round_rect(d, (420, 545, 860, 625), 16, NAVY)
    d.text((640, 570), "SAME LOCAL WI-FI", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((640, 600), "No guest or client isolation", font=F_SMALL, fill=MUTED, anchor="mm")
    progress(d, 2, t / duration, dark=False)
    return im


def scene_live_view(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 3, "Open Live View", dark=False)
    b.draw_tablet(d, (55, 145, 755, 650), NAVY, WHITE)
    d.text((405, 185), "RID2Caltopo", font=F_H2, fill=INK, anchor="mm")
    menu_items = ["Live View", "Status", "Release Notes", "Settings"]
    for i, label in enumerate(menu_items):
        y = 240 + i * 72
        selected = i == 0
        b.round_rect(d, (115, y, 695, y + 54), 10, "#FFF1E7" if selected else "#F1EDE6")
        d.text((145, y + 27), label, font=F_SMALL_B, fill=ORANGE if selected else INK, anchor="lm")
    arrow(d, (775, 345), (840, 345))
    b.round_rect(d, (860, 175, 1210, 605), 22, NAVY)
    d.text((900, 215), "WAITING FOR VIDEO", font=F_TINY, fill=ORANGE)
    d.text((1035, 330), "▣", font=F_TITLE, fill=MUTED, anchor="mm")
    d.text((1035, 410), "Stream video to:", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((1035, 450), "rtmp://192.168.4.21/", font=F_SMALL_B, fill=GREEN, anchor="mm")
    d.text((1035, 485), "<droneDesig>", font=F_SMALL_B, fill=ORANGE, anchor="mm")
    d.text((1035, 545), "INCIDENT-WIFI", font=F_TINY, fill=MUTED, anchor="mm")
    progress(d, 3, t / duration, dark=False)
    return im


def scene_designator(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 4, "Append the drone designator")
    b.round_rect(d, (70, 170, 1210, 325), 22, NAVY_2, "#35546B", 2)
    d.text((110, 202), "ADDRESS SHOWN BY LIVE VIEW", font=F_TINY, fill=ORANGE)
    d.text((110, 255), "rtmp://192.168.4.21/", font=F_H2, fill=WHITE)
    d.text((505, 255), "<droneDesig>", font=F_H2, fill=AMBER)
    arrow(d, (640, 345), (640, 400))
    b.round_rect(d, (70, 420, 1210, 585), 22, WHITE)
    d.text((110, 454), "CONTROLLER RTMP ADDRESS", font=F_TINY, fill=ORANGE)
    d.text((110, 510), "rtmp://192.168.4.21/", font=F_H2, fill=INK)
    d.text((505, 510), "1SAR7min4p", font=F_H2, fill=ORANGE)
    d.text((110, 555), "Use the exact designator created for this drone", font=F_SMALL_B, fill=GREEN)
    progress(d, 4, t / duration)
    return im


def scene_controller(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 5, "Enter the address in the controller", dark=False)
    b.draw_tablet(d, (70, 150, 800, 650), NAVY, WHITE)
    d.text((435, 190), "Live Streaming", font=F_H2, fill=INK, anchor="mm")
    rows = [("SERVICE", "Custom RTMP"), ("RTMP ADDRESS", "rtmp://192.168.4.21/1SAR7min4p"), ("VIDEO", "H.264")]
    for i, (label, value) in enumerate(rows):
        y = 245 + i * 105
        b.round_rect(d, (115, y, 755, y + 82), 12, "#F5F1E9", ORANGE if i == 1 else "#D8D1C7", 2)
        d.text((140, y + 14), label, font=F_TINY, fill=ORANGE)
        d.text((140, y + 50), value, font=F_SMALL_B, fill=INK)
    b.round_rect(d, (115, 565, 755, 620), 12, ORANGE)
    d.text((435, 592), "START LIVE STREAM", font=F_SMALL_B, fill=WHITE, anchor="mm")
    notes = ["Menu names vary", "Use the complete address", "Keep the designator at the end"]
    for i, value in enumerate(notes):
        y = 245 + i * 92
        check(d, (865, y), t > .4 + i * .35, 17)
        b.draw_wrapped(d, value, (900, y - 14), 285, F_SMALL_B, INK, 4)
    progress(d, 5, t / duration, dark=False)
    return im


def scene_binding(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 6, "Video and telemetry meet automatically")
    device(d, (60, 190, 335, 545), "CONTROLLER VIDEO", "video")
    b.round_rect(d, (60, 565, 335, 640), 18, NAVY_2, "#466278", 2)
    d.ellipse((84, 594, 100, 610), fill=GREEN)
    d.arc((72, 582, 112, 622), 205, 335, fill=GREEN, width=4)
    d.arc((62, 572, 122, 632), 205, 335, fill=GREEN, width=4)
    d.text((205, 602), "REMOTE ID", font=F_SMALL_B, fill=WHITE, anchor="mm")
    b.round_rect(d, (475, 180, 800, 625), 24, NAVY_2, "#466278", 2)
    d.text((637, 225), "RID2Caltopo", font=F_H2, fill=WHITE, anchor="mm")
    d.text((637, 310), "1SAR7min4p", font=F_H2, fill=ORANGE, anchor="mm")
    d.text((637, 360), "matches", font=F_SMALL_B, fill=MUTED, anchor="mm")
    d.text((637, 415), "Remote ID entry", font=F_BODY_B, fill=WHITE, anchor="mm")
    check(d, (637, 505), t > .8, 28)
    arrow(d, (350, 365), (460, 335), BLUE)
    arrow(d, (350, 600), (460, 485), GREEN)
    b.round_rect(d, (920, 235, 1210, 570), 22, WHITE)
    paired = ["Live image", "Drone identity", "Position", "Heading + altitude"]
    for i, value in enumerate(paired):
        y = 295 + i * 62
        check(d, (955, y), t > .5 + i * .35, 15)
        d.text((985, y), value, font=F_SMALL_B, fill=INK, anchor="lm")
    arrow(d, (815, 400), (905, 400))
    progress(d, 6, t / duration)
    return im


def scene_verify(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 7, "Verify the paired live stream", dark=False)
    b.round_rect(d, (55, 150, 820, 645), 22, NAVY, NAVY, 2)
    # Stylized live video frame.
    d.rectangle((80, 185, 795, 615), fill="#657D68")
    d.polygon([(80, 510), (260, 390), (430, 470), (610, 315), (795, 410), (795, 615), (80, 615)], fill="#384F42")
    d.ellipse((510, 405, 535, 430), fill=ORANGE, outline=WHITE, width=3)
    d.text((105, 215), "1SAR7min4p", font=F_BODY_B, fill=WHITE)
    b.round_rect(d, (105, 535, 490, 595), 10, (8, 27, 41, 210))
    d.text((125, 553), "38.57124, -121.49218", font=F_SMALL_B, fill=WHITE)
    d.text((125, 580), "Heading 072°  •  AGL 146 ft", font=F_TINY, fill=MUTED)
    checks = ["Expected drone label", "Healthy live video", "Position updates", "Heading and altitude update"]
    for i, value in enumerate(checks):
        y = 230 + i * 76
        check(d, (890, y), t > .4 + i * .35, 17)
        d.text((925, y), value, font=F_SMALL_B, fill=INK, anchor="lm")
    b.round_rect(d, (860, 545, 1205, 620), 14, "#FFF1E7", ORANGE, 2)
    d.text((1032, 570), "MISMATCH?", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1032, 598), "Correct the controller path", font=F_SMALL_B, fill=INK, anchor="mm")
    progress(d, 7, t / duration, dark=False)
    return im


def scene_squinter(t, duration, map_image):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 8, "Work from video and map together")
    b.draw_tablet(d, (55, 145, 980, 650), WHITE, WHITE)
    video_box = (75, 165, 505, 620)
    d.rectangle(video_box, fill="#607A68")
    d.polygon([(75, 520), (190, 390), (305, 455), (420, 345), (505, 410), (505, 620), (75, 620)], fill="#334C3E")
    d.ellipse((346, 420, 370, 444), fill=ORANGE, outline=WHITE, width=3)
    map_crop = b.fit_cover(map_image, (435, 455), zoom=1.1, pan=(.5, .45)).convert("RGBA")
    im.alpha_composite(map_crop, (525, 165))
    d = ImageDraw.Draw(im, "RGBA")
    assignment = [(565, 270), (785, 215), (930, 330), (875, 525), (650, 550), (555, 430)]
    d.polygon(assignment, fill="#FBE4D3", outline=ORANGE)
    d.line(assignment + [assignment[0]], fill=ORANGE, width=4, joint="curve")
    b.round_rect(d, (585, 205, 790, 245), 9, (16, 36, 55, 220))
    d.text((687, 225), "SEARCH ASSIGNMENT", font=F_TINY, fill=WHITE, anchor="mm")
    d.line((735, 505, 780, 462, 822, 480, 866, 425), fill=BLUE, width=7)
    d.ellipse((854, 413, 878, 437), fill=BLUE, outline=WHITE, width=3)
    b.round_rect(d, (1020, 180, 1210, 245), 12, ORANGE)
    d.text((1115, 212), "ENTER FS", font=F_SMALL_B, fill=WHITE, anchor="mm")
    roles = ["Pilot: flight safety", "Squinter: image search", "Both: communicate"]
    for i, value in enumerate(roles):
        y = 330 + i * 82
        check(d, (1045, y), t > .5 + i * .4, 16)
        b.draw_wrapped(d, value, (1075, y - 15), 135, F_SMALL_B, WHITE, 3)
    progress(d, 8, t / duration)
    return im


def scene_clue(t, duration, map_image):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 9, "Create a picture waypoint", dark=False)
    # Three-step flow.
    cards = [(45, 150, 405, 630), (460, 150, 820, 630), (875, 150, 1235, 630)]
    for box in cards:
        b.round_rect(d, box, 20, WHITE, "#D8D1C7", 2)
    d.text((225, 185), "1  DOUBLE TAP VIDEO", font=F_TINY, fill=ORANGE, anchor="mm")
    d.rectangle((75, 225, 375, 490), fill="#5E7765")
    d.polygon([(75, 445), (170, 350), (255, 405), (375, 300), (375, 490), (75, 490)], fill="#334C3E")
    pulse = 16 + 8 * (1 + math.sin(t * 4))
    d.ellipse((225 - pulse, 355 - pulse, 225 + pulse, 355 + pulse), outline=ORANGE, width=5)
    d.text((225, 545), "Capture current frame", font=F_SMALL_B, fill=INK, anchor="mm")

    d.text((640, 185), "2  COMPLETE SUBMIT CLUE", font=F_TINY, fill=ORANGE, anchor="mm")
    fields = [("TITLE", "Possible orange jacket"), ("DESCRIPTION", "Near creek edge"), ("GIMBAL ANGLE", "-60°")]
    for i, (label, value) in enumerate(fields):
        y = 230 + i * 95
        b.round_rect(d, (490, y, 790, y + 72), 10, "#F6F2EA", "#D8D1C7", 1)
        d.text((510, y + 11), label, font=F_TINY, fill=ORANGE)
        d.text((510, y + 44), value, font=F_SMALL_B, fill=INK)
    b.round_rect(d, (490, 535, 790, 590), 11, ORANGE)
    d.text((640, 562), "SUBMIT", font=F_SMALL_B, fill=WHITE, anchor="mm")

    d.text((1055, 185), "3  CALTOPO MAP", font=F_TINY, fill=ORANGE, anchor="mm")
    crop = b.fit_cover(map_image, (300, 265), zoom=1.15, pan=(.5, .45)).convert("RGBA")
    im.alpha_composite(crop, (905, 225))
    d = ImageDraw.Draw(im, "RGBA")
    d.line((955, 430, 1030, 360), fill=ORANGE, width=5)
    d.ellipse((1020, 350, 1040, 370), fill=ORANGE, outline=WHITE, width=3)
    d.rounded_rectangle((1042, 315, 1175, 405), 10, fill=NAVY)
    d.text((1108, 340), "PHOTO", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1108, 372), "Possible", font=F_TINY, fill=WHITE, anchor="mm")
    d.text((1108, 392), "jacket", font=F_TINY, fill=WHITE, anchor="mm")
    d.text((1055, 545), "Picture waypoint", font=F_SMALL_B, fill=INK, anchor="mm")
    d.text((1055, 575), "on incident map", font=F_SMALL_B, fill=INK, anchor="mm")
    arrow(d, (410, 390), (448, 390))
    arrow(d, (825, 390), (863, 390))
    progress(d, 9, t / duration, dark=False)
    return im


def scene_ready(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 10, "Ready for a squinter-assisted flight")
    items = [
        "Shared local network", "Exact RTMP address", "Correct drone designator",
        "Live video", "Paired telemetry", "Incident map + clue test",
    ]
    for i, value in enumerate(items):
        x = 65 + (i % 3) * 405
        y = 180 + (i // 3) * 165
        b.round_rect(d, (x, y, x + 365, y + 125), 20, NAVY_2, "#35546B", 2)
        check(d, (x + 52, y + 62), t > .25 + i * .28, 22)
        b.draw_wrapped(d, value, (x + 92, y + 37), 235, F_SMALL_B, WHITE, 4)
    b.round_rect(d, (65, 540, 1215, 640), 20, WHITE)
    d.text((640, 570), "TEST BEFORE THE OPERATIONAL SEARCH", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((640, 608), "Pilot and squinter should rehearse one picture waypoint", font=F_BODY_B, fill=INK, anchor="mm")
    progress(d, 10, t / duration)
    return im


RENDERERS = [
    scene_title, scene_purpose, scene_network, scene_live_view, scene_designator,
    scene_controller, scene_binding, scene_verify, scene_squinter, scene_clue, scene_ready,
]


def render_scene(index: int, scene: b.Scene, duration: float, audio: Path,
                 map_image: Image.Image, output: Path) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay=550|550,apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},afade=t=out:st={max(0, duration - .45):.3f}:d=0.45[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-t", f"{duration:.3f}", str(output),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    renderer = RENDERERS[index]
    frames = int(math.ceil(duration * FPS))
    if proc.stdin is None:
        raise RuntimeError("Unable to open ffmpeg input")
    for n in range(frames):
        t = n / FPS
        frame = renderer(t, duration, map_image)
        opacity = b.fade_value(t, duration)
        if opacity < 1:
            frame = Image.blend(Image.new("RGBA", (W, H), NAVY), frame, opacity)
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
    map_image = Image.open(ASSET_DIR / "rid2caltopo-live-map.png").convert("RGB")

    outputs = []
    for index, scene in enumerate(SCENES):
        audio = narration_dir / f"{index:02d}_{scene.slug}.aiff"
        video = scenes_dir / f"{index:02d}_{scene.slug}.mp4"
        if not audio.exists() or audio.stat().st_size < 20_000:
            print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
            b.make_narration(scene, audio)
        else:
            print(f"Reusing narration {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        duration = max(scene.min_duration, b.duration_of(audio) + 1.5)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, map_image, video)
        outputs.append(video)

    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in outputs))
    final = OUT / "stream-drone-video-to-rid2caltopo.mp4"
    b.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    print(final)


if __name__ == "__main__":
    main()
