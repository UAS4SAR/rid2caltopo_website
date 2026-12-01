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
sys.path.insert(0, str(SRC / "_shared"))
import captions  # noqa: E402
import pacing  # noqa: E402

RATE = pacing.RATE_AUGUST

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
        "This guide shows an organization administrator how to configure team drones and connect R I D Two Cal Topo to a Cal Topo Teams account. | This is a one-time configuration process. || It uses up to three places: the Cal Topo website, the R I D Two Cal Topo app, and, optionally, your organization's administration website.",
        10.0,
    ),
    b.Scene(
        "overview",
        "Two parts of one setup",
        "There are two parts to this setup. | First, identify each team drone with its exact Remote I D, pilot callsign, and model, and choose how drones are claimed. | Second, connect an authorized Cal Topo Teams service account, add its tracking Connect Key, and choose the incident map. || Together, these settings turn anonymous broadcasts into useful operational tracks and shared locations. | Personal Cal Topo sign-in is covered in a separate tutorial. Teams credentials remain the organization option.",
        21.0,
    ),
    b.Scene(
        "service_account",
        "Create the API service account",
        "First, on the Cal Topo website, sign in as a Cal Topo Team administrator. || Open Team Admin, then Details. | Create a service account with at least Update permission for the team maps R I D Two Cal Topo will use. | Record the team I D, the credential I D, and the one-time credential secret. | These three values authorize map browsing and track updates, but they do not create Shared Locations.",
        30.0,
    ),
    b.Scene(
        "connect_key",
        "Create the Connect Key",
        "Still on the Cal Topo website, the Team administrator now opens Trackable Devices. || In the Access U R Ls section, select Create New Access U R L. | Cal Topo displays a default Connect Key. Keep that unique default unless the team has a specific reason to change it, then select Create. | The new key now appears in the Connect Key list. | Select its information icon to view the Access U R L Details and the custom-system reporting address.",
        39.0,
    ),
    b.Scene(
        "protect_secret",
        "Protect the team configuration",
        "Before leaving the Cal Topo website, protect what you just created. | The credential secret appears only once, when the service account is created. | Copy it immediately and store the complete team configuration in your organization's approved password manager. | Treat both the credential secret and the Connect Key as sensitive integration values. | The Connect Key is separate from the service-account tuple and does not replace it.",
        24.0,
    ),
    b.Scene(
        "open_settings",
        "Open organization settings",
        "Now switch to the R I D Two Cal Topo app on your phone or tablet. || From the main menu, open Settings. | Under Administration, open R I D Map Entries. On Android, the button reads View or Edit R I D Map Entries. | Settings use Save and Cancel. Changes apply only when you save, and Cancel discards your edits.",
        15.0,
    ),
    b.Scene(
        "team_drones",
        "Add the team drones",
        "In R I D Map Entries, add each team drone. || Enter its exact Remote I D, the pilot callsign, and the drone model. The owner name is optional. | The drone designator is created automatically from the callsign and model, and the organization designator is stored once and applied to every entry. | For an organization device, saving requires an account with the config administrator role, so refresh access if the app reports read-only. || Select Save, or Cancel to discard. | This callsign is filled in for the pilot when they choose Mine or Not Mine.",
        27.0,
    ),
    b.Scene(
        "ownership",
        "Set Drone Ownership",
        "Next, still in Settings, find Organization and operational defaults, and set Drone Ownership. || It decides which detected drones prompt the pilot to claim them. | Choose All detected drones, Drones streaming to this device, or Drones streaming to this device within the same incident. | The choice is saved on the device and takes effect immediately. | For an organization device, a config administrator then distributes it from System Admin, as described at the end of this guide.",
        34.0,
    ),
    b.Scene(
        "credentials",
        "Enter the CalTopo connection settings",
        "Now, scroll to Cal Topo Teams Account in Settings. || Enter the team I D, credential I D, credential secret, and the exact Connect Key from the Connect Key list on the Cal Topo website. | Copy only the key itself, without FLEET, a device I D, or the surrounding Access U R L. | R I D Two Cal Topo places this key in each position-report address, so Cal Topo associates the drone with the team's Shared Locations. | Leave the normal domain as cal topo dot com, then select Save at the bottom of Settings.",
        35.0,
    ),
    b.Scene(
        "select_map",
        "Select the incident map",
        "Now choose the incident map, in R I D Two Cal Topo. || At the top of the display, click the No map chip to open a map. | If you need to switch between Teams and Personal credentials, click the Credentials link. Pick your organization's Teams credentials. | If the team map browser loads, the service-account tuple was entered correctly. | Browse the maps available to the service account and select one of your team's maps. | Confirm that the chosen map name is displayed at the top of the display. | The Connect Key is verified separately, by the live position test.",
        25.0,
    ),
    b.Scene(
        "verify",
        "Verify with a known drone",
        "Before a mission, test the whole setup. || First, on the Cal Topo website, enable the Shared Locations layer on the map. | Then take a known team drone to a safe test area. Powering it on is usually not enough to start its Remote I D broadcast. The pilot usually needs to start the propellers spinning. || In R I D Two Cal Topo, confirm that the expected callsign and model appear, and that the position and timestamp continue updating. | Next, confirm the drone as Mine when the app asks. Nothing is sent to Cal Topo until you do. || Then, on the Cal Topo map, confirm that a shared location appears through the Connect Key, and that a test track reaches the correct incident map and track folder. | If any identity is wrong, stop and correct the mapping before operations.",
        35.0,
    ),
    b.Scene(
        "ready",
        "Configuration complete",
        "Your setup is ready when the team drones are identified, the credential secret is protected, the Connect Key produces a shared location, the correct incident map is selected, and a known-drone test has passed. || Recheck the selected map at the start of every operational period.",
        22.0,
    ),
    b.Scene(
        "share",
        "Make the configuration available to your team",
        "Finally, here is an optional step. | It is available to organizations that have an R Two C Tracker account. If your organization does not, skip this step and configure each device as shown earlier. || On your organization's administration website, a config administrator signs in and opens Organization Configuration. | The administrator pulls the verified Cal Topo credentials and drone list from a connected R I D Two Cal Topo device. | Review what changed, including added, removed, and changed drones and the Drone Ownership setting, then approve and publish it. || New devices join with the organization's enrollment Q R code, scanned on each device with Import Config in the main menu. | Share that code only through your approved secure channel, and enable a secure screen lock on every authorized phone or tablet.",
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
    d.text((90, 382 + rise), "ADMIN TUTORIAL  •  ONE-TIME SETUP", font=F_SMALL_B, fill=ORANGE)
    d.text((90, 425 + rise), "Configure Team Drones", font=F_TITLE, fill=WHITE)
    d.text((90, 500 + rise), "and CalTopo Teams", font=F_H1, fill=CREAM)
    d.text((90, 572 + rise), "IDENTIFY  •  CONNECT  •  VERIFY", font=F_SMALL_B, fill=MUTED)
    return bg


def scene_overview(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 1, "Two parts of one setup")
    cards = [
        (70, "01", "TEAM DRONES", ["Remote ID", "Pilot callsign", "Drone model"]),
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
    d.text((640, 612), "One-time setup in up to three places", font=F_BODY_B, fill=WHITE, anchor="mm")
    d.text((640, 648), "CalTopo website   •   RID2Caltopo app   •   Optional: organization administration website", font=F_SMALL_B, fill=MUTED, anchor="mm")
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
    b.draw_tablet(d, (70, 155, 545, 645), NAVY, WHITE)
    d.text((307, 200), "Settings", font=F_H2, fill=INK, anchor="mm")
    sections = ["Display", "Administration", "Organization and operational defaults", "CalTopo Teams Account"]
    for i, label in enumerate(sections):
        y = 250 + i * 66
        selected = i == 1
        b.round_rect(d, (105, y, 510, y + 52), 10, "#FFF1E7" if selected else "#F2EEE7")
        d.text((130, y + 26), label, font=F_SMALL_B, fill=ORANGE if selected else "#7A827D", anchor="lm")
    b.round_rect(d, (105, 540, 295, 592), 10, "#E8E3DA")
    d.text((200, 566), "Cancel", font=F_SMALL_B, fill=INK, anchor="mm")
    b.round_rect(d, (320, 540, 510, 592), 10, ORANGE)
    d.text((415, 566), "Save", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.line((600, 300, 750, 300), fill=ORANGE, width=5)
    d.polygon([(750, 300), (730, 289), (730, 311)], fill=ORANGE)
    b.round_rect(d, (785, 185, 1205, 590), 22, NAVY)
    d.text((825, 220), "ADMINISTRATION", font=F_TINY, fill=ORANGE)
    d.text((825, 270), "Team drone mappings", font=F_H2, fill=WHITE)
    d.text((825, 315), "Review the current entries or", font=F_SMALL, fill=MUTED)
    d.text((825, 346), "add your team's drones.", font=F_SMALL, fill=MUTED)
    b.round_rect(d, (825, 395, 1165, 482), 14, ORANGE)
    d.text((995, 425), "RID MAP ENTRIES (N)", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((995, 458), "Android: View or Edit", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((995, 520), "SELECT THIS ENTRY", font=F_TINY, fill=GREEN, anchor="mm")
    d.text((995, 556), "Changes apply only when you Save", font=F_TINY, fill=MUTED, anchor="mm")
    progress(d, 5, t / duration, dark=False)
    return im


def scene_team_drones(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 6, "Add the team drones", dark=False)
    b.round_rect(d, (55, 150, 800, 650), 22, WHITE, "#D8D1C7", 2)
    d.text((90, 180), "RID MAP ENTRIES", font=F_TINY, fill=ORANGE)
    field(d, (90, 215, 765, 282), "Organization designator", "NCSSAR")
    d.text((90, 310), "DRONE 1", font=F_TINY, fill="#67736B")
    field(d, (90, 335, 765, 402), "Remote ID *", "1581F6Z9C24BH0036EJL")
    field(d, (90, 420, 415, 487), "Pilot callsign / name *", "1SAR7", accent=True)
    field(d, (440, 420, 765, 487), "Model *", "Mini 4 Pro")
    field(d, (90, 505, 765, 572), "Drone designator (automatic)", "1SAR7min4p", accent=True)
    b.round_rect(d, (90, 595, 400, 635), 8, "#E8E3DA")
    d.text((245, 615), "Cancel", font=F_SMALL_B, fill=INK, anchor="mm")
    b.round_rect(d, (445, 595, 765, 635), 8, ORANGE)
    d.text((605, 615), "Save", font=F_SMALL_B, fill=WHITE, anchor="mm")

    tips = [
        ("REMOTE ID", "Scan or type the exact broadcast identifier"),
        ("PILOT CALLSIGN", "Pre-fills the pilot for Mine / Not Mine"),
        ("MODEL", "Enter a clear drone model"),
        ("DESIGNATOR", "Generated from callsign and model"),
    ]
    for i, (label, copy) in enumerate(tips):
        y = 185 + i * 100
        appear = b.ease((t - .3 - i * .4) / .7)
        check(d, (860, y + 17), appear > .5, 18)
        d.text((895, y), label, font=F_TINY, fill=ORANGE)
        b.draw_wrapped(d, copy, (895, y + 27), 300, F_SMALL_B, INK, 3)
    b.round_rect(d, (840, 560, 1200, 610), 12, NAVY)
    d.text((1020, 585), "ADD EVERY TEAM DRONE", font=F_TINY, fill=WHITE, anchor="mm")
    b.round_rect(d, (840, 620, 1200, 665), 12, GREEN)
    d.text((1020, 642), "ORG DEVICES NEED CONFIG ADMIN TO SAVE", font=F_TINY, fill=WHITE, anchor="mm")
    progress(d, 6, t / duration, dark=False)
    return im


def scene_ownership(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 7, "Set Drone Ownership")
    b.round_rect(d, (60, 150, 760, 645), 22, WHITE)
    d.text((95, 180), "ORGANIZATION AND OPERATIONAL DEFAULTS", font=F_TINY, fill=ORANGE)
    d.text((95, 215), "Drone Ownership", font=F_H2, fill=INK)
    options = ["All detected drones", "Drones streaming to this device", "Drones streaming to this device w/in same incident"]
    sel = 1 if t > 2.5 else 0
    for i, label in enumerate(options):
        y = 285 + i * 92
        chosen = i == sel
        b.round_rect(d, (95, y, 725, y + 70), 12, "#FFF1E7" if chosen else "#F6F2EA", ORANGE if chosen else "#D8D1C7", 3 if chosen else 2)
        d.ellipse((120, y + 22, 146, y + 48), outline=ORANGE if chosen else "#9A948A", width=3)
        if chosen:
            d.ellipse((127, y + 29, 139, y + 41), fill=ORANGE)
        b.draw_wrapped(d, label, (165, y + 21), 540, F_SMALL_B, INK, 3)
    notes = ["Decides which detected drones prompt for ownership", "Saved on this device", "Takes effect immediately",
             "Config administrator distributes it from System Admin"]
    for i, value in enumerate(notes):
        y = 215 + i * 105
        check(d, (815, y), t > .5 + i * .6, 17)
        b.draw_wrapped(d, value, (850, y - 14), 360, F_SMALL_B, WHITE, 4)
    progress(d, 7, t / duration)
    return im


def scene_credentials(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 8, "Enter the CalTopo connection settings")
    b.round_rect(d, (75, 155, 790, 635), 22, WHITE)
    d.text((110, 190), "CALTOPO TEAMS ACCOUNT", font=F_TINY, fill=ORANGE)
    field(d, (110, 220, 755, 282), "Team ID", "TEAM7A")
    field(d, (110, 295, 755, 357), "Credential ID", "CRED9Q")
    field(d, (110, 370, 755, 432), "Credential secret", "", secret=True)
    field(d, (110, 445, 755, 507), "Connect Key", "k7V4mQ2p", accent=True)
    field(d, (110, 520, 755, 582), "Domain and Port", "caltopo.com")
    lock(d, (1010, 320), 1.15)
    d.text((1010, 440), "SECRET MASKED", font=F_H2, fill=ORANGE, anchor="mm")
    d.text((1010, 485), "Enter only on", font=F_BODY_B, fill=WHITE, anchor="mm")
    d.text((1010, 520), "authorized devices", font=F_BODY_B, fill=WHITE, anchor="mm")
    b.round_rect(d, (855, 570, 1165, 625), 12, GREEN)
    d.text((1010, 598), "SAVE  (or Cancel)", font=F_SMALL_B, fill=WHITE, anchor="mm")
    progress(d, 8, t / duration)
    return im


def scene_select_map(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 9, "Open the incident map", dark=False)
    b.round_rect(d, (55, 150, 750, 645), 22, WHITE, "#D8D1C7", 2)
    d.text((90, 182), "RID2CALTOPO:  NO MAP CHIP  >  CREDENTIALS LINK  >  TEAMS", font=F_TINY, fill=ORANGE)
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
    d.text((845, 292), "Map name shown at the top of the display", font=F_SMALL_B, fill=MUTED)
    d.line((845, 330, 1170, 330), fill="#35546B", width=2)
    checks = ["Correct incident", "Correct operational period", "Map name displayed"]
    for i, label in enumerate(checks):
        y = 375 + i * 62
        check(d, (865, y), t > .5 + i * .4, 17)
        d.text((900, y), label, font=F_SMALL_B, fill=WHITE, anchor="lm")
    b.round_rect(d, (835, 540, 1180, 585), 10, GREEN)
    d.text((1007, 562), "TEAMS CREDENTIALS VERIFIED", font=F_TINY, fill=WHITE, anchor="mm")
    d.text((640, 660), "Map browsing verifies the tuple; a live report verifies the Connect Key", font=F_BODY_B, fill=INK, anchor="mm")
    progress(d, 9, t / duration, dark=False)
    return im


def scene_verify(t, duration, map_image):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 10, "Verify with a known drone")
    b.draw_tablet(d, (55, 150, 705, 650), WHITE, WHITE)
    crop = b.fit_cover(map_image, (618, 468), zoom=1.0, pan=(.5, .42))
    im.alpha_composite(crop.convert("RGBA"), (71, 166))
    d = ImageDraw.Draw(im, "RGBA")
    b.draw_flight_track(d, t)
    checks = ["Shared Locations layer on", "Expected callsign + model", "Position and time update", "Confirmed as Mine", "Connect Key location appears", "Track folder receives test"]
    for i, label in enumerate(checks):
        y = 185 + i * 56
        on = t > .4 + i * .42
        check(d, (785, y), on, 18)
        d.text((825, y), label, font=F_BODY_B, fill=WHITE, anchor="lm")
    b.round_rect(d, (760, 520, 1195, 580), 12, NAVY_2, b.AMBER, 2)
    d.text((977, 540), "START THE PROPELLERS SPINNING", font=F_SMALL_B, fill=b.AMBER, anchor="mm")
    d.text((977, 564), "Powering on usually doesn't start the Remote ID broadcast", font=F_TINY, fill=WHITE, anchor="mm")
    b.round_rect(d, (760, 592, 1195, 645), 12, ORANGE)
    d.text((977, 618), "STOP IF THE IDENTITY IS WRONG", font=F_TINY, fill=WHITE, anchor="mm")
    progress(d, 10, t / duration)
    return im


def scene_ready(t, duration, _asset):
    im = b.base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 11, "Configuration complete", dark=False)
    items = [
        "Team drones identified", "Secret stored safely", "Connect Key verified",
        "Incident map selected", "Known-drone test passed", "Recheck each operational period",
    ]
    for i, label in enumerate(items):
        x = 65 + (i % 3) * 405
        y = 180 + (i // 3) * 165
        b.round_rect(d, (x, y, x + 365, y + 125), 20, WHITE, "#D8D1C7", 2)
        check(d, (x + 52, y + 62), t > .25 + i * .28, 22)
        b.draw_wrapped(d, label, (x + 92, y + 37), 235, F_SMALL_B, INK, 4)
    b.round_rect(d, (65, 540, 1215, 640), 20, NAVY)
    d.text((640, 570), "START OF EACH OPERATIONAL PERIOD", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((640, 608), "Confirm the selected map before the first drone launches", font=F_BODY_B, fill=WHITE, anchor="mm")
    progress(d, 11, t / duration, dark=False)
    return im


def scene_share(t, duration, _asset):
    im = b.base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    header(d, 12, "Make the configuration available to your team")
    d.text((60, 143), "OPTIONAL  •  FOR ORGANIZATIONS WITH AN R2C-TRACKER ACCOUNT", font=F_SMALL_B, fill=b.AMBER)
    steps = ["Org Configuration", "Pull from a device", "Review + approve"]
    for i, label in enumerate(steps):
        x = 60 + i * 255
        b.round_rect(d, (x, 175, x + 225, 245), 14, ORANGE if i == 2 else NAVY_2, "#466278", 2)
        d.text((x + 112, 210), label.upper(), font=F_TINY, fill=WHITE, anchor="mm")
        if i < 2:
            d.line((x + 225, 210, x + 252, 210), fill=ORANGE, width=4)
            d.polygon([(x + 252, 210), (x + 240, 202), (x + 240, 218)], fill=ORANGE)
    b.round_rect(d, (60, 280, 790, 640), 22, NAVY_2, "#35546B", 2)
    d.text((95, 312), "PROPOSED CONFIGURATION", font=F_TINY, fill=ORANGE)
    d.text((95, 345), "Nothing is distributed until approved", font=F_H2, fill=WHITE)
    review = ["Added drones", "Removed drones", "Changed drones", "Drone Ownership setting", "Approve and publish"]
    for i, label in enumerate(review):
        y = 415 + i * 42
        check(d, (115, y), t > .5 + i * .35, 14)
        d.text((145, y), label, font=F_SMALL_B, fill=WHITE, anchor="lm")
    # Fictional QR-like artwork; never contains a real enrollment code.
    b.round_rect(d, (850, 280, 1220, 600), 18, WHITE)
    cell = 11
    ox, oy = 905, 305
    for row in range(20):
        for col in range(20):
            finder = ((row < 6 and col < 6) or (row < 6 and col > 13) or (row > 13 and col < 6))
            patterned = ((row * 7 + col * 11 + row * col) % 5) < 2
            if finder or patterned:
                d.rectangle((ox + col * cell, oy + row * cell,
                             ox + (col + 1) * cell - 1, oy + (row + 1) * cell - 1), fill=NAVY)
    d.text((1035, 575), "ENROLLMENT QR  -  FICTIONAL EXAMPLE", font=F_TINY, fill=MUTED, anchor="mm")
    d.text((1035, 625), "Scan on each device: Import Config", font=F_SMALL_B, fill=ORANGE, anchor="mm")
    b.round_rect(d, (850, 175, 1220, 250), 15, NAVY_2, ORANGE, 2)
    d.text((1035, 200), "AUTHORIZED DEVICES ONLY", font=F_TINY, fill=ORANGE, anchor="mm")
    d.text((1035, 228), "Secure screen lock required", font=F_SMALL_B, fill=WHITE, anchor="mm")
    progress(d, 12, t / duration)
    return im


RENDERERS = [
    scene_title, scene_overview, scene_service_account, scene_connect_key, scene_protect_secret,
    scene_open_settings, scene_team_drones, scene_ownership, scene_credentials, scene_select_map,
    scene_verify, scene_ready, scene_share,
]

ADELAY = b.ADELAY_MS


def render_scene(index: int, scene: b.Scene, duration: float, audio: Path,
                 map_image: Image.Image, output: Path, k: float = 1.0) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay={ADELAY}|{ADELAY},apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},afade=t=out:st={max(0,duration-.45):.3f}:d=0.45[a]",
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
    final = OUT / "configure-team-drones-caltopo-teams.mp4"
    b.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    captions.write_vtt(OUT / "configure-team-drones-caltopo-teams.vtt", cues)
    captions.write_transcript(OUT / "configure-team-drones-caltopo-teams.transcript.txt", [sc.narration for sc in SCENES])
    scene_title(2.0, SCENES[0].min_duration, map_image).convert("RGB").save(
        OUT / "configure-team-drones-caltopo-teams-poster.jpg", quality=88)
    print(final)
    print(f"Total {offset:.1f}s")


if __name__ == "__main__":
    main()
