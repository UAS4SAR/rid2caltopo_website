#!/usr/bin/env python3
"""Render the team-drone and CalTopo Teams configuration tutorial."""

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
OUT = BUILD_ROOT / "configure-team-drones-caltopo-teams"  # rendered output; ignored by git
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
GREEN, MUTED, INK = b.GREEN, b.MUTED, b.INK
F_TITLE, F_H1, F_H2 = b.F_TITLE, b.F_H1, b.F_H2
F_BODY, F_BODY_B = b.F_BODY, b.F_BODY_B
F_SMALL, F_SMALL_B, F_TINY = b.F_SMALL, b.F_SMALL_B, b.F_TINY


SCENES = [
    b.Scene(
        "title",
        "Configure Team Drones and CalTopo Teams",
        "This guide shows an organization administrator how to configure team drones and connect R I D Two Cal Topo to a Cal Topo Teams account.",
        10.0,
    ),
    b.Scene(
        "overview",
        "Two parts of one setup",
        "First, identify each team drone with its exact Remote I D, pilot callsign, and model. Second, connect an authorized Cal Topo Teams service account, add its tracking Connect Key, and choose the incident map. Together, these settings turn anonymous broadcasts into useful operational tracks and shared locations.",
        21.0,
    ),
    b.Scene(
        "service_account",
        "Create the API service account",
        "A Cal Topo Team administrator starts in Team Admin and Details. Create a service account with at least Update permission for the team maps R I D Two Cal Topo will use. Record the team I D, credential I D, and one-time credential secret. These three values authorize map browsing and track updates, but they do not create Shared Locations.",
        30.0,
    ),
    b.Scene(
        "connect_key",
        "Create the Connect Key",
        "Next, the Cal Topo Team administrator opens Trackable Devices. In the Access U R Ls section, select Create New Access U R L. Cal Topo displays a default Connect Key. Keep that unique default unless the team has a specific reason to change it, then select Create. The new key now appears in the Connect Key list. Select its information icon to view the Access U R L Details and the custom-system reporting address.",
        39.0,
    ),
    b.Scene(
        "protect_secret",
        "Protect the team configuration",
        "The credential secret appears only once when the Cal Topo service account is created. Copy it immediately and store the complete team configuration in your organization's approved password manager. Treat both the credential secret and Connect Key as sensitive integration values. The Connect Key is separate from the service-account tuple and does not replace it.",
        24.0,
    ),
    b.Scene(
        "open_settings",
        "Open organization settings",
        "Open Settings in your R I D Two Cal Topo app. In Organization and R I D Map, select the View or Edit R I D Map Entries button.",
        15.0,
    ),
    b.Scene(
        "team_drones",
        "Add the team drones",
        "Enter the organization's designator. Add each team drone by specifying its exact Remote I D, pilot callsign, and drone description. The drone designator is created automatically from the callsign and drone description. When every entry validates, select Save. Then scroll down to Cal Topo Teams Account.",
        27.0,
    ),
    b.Scene(
        "credentials",
        "Enter the CalTopo connection settings",
        "In Cal Topo Teams Account, enter the team I D, credential I D, credential secret, and the exact Connect Key from Cal Topo's Connect Key list. Copy only the key itself, without FLEET, a device I D, or the surrounding Access U R L. R I D Two Cal Topo places this key in each position-report address so Cal Topo associates the drone with the team's Shared Locations. Leave the normal domain as cal topo dot com, then select Save.",
        35.0,
    ),
    b.Scene(
        "select_map",
        "Select the incident map",
        "Choose Connect to Cal Topo Map. If the team map browser loads, the service-account tuple was entered correctly. Browse the maps available to the service account and select one of your team's maps. Confirm that the chosen map name and map I D are displayed. The Connect Key is verified separately by the live position test.",
        25.0,
    ),
    b.Scene(
        "verify",
        "Verify with a known aircraft",
        "Before a mission, enable the Shared Locations layer and power on a known team aircraft in a safe test area. Confirm that R I D Two Cal Topo shows the expected callsign and model, the position and timestamp continue updating, a shared location appears through the Connect Key, and a test track reaches the correct incident map and track folder. If any identity is wrong, stop and correct the mapping before operations.",
        35.0,
    ),
    b.Scene(
        "ready",
        "Configuration complete",
        "Your setup is ready when the team drones are identified, the credential secret is protected, the Connect Key produces a shared location, the correct incident map is selected, and a known-aircraft test has passed. Recheck the selected map at the start of every operational period.",
        22.0,
    ),
    b.Scene(
        "share",
        "Make the configuration available to your team",
        "Before installing an organization configuration, enable a secure screen lock on every authorized phone or tablet. Then open Settings, Developer Tools, and Export Org Config. Share the generated Q R code or token only through your organization's approved secure channel. After import, R I D Two Cal Topo requires the device owner to authenticate with a biometric, passcode, P I N, pattern, or password whenever organization access is locked.",
        34.0,
    ),
]


def header(draw: ImageDraw.ImageDraw, index: int, title: str, dark=True):
    color = WHITE if dark else INK
    draw.text((60, 35), "RID2Caltopo  •  ADMIN GUIDE", font=F_SMALL_B, fill=ORANGE)
    draw.text((60, 75), title, font=F_H1, fill=color)
    draw.text((1218, 44), f"{index + 1:02d} / {len(SCENES):02d}", font=F_SMALL_B,
              fill=MUTED if dark else NAVY_2, anchor="ra")


def progress(draw: ImageDraw.ImageDraw, index: int, p: float, dark=True):
    x0, x1, y = 60, 1220, 686
    draw.rounded_rectangle((x0, y, x1, y + 5), 3, fill="#345064" if dark else "#D9D3C8")
    total = (index + b.clamp(p)) / len(SCENES)
    draw.rounded_rectangle((x0, y, x0 + (x1 - x0) * total, y + 5), 3, fill=ORANGE)


def check(draw, center, enabled=True, radius=22):
    cx, cy = center
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                 fill=GREEN if enabled else "#536B7B")
    if enabled:
        draw.line((cx - 10, cy, cx - 2, cy + 9, cx + 12, cy - 10), fill=WHITE, width=4)


def lock(draw, center, scale=1.0):
    cx, cy = center
    s = scale
    draw.rounded_rectangle((cx - 48*s, cy - 15*s, cx + 48*s, cy + 70*s), radius=int(12*s), fill=ORANGE)
    draw.arc((cx - 34*s, cy - 62*s, cx + 34*s, cy + 14*s), 180, 360, fill=WHITE, width=max(3, int(10*s)))
    draw.ellipse((cx - 8*s, cy + 12*s, cx + 8*s, cy + 28*s), fill=NAVY)
    draw.rectangle((cx - 4*s, cy + 24*s, cx + 4*s, cy + 43*s), fill=NAVY)


def field(draw, box, label, value, secret=False, accent=False):
    x0, y0, x1, y1 = box
    b.round_rect(draw, box, 10, WHITE, ORANGE if accent else "#D8D1C7", 2)
    draw.text((x0 + 14, y0 + 8), label.upper(), font=F_TINY, fill=ORANGE if accent else "#69756D")
    shown = "••••••••••••••••" if secret else value
    draw.text((x0 + 14, y0 + 33), shown, font=F_SMALL_B, fill=INK)


def scene_title(t, duration, map_image):
    bg = b.fit_cover(map_image, zoom=1.05 + .02 * b.clamp(t / duration), pan=(.5, .42)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (8, 27, 41, 175)))
    d = ImageDraw.Draw(bg, "RGBA")
    rise = 25 * (1 - b.ease(t / 1.1))
    b.round_rect(d, (55, 348 + rise, 970, 620 + rise), 24, (10, 31, 47, 226))
    d.text((90, 382 + rise), "ADMIN TUTORIAL", font=F_SMALL_B, fill=ORANGE)
    d.text((90, 425 + rise), "Configure Team Drones", font=F_TITLE, fill=WHITE)
    d.text((90, 500 + rise), "and CalTopo Teams", font=F_H1, fill=CREAM)
    d.text((90, 572 + rise), "IDENTIFY  •  CONNECT  •  VERIFY", font=F_SMALL_B, fill=MUTED)
    return bg


def scene_overview(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 1, "Two parts of one setup")
    cards = [
        (70, "01", "TEAM DRONES", ["Remote ID", "Pilot callsign", "Aircraft model"]),
        (685, "02", "CALTOPO TEAMS", ["Service account", "Tracking Connect Key", "Incident map"]),
    ]
    for idx, (x, num, title, lines) in enumerate(cards):
        appear = b.ease((t - idx * .35) / .8)
        yy = 175 + int(25 * (1 - appear))
        b.round_rect(d, (x, yy, x + 525, yy + 400), 24, NAVY_2, "#35546B", 2)
        d.text((x + 32, yy + 28), num, font=F_H2, fill=ORANGE)
        d.text((x + 105, yy + 35), title, font=F_H2, fill=WHITE)
        for j, line in enumerate(lines):
            cy = yy + 125 + j * 72
            check(d, (x + 54, cy), True, 18)
            d.text((x + 88, cy), line, font=F_BODY_B, fill=CREAM, anchor="lm")
    d.text((640, 620), "Known broadcasts become recognizable operational tracks", font=F_BODY_B, fill=WHITE, anchor="mm")
    progress(d, 1, t / duration)
    return im


def scene_service_account(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 2, "Create the API service account", dark=False)
    b.round_rect(d, (60, 155, 780, 640), 22, WHITE, "#D8D1C7", 2)
    d.rectangle((60, 155, 780, 212), fill="#EDE8DF")
    d.text((420, 184), "CalTopo Team Admin", font=F_SMALL_B, fill=INK, anchor="mm")
    tabs = [(95, "Members"), (230, "Details"), (350, "Maps")]
    for x, label in tabs:
        d.text((x, 245), label, font=F_SMALL_B, fill=ORANGE if label == "Details" else "#77817A")
    d.line((225, 270, 310, 270), fill=ORANGE, width=4)
    d.text((95, 310), "SERVICE ACCOUNTS", font=F_TINY, fill="#657169")
    b.round_rect(d, (95, 345, 745, 440), 14, "#F6F2EA", "#D8D1C7", 1)
    d.text((120, 368), "RID2Caltopo Field Devices", font=F_BODY_B, fill=INK)
    d.text((120, 406), "Approved team-map access", font=F_SMALL, fill="#5D6961")
    b.round_rect(d, (95, 485, 745, 550), 12, ORANGE)
    d.text((420, 517), "CREATE SERVICE ACCOUNT", font=F_SMALL_B, fill=WHITE, anchor="mm")

    steps = ["Open Team Admin", "Select Details", "Create service account", "Grant UPDATE access"]
    for i, value in enumerate(steps):
        y = 200 + i * 82
        on = t > .5 + i * .45
        check(d, (860, y), on, 19)
        d.text((900, y), value, font=F_BODY_B, fill=INK, anchor="lm")
    b.round_rect(d, (835, 545, 1205, 625), 16, NAVY)
    d.text((1020, 570), "SERVICE-ACCOUNT TUPLE", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1020, 600), "Team ID • Credential ID • Secret", font=F_SMALL_B, fill=WHITE, anchor="mm")
    progress(d, 2, t / duration, dark=False)
    return im


def scene_connect_key(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 3, "Create the Connect Key", dark=False)
    b.round_rect(d, (55, 145, 800, 650), 22, WHITE, "#D8D1C7", 2)
    d.rectangle((55, 145, 800, 205), fill="#EDE8DF")
    d.text((425, 175), "CalTopo Team Admin  ›  Trackable Devices", font=F_SMALL_B,
           fill=INK, anchor="mm")
    d.text((95, 245), "ACCESS URLS", font=F_TINY, fill="#657169")
    b.round_rect(d, (95, 275, 755, 340), 12, ORANGE)
    d.text((425, 307), "CREATE NEW ACCESS URL", font=F_SMALL_B, fill=WHITE, anchor="mm")
    b.round_rect(d, (95, 375, 755, 535), 15, "#F6F2EA", "#D8D1C7", 1)
    d.text((125, 405), "CREATE NEW ACCESS URL", font=F_TINY, fill=ORANGE)
    field(d, (125, 430, 725, 495), "Default Connect Key", "k7V4mQ2p", accent=True)
    b.round_rect(d, (545, 555, 755, 615), 11, GREEN)
    d.text((650, 585), "CREATE", font=F_SMALL_B, fill=WHITE, anchor="mm")

    d.line((830, 245, 830, 610), fill="#D8D1C7", width=2)
    d.text((865, 185), "AFTER CREATE", font=F_TINY, fill=ORANGE)
    b.round_rect(d, (860, 220, 1210, 315), 14, NAVY)
    d.text((890, 247), "CONNECT KEY LIST", font=F_TINY, fill=ORANGE)
    d.text((890, 282), "k7V4mQ2p", font=F_BODY_B, fill=WHITE)
    d.ellipse((1152, 266, 1184, 298), outline=ORANGE, width=3)
    d.text((1168, 282), "i", font=F_SMALL_B, fill=ORANGE, anchor="mm")
    d.text((1035, 355), "Select the information icon", font=F_SMALL_B, fill=INK, anchor="mm")
    d.text((1035, 385), "to view Access URL Details", font=F_SMALL, fill="#5D6961", anchor="mm")
    b.round_rect(d, (860, 425, 1210, 590), 14, "#FFF1E7", ORANGE, 2)
    d.text((890, 455), "CUSTOM SYSTEM", font=F_TINY, fill=ORANGE)
    d.text((890, 490), "…/position/report/", font=F_SMALL_B, fill=INK)
    d.text((890, 525), "k7V4mQ2p", font=F_BODY_B, fill=ORANGE)
    d.text((890, 560), "?id={DEVICE ID}&lat=…", font=F_SMALL, fill="#5D6961")
    progress(d, 3, t / duration, dark=False)
    return im


def scene_protect_secret(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 4, "Protect the team configuration")
    lock(d, (260, 360), 1.5)
    d.text((260, 535), "SHOWN ONCE", font=F_H2, fill=ORANGE, anchor="mm")
    b.round_rect(d, (500, 165, 1205, 590), 22, NAVY_2, "#35546B", 2)
    d.text((545, 205), "CALTOPO TEAMS TUPLE", font=F_TINY, fill=ORANGE)
    field(d, (545, 235, 1160, 295), "Team ID", "TEAM7A", accent=True)
    field(d, (545, 310, 1160, 370), "Credential ID", "CRED9Q", accent=True)
    field(d, (545, 385, 1160, 445), "Credential secret", "", secret=True, accent=True)
    field(d, (545, 460, 1160, 520), "Connect Key", "k7V4mQ2p", accent=True)
    d.text((545, 552), "Store the complete configuration in the approved password manager", font=F_SMALL_B, fill=GREEN)
    d.text((545, 580), "Connect Key and service-account tuple are separate", font=F_SMALL, fill=MUTED)
    progress(d, 4, t / duration)
    return im


def scene_open_settings(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 5, "Open organization settings", dark=False)
    # Simplified app device and settings list.
    b.draw_tablet(d, (70, 155, 545, 645), NAVY, WHITE)
    d.text((307, 200), "Settings", font=F_H2, fill=INK, anchor="mm")
    sections = ["Organization / RID Map", "CalTopo Teams Account", "Tracker Coordination", "Traffic Safety"]
    for i, label in enumerate(sections):
        y = 265 + i * 78
        selected = i < 2
        b.round_rect(d, (105, y, 510, y + 58), 10, "#FFF1E7" if selected else "#F2EEE7")
        d.text((130, y + 29), label, font=F_SMALL_B, fill=ORANGE if selected else "#7A827D", anchor="lm")
    d.line((600, 300, 750, 300), fill=ORANGE, width=5)
    d.polygon([(750, 300), (730, 289), (730, 311)], fill=ORANGE)
    b.round_rect(d, (785, 185, 1205, 570), 22, NAVY)
    d.text((825, 220), "ORGANIZATION / RID MAP", font=F_TINY, fill=ORANGE)
    d.text((825, 270), "Team aircraft mappings", font=F_H2, fill=WHITE)
    d.text((825, 315), "Review the current entries or", font=F_SMALL, fill=MUTED)
    d.text((825, 346), "add your team's drones.", font=F_SMALL, fill=MUTED)
    b.round_rect(d, (825, 405, 1165, 492), 14, ORANGE)
    d.text((995, 435), "VIEW OR EDIT", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((995, 468), "RID MAP ENTRIES", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((995, 535), "SELECT THIS BUTTON", font=F_TINY, fill=GREEN, anchor="mm")
    progress(d, 5, t / duration, dark=False)
    return im


def scene_team_drones(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 6, "Add the team drones", dark=False)
    b.round_rect(d, (55, 150, 800, 650), 22, WHITE, "#D8D1C7", 2)
    d.text((90, 180), "RID MAP ENTRIES", font=F_TINY, fill=ORANGE)
    field(d, (90, 215, 765, 282), "Organization designator", "NCSSAR")
    d.text((90, 310), "AIRCRAFT 1", font=F_TINY, fill="#67736B")
    field(d, (90, 335, 765, 402), "Remote ID", "1581F6Z9C24BH0036EJL")
    field(d, (90, 420, 415, 487), "Pilot callsign", "1SAR7", accent=True)
    field(d, (440, 420, 765, 487), "Drone description", "Mini 4 Pro")
    field(d, (90, 505, 765, 572), "Drone designator", "1SAR7min4p", accent=True)
    b.round_rect(d, (90, 595, 765, 630), 8, "#EAF8F1")
    d.text((427, 612), "ENTRY VALID", font=F_TINY, fill=GREEN, anchor="mm")

    tips = [
        ("REMOTE ID", "Scan or type the exact broadcast identifier"),
        ("CALLSIGN", "Use the agency pilot callsign, such as 1SAR7"),
        ("DESCRIPTION", "Enter a clear drone description"),
        ("DESIGNATOR", "Generated from callsign and drone description"),
    ]
    for i, (label, copy) in enumerate(tips):
        y = 185 + i * 105
        appear = b.ease((t - .3 - i * .4) / .7)
        check(d, (860, y + 17), appear > .5, 18)
        d.text((895, y), label, font=F_TINY, fill=ORANGE)
        b.draw_wrapped(d, copy, (895, y + 27), 300, F_SMALL_B, INK, 3)
    b.round_rect(d, (840, 560, 1200, 610), 12, NAVY)
    d.text((1020, 585), "ADD EVERY TEAM AIRCRAFT", font=F_TINY, fill=WHITE, anchor="mm")
    b.round_rect(d, (840, 620, 1200, 665), 12, GREEN)
    d.text((1020, 642), "SAVE • THEN SCROLL DOWN", font=F_TINY, fill=WHITE, anchor="mm")
    progress(d, 6, t / duration, dark=False)
    return im


def scene_credentials(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 7, "Enter the CalTopo connection settings")
    b.round_rect(d, (75, 155, 790, 635), 22, WHITE)
    d.text((110, 190), "CALTOPO TEAMS ACCOUNT", font=F_TINY, fill=ORANGE)
    field(d, (110, 220, 755, 282), "Team ID", "TEAM7A")
    field(d, (110, 295, 755, 357), "Credential ID", "CRED9Q")
    field(d, (110, 370, 755, 432), "Credential secret", "", secret=True)
    field(d, (110, 445, 755, 507), "Connect Key", "k7V4mQ2p", accent=True)
    field(d, (110, 520, 755, 582), "Domain", "caltopo.com")
    lock(d, (1010, 320), 1.15)
    d.text((1010, 440), "SECRET MASKED", font=F_H2, fill=ORANGE, anchor="mm")
    d.text((1010, 485), "Enter only on", font=F_BODY_B, fill=WHITE, anchor="mm")
    d.text((1010, 520), "authorized devices", font=F_BODY_B, fill=WHITE, anchor="mm")
    b.round_rect(d, (855, 570, 1165, 625), 12, GREEN)
    d.text((1010, 598), "SAVE SETTINGS", font=F_SMALL_B, fill=WHITE, anchor="mm")
    progress(d, 7, t / duration)
    return im


def scene_select_map(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 8, "Select the incident map", dark=False)
    b.round_rect(d, (55, 150, 750, 645), 22, WHITE, "#D8D1C7", 2)
    d.text((90, 182), "TEAM MAPS", font=F_TINY, fill=ORANGE)
    rows = [
        ("▸", "NCSSAR Team", "Team"),
        ("▾", "Active Incidents", "Folder"),
        ("", "   Bowman SAR 2026", "Map"),
        ("", "   Training Maps", "Folder"),
        ("", "Archive", "Folder"),
    ]
    for i, (icon, label, kind) in enumerate(rows):
        y = 225 + i * 70
        selected = "Bowman" in label
        b.round_rect(d, (90, y, 715, y + 52), 10, "#FFF1E7" if selected else "#F6F2EA")
        d.text((110, y + 26), icon, font=F_SMALL_B, fill=ORANGE, anchor="lm")
        d.text((145, y + 26), label, font=F_SMALL_B, fill=INK, anchor="lm")
        d.text((685, y + 26), kind.upper(), font=F_TINY, fill=ORANGE if selected else "#758078", anchor="rm")
    b.round_rect(d, (805, 165, 1210, 590), 22, NAVY)
    d.text((845, 202), "CONNECTED MAP", font=F_TINY, fill=ORANGE)
    d.text((845, 245), "Bowman SAR 2026", font=F_H2, fill=WHITE)
    d.text((845, 292), "Map ID  •  MAP7Q2", font=F_SMALL_B, fill=MUTED)
    d.line((845, 330, 1170, 330), fill="#35546B", width=2)
    checks = ["Correct incident", "Correct operational period", "Map ID displayed"]
    for i, label in enumerate(checks):
        y = 375 + i * 62
        check(d, (865, y), t > .5 + i * .4, 17)
        d.text((900, y), label, font=F_SMALL_B, fill=WHITE, anchor="lm")
    b.round_rect(d, (835, 540, 1180, 585), 10, GREEN)
    d.text((1007, 562), "TEAMS CREDENTIALS VERIFIED", font=F_TINY, fill=WHITE, anchor="mm")
    d.text((640, 660), "Map browsing verifies the tuple; a live report verifies the Connect Key", font=F_BODY_B, fill=INK, anchor="mm")
    progress(d, 8, t / duration, dark=False)
    return im


def scene_verify(t, duration, map_image):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 9, "Verify with a known aircraft")
    b.draw_tablet(d, (55, 150, 705, 650), WHITE, WHITE)
    crop = b.fit_cover(map_image, (618, 468), zoom=1.0, pan=(.5, .42))
    im.alpha_composite(crop.convert("RGBA"), (71, 166))
    d = ImageDraw.Draw(im, "RGBA")
    # Accumulating track: each completed update leaves a vertex behind.
    path = [(225, 475), (280, 438), (338, 454), (397, 396), (455, 420), (518, 350), (575, 382)]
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
    checks = ["Expected callsign + model", "Position and time update", "Shared Locations enabled", "Connect Key location appears", "Track folder receives test"]
    for i, label in enumerate(checks):
        y = 205 + i * 72
        on = t > .4 + i * .42
        check(d, (785, y), on, 18)
        d.text((825, y), label, font=F_BODY_B, fill=WHITE, anchor="lm")
    b.round_rect(d, (760, 585, 1195, 640), 12, ORANGE)
    d.text((977, 612), "STOP IF THE IDENTITY IS WRONG", font=F_TINY, fill=WHITE, anchor="mm")
    progress(d, 9, t / duration)
    return im


def scene_ready(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 10, "Configuration complete", dark=False)
    items = [
        "Team drones identified", "Secret stored safely", "Connect Key verified",
        "Incident map selected", "Known-aircraft test passed", "Recheck each operational period",
    ]
    for i, label in enumerate(items):
        x = 65 + (i % 3) * 405
        y = 180 + (i // 3) * 165
        b.round_rect(d, (x, y, x + 365, y + 125), 20, WHITE, "#D8D1C7", 2)
        check(d, (x + 52, y + 62), t > .25 + i * .28, 22)
        b.draw_wrapped(d, label, (x + 92, y + 37), 235, F_SMALL_B, INK, 4)
    b.round_rect(d, (65, 540, 1215, 640), 20, NAVY)
    d.text((640, 570), "START OF EACH OPERATIONAL PERIOD", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((640, 608), "Confirm the selected map before the first aircraft launches", font=F_BODY_B, fill=WHITE, anchor="mm")
    progress(d, 10, t / duration, dark=False)
    return im


def scene_share(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 11, "Make the configuration available to your team")
    steps = ["Settings", "Developer Tools", "Export Org Config"]
    for i, label in enumerate(steps):
        x = 70 + i * 255
        b.round_rect(d, (x, 185, x + 220, 255), 14, ORANGE if i == 2 else NAVY_2, "#466278", 2)
        d.text((x + 110, 220), label.upper(), font=F_TINY, fill=WHITE, anchor="mm")
        if i < 2:
            d.line((x + 220, 220, x + 250, 220), fill=ORANGE, width=4)
            d.polygon([(x + 250, 220), (x + 238, 212), (x + 238, 228)], fill=ORANGE)

    b.round_rect(d, (70, 305, 750, 610), 22, NAVY_2, "#35546B", 2)
    d.text((110, 342), "EXPORT ORG CONFIG", font=F_H2, fill=WHITE)
    d.text((110, 392), "Packages the RID map and CalTopo configuration", font=F_SMALL, fill=MUTED)
    share_checks = ["Generate a QR code or token", "Share through an approved secure channel", "Authorized team members import once"]
    for i, label in enumerate(share_checks):
        y = 455 + i * 52
        check(d, (125, y), t > .5 + i * .35, 16)
        d.text((160, y), label, font=F_SMALL_B, fill=WHITE, anchor="lm")

    # Deliberately fictional QR-like artwork; never contains a real config token.
    b.round_rect(d, (875, 300, 1175, 600), 18, WHITE)
    cell = 12
    ox, oy = 905, 330
    for row in range(20):
        for col in range(20):
            finder = ((row < 6 and col < 6) or (row < 6 and col > 13) or (row > 13 and col < 6))
            patterned = ((row * 7 + col * 11 + row * col) % 5) < 2
            if finder or patterned:
                d.rectangle((ox + col * cell, oy + row * cell,
                             ox + (col + 1) * cell - 1, oy + (row + 1) * cell - 1), fill=NAVY)
    d.text((1025, 625), "FICTIONAL EXAMPLE", font=F_TINY, fill=MUTED, anchor="mm")
    b.round_rect(d, (820, 180, 1205, 255), 15, (244, 123, 32, 45), ORANGE, 2)
    d.text((1012, 205), "AUTHORIZED DEVICES ONLY", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1012, 232), "Screen lock + app authentication required", font=F_SMALL_B, fill=WHITE, anchor="mm")
    progress(d, 11, t / duration)
    return im


RENDERERS = [
    scene_title, scene_overview, scene_service_account, scene_connect_key, scene_protect_secret,
    scene_open_settings, scene_team_drones, scene_credentials, scene_select_map,
    scene_verify, scene_ready, scene_share,
]


def render_scene(index: int, scene: b.Scene, duration: float, audio: Path,
                 map_image: Image.Image, output: Path) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay=550|550,apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},afade=t=out:st={max(0,duration-.45):.3f}:d=0.45[a]",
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
        print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        b.make_narration(scene, audio)
        duration = max(scene.min_duration, b.duration_of(audio) + 1.5)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, map_image, video)
        outputs.append(video)

    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in outputs))
    final = OUT / "configure-team-drones-caltopo-teams.mp4"
    b.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    print(final)


if __name__ == "__main__":
    main()
