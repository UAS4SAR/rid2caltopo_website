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
sys.path.insert(0, str(SRC / "_shared"))
import captions  # noqa: E402
import pacing  # noqa: E402

RATE = pacing.RATE_AUGUST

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
        "This guide shows how to stream real-time drone video to an R I D Two Cal Topo device, pair it with the drone's position, review it with a squinter, and capture picture waypoints for the Cal Topo incident map.",
        11.0,
    ),
    b.Scene(
        "purpose",
        "Give the squinter a better view",
        "The pilot keeps flying from the remote controller. | Meanwhile, a squinter follows the real-time camera on a larger phone or tablet running R I D Two Cal Topo. || The squinter reviews the video stream in real time and watches for clues. | The squinter also coordinates clue placement and reporting with Incident Command, or I C. | This keeps the pilot's controller display free for flying.",
        22.0,
    ),
    b.Scene(
        "network",
        "Put both devices on one network",
        "First, set up the network. This involves two devices: the drone controller, and the device running R I D Two Cal Topo. || Connect the drone controller and the R I D Two Cal Topo device to the same local Wi-Fi network. | The controller must be able to reach the address that R I D Two Cal Topo displays. | Avoid guest networks or access points that isolate connected devices. | Keep the network local and operationally controlled. || One note for Autel controllers. | If you fly an Autel Evo two Dual six forty T, its controller sends any one nine two dot one six eight dot one dot X address to the drone, instead of to your network. | So set your hotspot or access point to a different network range, such as one nine two dot one six eight dot fifty dot X. | Otherwise, the video stream can't reach R I D Two Cal Topo.",
        24.0,
    ),
    b.Scene(
        "live_view",
        "Find the RTMP address",
        "Next, switch to the R I D Two Cal Topo device. | Open R I D Two Cal Topo. The map and video share one workspace. || Until a stream arrives, the video pane shows Controller R T M P setup. | It lists this device's Wi-Fi address and, when connected by cable, its Ethernet address. | Use the address for the network that connects this device and the controller. | Tapping the placeholder at the end of the address lists the designators of your registered drones.",
        26.0,
    ),
    b.Scene(
        "designator",
        "Append the drone designator",
        "The address ends with a placeholder. | Replace the placeholder with the exact drone designator for this drone. | You can find the designator for each drone in your team drone setup. | For example, the designator one S A R seven min four p becomes the final part of the R T M P address. | Spelling matters, although matching is not case sensitive.",
        26.0,
    ),
    b.Scene(
        "controller",
        "Enter the address in the controller",
        "Now switch to the drone controller. || First, if you use a lower-end D J I controller, plug in a U S B C microphone dongle. These controllers will not stream video without one. | An example is linked on the tutorial page. || In the drone controller, open its video streaming or custom R T M P settings. | Menu names vary by manufacturer. | Enter the complete address from R I D Two Cal Topo, including the drone designator at the end. || Start the controller's video stream after the drone and the R I D Two Cal Topo device are ready.",
        25.0,
    ),
    b.Scene(
        "binding",
        "Video and position meet",
        "Now let's see where the drone's position comes from. || There are two sources. | For D J I Enterprise drones running the D J I Pilot Two app, R I D Two Cal Topo takes the drone's position from the video stream itself. | For other drones, R I D Two Cal Topo uses the drone's Remote I D broadcast, received through a bridge. | The designator matches the stream to the configured team drone, so position, heading, altitude, and identity land on the correct video tile.",
        30.0,
    ),
    b.Scene(
        "verify",
        "Verify the paired live stream",
        "Now check the result on the R I D Two Cal Topo device. || Confirm that the video tile turns healthy, shows the expected drone label, and displays updating position. | If the designator does not match, the app offers to pair the stream. | Choose Save mapping to keep the pairing for future streams, or Pair for this session to use it only now. | Correcting the controller address is preferred, because the configured designator then works on every authorized team device.",
        30.0,
    ),
    b.Scene(
        "recording",
        "Check the recording marker",
        "Next, check that the video is being recorded. || Every live video view shows whether it is being recorded, including the small picture-in-picture over the map. | A red R E C marker means the stream is being recorded. | An amber Not Recording marker means it is not. | When a stream connects without being recorded, the app also speaks a warning: Video not recording. || A prompt titled Video is not being recorded explains why. | If Capture Streams is off, choose Turn on, or tap the amber marker, to start recording. | Not now leaves capture off, and the marker stays amber.",
        36.0,
    ),
    b.Scene(
        "mine",
        "Confirm the drone: Mine or Not Mine",
        "When the drone appears, the pilot confirms it in R I D Two Cal Topo. || First, enter the pilot callsign. The callsign is required. | If the team drone entry includes a callsign, the app fills it in. | Until a callsign is entered, the panel shows Pilot callsign required, and the drone cannot be confirmed. || Then choose Mine or Not Mine. Both buttons sit at the top of the panel. | Mine confirms the flight as yours, so its track can publish to the selected incident map. | Not Mine leaves it unconfirmed.",
        34.0,
    ),
    b.Scene(
        "squinter",
        "Work from video and map together",
        "Now, the squinter's view. || The squinter can use the split video and map view, focus one stream, or enter full screen for a larger image. | The incident map also shows search assignments, so the squinter can see where the drone is relative to its assignment. || The pilot remains responsible for flight safety and control. | The squinter reviews the video stream in real time, communicates observations, and coordinates clue placement and reporting with Incident Command. | The squinter does this without distracting the pilot during critical maneuvers.",
        34.0,
    ),
    b.Scene(
        "clue",
        "Create a picture waypoint",
        "Now, capture a clue from the video, on the R I D Two Cal Topo device. || Tap the camera button on the video to capture the current frame. || In Submit Clue, enter a useful title and description. | R I D Two Cal Topo combines the frame with the drone's position, heading, altitude, and gimbal pitch to estimate the clue location. | When the video includes gimbal pitch, the app uses it. Otherwise, enter the pitch as a number. || Select Submit to send the picture waypoint to the incident map, or Mark Local Only to save it on this device without uploading it. | Submitted clues are saved on the device first, and retried if the connection drops.",
        46.0,
    ),
    b.Scene(
        "ready",
        "Ready for a squinter-assisted flight",
        "Before launch, verify each item on this checklist. | The shared network, the exact R T M P address, the drone designator, streaming video, the position source, the recording marker, and the selected Cal Topo incident map. || Test one picture waypoint in a safe area, so the pilot and squinter both understand the workflow before an operational search.",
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
    benefits = ["Larger live image", "Video beside map", "Camera button for clues", "Coordinate with IC"]
    for i, value in enumerate(benefits):
        y = 230 + i * 88
        check(d, (1040, y), t > .4 + i * .35, 15)
        b.draw_wrapped(d, value, (1068, y - 17), 145, F_SMALL_B, WHITE, 3)
    d.text((640, 640), "The pilot flies. The squinter reviews the video in real time.", font=F_BODY_B, fill=WHITE, anchor="mm")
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
    b.round_rect(d, (85, 138, 1195, 205), 14, WHITE, ORANGE, 3)
    d.text((640, 160), "AUTEL EVO 2 DUAL 640T", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((640, 186), "Use a hotspot range other than 192.168.1.x, such as 192.168.50.x", font=F_SMALL_B, fill=INK, anchor="mm")
    progress(d, 2, t / duration, dark=False)
    return im


def scene_live_view(t, duration, map_image):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 3, "Find the RTMP address", dark=False)
    b.draw_tablet(d, (55, 145, 755, 650), NAVY, WHITE)
    crop = b.fit_cover(map_image, (650, 455), zoom=1.05, pan=(.5, .45)).convert("RGBA")
    im.alpha_composite(crop, (80, 165))
    d = ImageDraw.Draw(im, "RGBA")
    # Picture-in-picture over the map while no stream has arrived.
    b.round_rect(d, (545, 470, 735, 560), 10, (8, 27, 41, 235), "#35546B", 2)
    d.text((640, 505), "Waiting for stream", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((640, 532), "Video pane", font=F_TINY, fill=MUTED, anchor="mm")
    arrow(d, (775, 345), (840, 345))
    b.round_rect(d, (860, 165, 1225, 625), 22, NAVY)
    d.text((885, 195), "CONTROLLER RTMP SETUP", font=F_TINY, fill=ORANGE)
    d.text((885, 250), "Wi-Fi:", font=F_SMALL_B, fill=MUTED)
    d.text((885, 282), "rtmp://192.168.4.21/", font=F_SMALL_B, fill=GREEN)
    d.text((885, 312), "droneDesig", font=F_SMALL_B, fill=ORANGE)
    d.text((885, 372), "Ethernet (cable):", font=F_SMALL_B, fill=MUTED)
    d.text((885, 404), "rtmp://192.168.4.30/", font=F_SMALL_B, fill=GREEN)
    d.text((885, 434), "droneDesig", font=F_SMALL_B, fill=ORANGE)
    b.draw_wrapped(d, "Use the address for the network that connects this device and the controller.",
                   (885, 490), 320, F_SMALL, WHITE, 4)
    b.round_rect(d, (885, 565, 1195, 605), 8, ORANGE)
    d.text((1040, 585), "Tap droneDesig: registered drones", font=F_TINY, fill=WHITE, anchor="mm")
    progress(d, 3, t / duration, dark=False)
    return im


def scene_designator(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 4, "Append the drone designator")
    b.round_rect(d, (70, 170, 1210, 325), 22, NAVY_2, "#35546B", 2)
    d.text((110, 202), "ADDRESS IN CONTROLLER RTMP SETUP", font=F_TINY, fill=ORANGE)
    d.text((110, 255), "Wi-Fi: rtmp://192.168.4.21/", font=F_H2, fill=WHITE)
    d.text((114 + d.textlength("Wi-Fi: rtmp://192.168.4.21/", font=F_H2), 255), "droneDesig", font=F_H2, fill=AMBER)
    arrow(d, (640, 345), (640, 400))
    b.round_rect(d, (70, 420, 1210, 585), 22, WHITE)
    d.text((110, 454), "CONTROLLER RTMP ADDRESS", font=F_TINY, fill=ORANGE)
    d.text((110, 510), "rtmp://192.168.4.21/", font=F_H2, fill=INK)
    d.text((114 + d.textlength("rtmp://192.168.4.21/", font=F_H2), 510), "1SAR7min4p", font=F_H2, fill=ORANGE)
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
    notes = ["Lower-end DJI controllers: plug in a USB-C microphone dongle (example on the tutorial page)", "Menu names vary", "Use the complete address", "Keep the designator at the end"]
    for i, value in enumerate(notes):
        y = 225 + i * 100
        check(d, (865, y), t > .4 + i * .35, 17)
        b.draw_wrapped(d, value, (900, y - 14), 285, F_SMALL_B, INK, 4)
    progress(d, 5, t / duration, dark=False)
    return im


def scene_binding(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 6, "Video and position meet")
    # Two ways the position reaches the video tile.
    b.round_rect(d, (60, 150, 760, 385), 22, NAVY_2, "#466278", 2)
    d.text((90, 175), "DJI ENTERPRISE  +  DJI PILOT 2", font=F_TINY, fill=ORANGE)
    d.text((90, 215), "Position from the video stream", font=F_H2, fill=WHITE)
    device(d, (95, 260, 245, 375), "VIDEO", "video")
    arrow(d, (265, 318), (420, 318), BLUE)
    d.text((440, 300), "No bridge needed", font=F_BODY_B, fill=CREAM)
    b.round_rect(d, (60, 405, 760, 645), 22, NAVY_2, "#466278", 2)
    d.text((90, 430), "OTHER DRONES", font=F_TINY, fill=ORANGE)
    d.text((90, 470), "Remote ID through a bridge", font=F_H2, fill=WHITE)
    d.ellipse((100, 545, 116, 561), fill=GREEN)
    d.arc((88, 533, 128, 573), 205, 335, fill=GREEN, width=4)
    d.arc((78, 523, 138, 583), 205, 335, fill=GREEN, width=4)
    d.text((165, 553), "REMOTE ID", font=F_SMALL_B, fill=WHITE, anchor="lm")
    arrow(d, (290, 553), (420, 553), GREEN)
    d.text((440, 535), "1SAR7min4p", font=F_BODY_B, fill=ORANGE)
    d.text((440, 568), "matches the team drone entry", font=F_SMALL_B, fill=MUTED)
    b.round_rect(d, (800, 150, 1220, 645), 22, WHITE)
    d.text((1010, 185), "ON THE VIDEO TILE", font=F_TINY, fill=ORANGE, anchor="mm")
    paired = ["Live image", "Drone identity", "Position", "Heading + altitude"]
    for i, value in enumerate(paired):
        y = 270 + i * 80
        check(d, (850, y), t > .5 + i * .35, 17)
        d.text((885, y), value, font=F_BODY_B, fill=INK, anchor="lm")
    arrow(d, (770, 400), (795, 400))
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
    b.round_rect(d, (860, 535, 1205, 625), 14, "#FFF1E7", ORANGE, 2)
    d.text((1032, 558), "MISMATCH? THE APP OFFERS TO PAIR", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1032, 584), "Save mapping  or", font=F_SMALL_B, fill=INK, anchor="mm")
    d.text((1032, 608), "Pair for this session", font=F_SMALL_B, fill=INK, anchor="mm")
    progress(d, 7, t / duration, dark=False)
    return im


def rec_pill(draw, xy, text, fill, ink, size_font=None):
    x, y = xy
    fnt = size_font or F_SMALL_B
    w = draw.textbbox((0, 0), text, font=fnt)[2] + 24
    draw.rounded_rectangle((x, y, x + w, y + 34), 8, fill=fill)
    draw.text((x + 12, y + 17), text, font=fnt, fill=ink, anchor="lm")
    return w


def mini_video(draw, box, pill_text, pill_fill, pill_ink):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill="#657D68")
    draw.polygon([(x0, y1 - 60), (x0 + 90, y1 - 150), (x0 + 190, y1 - 95), (x0 + 290, y1 - 190),
                  (x1, y1 - 120), (x1, y1), (x0, y1)], fill="#384F42")
    rec_pill(draw, (x0 + 14, y0 + 14), pill_text, pill_fill, pill_ink)


def scene_recording(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 8, "Check the recording marker")
    # Recording stream.
    b.round_rect(d, (55, 150, 430, 440), 20, NAVY_2, "#466278", 2)
    mini_video(d, (75, 170, 410, 360), "\u25cf REC", "#2A1215", "#FF5B5B")
    d.text((242, 395), "Red REC: being recorded", font=F_SMALL_B, fill=WHITE, anchor="mm")
    # Not recording stream.
    b.round_rect(d, (455, 150, 830, 440), 20, NAVY_2, ORANGE, 3)
    mini_video(d, (475, 170, 810, 360), "NOT RECORDING", AMBER, "#101820")
    d.text((642, 395), "Amber: not recorded", font=F_SMALL_B, fill=WHITE, anchor="mm")
    # Prompt.
    show = b.ease((t - .8) / .8)
    b.round_rect(d, (855, 150, 1225, 440), 20, WHITE)
    d.text((1040, 178), "VIDEO IS NOT BEING RECORDED", font=F_TINY, fill=ORANGE, anchor="mm")
    b.draw_wrapped(d, "Capture Streams is off, so this video is not being saved.", (880, 205), 320, F_SMALL, INK, 4)
    b.round_rect(d, (880, 320, 1030, 375), 10, ORANGE)
    d.text((955, 347), "Turn on", font=F_SMALL_B, fill=WHITE, anchor="mm")
    b.round_rect(d, (1050, 320, 1200, 375), 10, "#E8E3DA")
    d.text((1125, 347), "Not now", font=F_SMALL_B, fill=INK, anchor="mm")
    if show < 1:
        d.rectangle((855, 150, 1225, 440), fill=(16, 36, 55, int(210 * (1 - show))))
    notes = ["Every live video view shows it, including the picture-in-picture",
             "The app also speaks: \"Video not recording\"",
             "Tap the amber marker to turn Capture Streams on"]
    for i, value in enumerate(notes):
        y = 490 + i * 52
        check(d, (85, y + 12), t > 1.2 + i * .5, 16)
        d.text((120, y + 12), value, font=F_BODY_B, fill=WHITE, anchor="lm")
    progress(d, 8, t / duration)
    return im


def scene_mine(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 9, "Confirm the drone: Mine or Not Mine", dark=False)
    b.round_rect(d, (60, 150, 800, 645), 22, WHITE, "#D8D1C7", 2)
    # Buttons sit at the top of the panel.
    b.round_rect(d, (90, 175, 330, 235), 12, "#F1EDE6", "#C9C2B6", 2)
    d.text((210, 205), "Not Mine", font=F_BODY_B, fill=INK, anchor="mm")
    filled = t > 3.0
    b.round_rect(d, (530, 175, 770, 235), 12, ORANGE if filled else "#E7B999")
    d.text((650, 205), "Mine", font=F_BODY_B, fill=WHITE, anchor="mm")
    d.text((430, 205), "Drone Ownership", font=F_SMALL_B, fill=MUTED, anchor="mm")
    d.text((95, 275), "REMOTE ID", font=F_TINY, fill=ORANGE)
    d.text((95, 300), "1581F4XYZ-EXAMPLE", font=F_BODY_B, fill=INK)
    d.text((95, 355), "PILOT CALLSIGN / RPIC", font=F_TINY, fill=ORANGE)
    b.round_rect(d, (90, 380, 770, 440), 10, "#F6F2EA", ORANGE if not filled else GREEN, 2)
    if filled:
        d.text((115, 410), "ALPHA-1", font=F_BODY_B, fill=INK, anchor="lm")
    else:
        d.text((115, 410), "Callsign", font=F_BODY, fill="#9A948A", anchor="lm")
        d.text((95, 455), "Pilot callsign required", font=F_SMALL_B, fill="#C62828")
    d.text((95, 505), "DRONE MODEL", font=F_TINY, fill=ORANGE)
    b.round_rect(d, (90, 530, 770, 590), 10, "#F6F2EA", "#D8D1C7", 2)
    d.text((115, 560), "Skydio X10", font=F_BODY_B, fill=INK, anchor="lm")
    notes = ["Callsign is required", "Pre-filled when known", "Mine: track can publish", "Not Mine: left unconfirmed"]
    for i, value in enumerate(notes):
        y = 215 + i * 92
        check(d, (860, y), t > .6 + i * .6, 17)
        b.draw_wrapped(d, value, (895, y - 14), 320, F_SMALL_B, INK, 4)
    progress(d, 9, t / duration, dark=False)
    return im


def scene_squinter(t, duration, map_image):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 10, "Work from video and map together")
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
    d.text((1115, 212), "FULL SCREEN", font=F_SMALL_B, fill=WHITE, anchor="mm")
    roles = ["Pilot: flight safety", "Squinter: real-time review", "IC: clue placement + reports"]
    for i, value in enumerate(roles):
        y = 330 + i * 82
        check(d, (1045, y), t > .5 + i * .4, 16)
        b.draw_wrapped(d, value, (1075, y - 15), 135, F_SMALL_B, WHITE, 3)
    progress(d, 10, t / duration)
    return im


def scene_clue(t, duration, map_image):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 11, "Create a picture waypoint", dark=False)
    # Three-step flow.
    cards = [(45, 150, 405, 630), (460, 150, 820, 630), (875, 150, 1235, 630)]
    for box in cards:
        b.round_rect(d, box, 20, WHITE, "#D8D1C7", 2)
    d.text((225, 185), "1  CAMERA BUTTON", font=F_TINY, fill=ORANGE, anchor="mm")
    d.rectangle((75, 225, 375, 490), fill="#5E7765")
    d.polygon([(75, 445), (170, 350), (255, 405), (375, 300), (375, 490), (75, 490)], fill="#334C3E")
    pulse = 6 * (1 + math.sin(t * 4))
    cx, cy = 335, 450
    d.ellipse((cx - 26 - pulse, cy - 26 - pulse, cx + 26 + pulse, cy + 26 + pulse), outline=ORANGE, width=4)
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=ORANGE)
    d.rounded_rectangle((cx - 14, cy - 8, cx + 14, cy + 12), 4, outline=WHITE, width=3)
    d.ellipse((cx - 6, cy - 3, cx + 6, cy + 9), outline=WHITE, width=3)
    d.text((225, 545), "Capture current frame", font=F_SMALL_B, fill=INK, anchor="mm")

    d.text((640, 185), "2  COMPLETE SUBMIT CLUE", font=F_TINY, fill=ORANGE, anchor="mm")
    fields = [("TITLE", "Possible orange jacket"), ("DESCRIPTION", "Near creek edge"), ("GIMBAL PITCH", "-60°")]
    for i, (label, value) in enumerate(fields):
        y = 230 + i * 95
        b.round_rect(d, (490, y, 790, y + 72), 10, "#F6F2EA", "#D8D1C7", 1)
        d.text((510, y + 11), label, font=F_TINY, fill=ORANGE)
        d.text((510, y + 44), value, font=F_SMALL_B, fill=INK)
    b.round_rect(d, (490, 535, 790, 590), 11, ORANGE)
    d.text((640, 562), "SUBMIT", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((640, 606), "or Mark Local Only", font=F_SMALL_B, fill=ORANGE, anchor="mm")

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
    progress(d, 11, t / duration, dark=False)
    return im


def scene_ready(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 12, "Ready for a squinter-assisted flight")
    items = [
        "Shared local network", "Exact RTMP address", "Correct drone designator",
        "Live video + REC marker", "Position source", "Incident map + clue test",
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
    progress(d, 12, t / duration)
    return im


RENDERERS = [
    scene_title, scene_purpose, scene_network, scene_live_view, scene_designator,
    scene_controller, scene_binding, scene_verify, scene_recording, scene_mine,
    scene_squinter, scene_clue, scene_ready,
]

ADELAY = b.ADELAY_MS


def render_scene(index: int, scene: b.Scene, duration: float, audio: Path,
                 map_image: Image.Image, output: Path, k: float = 1.0) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay={ADELAY}|{ADELAY},apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},afade=t=out:st={max(0, duration - .45):.3f}:d=0.45[a]",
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
        frame = renderer(t * k, duration * k, map_image)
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
    cues = []
    offset = 0.0
    for index, scene in enumerate(SCENES):
        audio = narration_dir / f"{index:02d}_{scene.slug}.aiff"
        video = scenes_dir / f"{index:02d}_{scene.slug}.mp4"
        print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        timings = b.ensure_narration(scene, audio)
        audio_seconds = b.duration_of(audio)
        duration = b.scene_length(scene, audio_seconds)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, map_image, video, k=pacing.animation_scale(scene.min_duration, timings, RATE, duration))
        outputs.append(video)
        cues += captions.timed_cues(offset + b.NARRATION_DELAY, timings)
        offset += duration

    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in outputs))
    final = OUT / "stream-drone-video-to-rid2caltopo.mp4"
    b.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    captions.write_vtt(OUT / "stream-drone-video-to-rid2caltopo.vtt", cues)
    captions.write_transcript(OUT / "stream-drone-video-to-rid2caltopo.transcript.txt", [sc.narration for sc in SCENES])
    scene_title(2.0, SCENES[0].min_duration, map_image).convert("RGB").save(
        OUT / "stream-drone-video-to-rid2caltopo-poster.jpg", quality=88)
    print(final)
    print(f"Total {offset:.1f}s")


if __name__ == "__main__":
    main()
