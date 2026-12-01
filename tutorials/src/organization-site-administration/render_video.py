#!/usr/bin/env python3
"""Render the narrated R2C Tracker organization-administration tutorial."""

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
OUT = BUILD_ROOT / "organization-site-administration"  # rendered output; ignored by git
sys.path.insert(0, str(SRC / "dronescout-bridge-setup"))

from render_video import (  # noqa: E402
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
    draw_wrapped,
    duration_of,
    ease,
    ensure_narration,
    ADELAY_MS,
    NARRATION_DELAY,
    scene_length,
    fade_value,
    round_rect,
    run,
)

sys.path.insert(0, str(SRC / "_shared"))
import captions  # noqa: E402
import pacing  # noqa: E402

RATE = pacing.RATE_AUGUST


@dataclass(frozen=True)
class Scene:
    slug: str
    title: str
    narration: str
    min_duration: float


SCENES = [
    Scene(
        "title",
        "Administer your organization",
        "This field guide introduces an organization's R Two C Tracker administration site and the setup process for a new site administrator. | It covers account activation, organization configuration, privacy and retention, service status, member roles, device enrollment, and flight records. || Use demonstration information during training, and keep real credentials and invitation links private.",
        22.0,
    ),
    Scene(
        "invitation",
        "Receive the administrator invitation",
        "The R Two C Tracker platform administrator creates the organization and identifies its primary site administrator. | The administrator receives an activation email at the approved organization address. || Open the invitation in your email promptly. Activation links are single use and normally expire after seven days. | If the name, organization designator, or email address is wrong, stop and contact the platform administrator before activating.",
        24.0,
    ),
    Scene(
        "activate",
        "Activate the administrator account",
        "Selecting the link in the email opens the activation page in your web browser. || The page displays the organization designator and the exact invited email address. | Verify that address with Google or Microsoft, whichever the page offers, or create an R Two C Tracker password of at least twelve characters. | Activation confirms that you are authorized to enable the organization's account.",
        24.0,
    ),
    Scene(
        "sign_in",
        "Sign in at the organization page",
        "After activation, use a web browser to sign in at R Two C dash Tracker dot com. Add a slash and your organization designator. | The organization directory can also take you there. | Use the same approved Google or Microsoft identity, or your R Two C password. || The administration page shows the organization name, designator, and signed-in administrator, so you can verify that you are working in the correct organization before making changes. | From Administration home, you can open Organization Configuration, Flight Records, Members and roles, Enrollment authorizations, and the Audit trail.",
        32.0,
    ),
    Scene(
        "status",
        "Review service status and usage",
        "Now, stay on Administration home. || The Service Status panel shows the organization's account state, provisioning, and plan. | Organization owners and billing administrators also see streaming utilization in viewer-hours and the historical account activity. | Review them before and during an operational period. Then decide who receives the video requester role, and coordinate when streaming serves the team's priorities. || For plan and billing questions, see the managed pilot page on the R I D Two Cal Topo website, or contact U A S four S A R.",
        34.0,
    ),
    Scene(
        "config",
        "Review and publish the organization configuration",
        "Next, open Organization Configuration from Administration home. || A config administrator can pull the verified Cal Topo credentials and drone list from a connected R I D Two Cal Topo device. | Nothing is distributed until you review and approve it. || Check the added, removed, and changed drones and the Drone Ownership setting. Add optional release notes, and select Approve and publish. | Published history lets you restore an earlier configuration.",
        30.0,
    ),
    Scene(
        "privacy",
        "Set privacy and retention",
        "On the same page, find Privacy and Retention. || The organization owner chooses whether flight records are restricted to authenticated users or publicly visible. | The owner also sets the notification email and the retention periods for flight records and raw logs. | Restricted visibility is the safer default. || These are organization-owned policies, and the platform administrator cannot view the organization's flight records or logs.",
        26.0,
    ),
    Scene(
        "members",
        "Invite members and delegate roles",
        "Now open Members and roles to add approved personnel. || Enter the member's name and exact email address, then grant only the roles required for the job. || Billing administrators monitor usage and service status. | Config administrators manage organization configuration. | User administrators manage members and enrollment. | Records administrators manage flight records, and records viewers have read access. | Video requesters may request pilot-authorized streams. || Pending members activate by signing in with the exact invited address, using Google or Microsoft. | A member record can also hold pilot qualifications, including the R P I C callsign.",
        36.0,
    ),
    Scene(
        "enrollment",
        "Create device-enrollment QR codes",
        "Return to Administration home to create the drone-team enrollment Q R code for field devices. || Choose an access mode. | Closed means a newly enrolled device also needs an authorized member to sign in. | Open means anyone holding the current code can enroll. || Set a clear label, a short validity period, and a limit on device enrollments. | The code contains a signed, expiring, and revocable enrollment capability. | It does not contain administrator passwords, F A A credentials, or an unrestricted tracker upload secret. || Only one code is active at a time, so replacing it supersedes earlier copies. | Revoke the code if it may have escaped your control. | Enrollment authorizations manages tablets and lost-device reauthentication.",
        44.0,
    ),
    Scene(
        "records",
        "Manage flight records",
        "Now open Flight Records. Organization owners and records administrators can use it. || Use it to review incident and training flights, export organization records, import a legacy archive, and archive or restore records. | Treat exports as organization records, and store them according to policy. | Verify the organization and date range before importing or sharing them.",
        23.0,
    ),
    Scene(
        "operations",
        "Use operational access deliberately",
        "Finally, think about how the site fits into field operations. || The administration site controls who can manage the organization, but field authority stays with the field team. | Site administrators decide who receives the video requester role, and should coordinate when streaming serves the operation. || A requester may ask to view an active stream. | But video does not leave the field device until the pilot approves that request in R I D Two Cal Topo. || Review roles before each operational period, and remove access that is no longer needed. | The audit trail records administrative and operational events.",
        28.0,
    ),
    Scene(
        "checklist",
        "New administrator checklist",
        "Before the first operation, confirm each of these items. || Confirm the organization identity and notification email. | Review privacy and retention. | Check the service status, streaming utilization, and recent account activity. | Publish the organization configuration after reviewing it. || Add named members with least-privilege roles, and give the video requester role only to people responsible for coordinating streams. | Create a short-lived enrollment code for the correct devices, then revoke it when enrollment is complete. | Finally, verify that flight-record and video access match your organization's policy. || Your R Two C Tracker site is now ready for controlled field use.",
        32.0,
    ),
]


def add_header(draw: ImageDraw.ImageDraw, index: int, title: str, dark: bool = True) -> None:
    color = WHITE if dark else INK
    draw.text((60, 35), "R2C TRACKER  •  ADMIN GUIDE", font=F_SMALL_B, fill=ORANGE)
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


def browser_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    x0, y0, x1, y1 = box
    round_rect(draw, box, 20, WHITE, "#D8D1C7", 2)
    draw.rectangle((x0, y0, x1, y0 + 48), fill="#ECE7DE")
    for offset, color in ((22, "#F16D64"), (48, "#F6BD4F"), (74, "#58C36A")):
        draw.ellipse((x0 + offset, y0 + 16, x0 + offset + 14, y0 + 30), fill=color)
    draw.text(((x0 + x1) / 2, y0 + 24), title, font=F_SMALL_B, fill=INK, anchor="mm")


def check(draw: ImageDraw.ImageDraw, x: int, y: int, active: bool = True) -> None:
    draw.ellipse((x - 17, y - 17, x + 17, y + 17), fill=GREEN if active else "#526A7A")
    if active:
        draw.line((x - 8, y, x - 1, y + 8, x + 11, y - 10), fill=WHITE, width=4)


def field(draw: ImageDraw.ImageDraw, x: int, y: int, width: int, label: str, value: str) -> None:
    draw.text((x, y), label.upper(), font=F_TINY, fill="#61737F")
    round_rect(draw, (x, y + 22, x + width, y + 70), 8, WHITE, "#C6D1D7", 2)
    draw.text((x + 14, y + 46), value, font=F_SMALL_B, fill=INK, anchor="lm")


def admin_shell(draw: ImageDraw.ImageDraw, title: str, active: str | None) -> None:
    round_rect(draw, (55, 145, 1225, 650), 20, "#EEF3F6", "#9DB0BC", 2)
    round_rect(draw, (75, 165, 1205, 245), 14, NAVY)
    draw.text((105, 195), "NCSSAR ADMINISTRATION", font=F_H2, fill=WHITE)
    draw.text((105, 228), "Nevada County Sheriff's Search and Rescue", font=F_SMALL, fill="#DCEAF0")
    draw.text((1185, 205), title.upper(), font=F_TINY, fill=ORANGE, anchor="ra")
    panels = ["Organization\nConfiguration", "Flight\nRecords", "Members\n& roles", "Enrollment\nauthorizations", "Audit\ntrail"]
    for idx, label in enumerate(panels):
        x = 85 + idx * 220
        selected = active is not None and label.replace("\n", " ") == active
        round_rect(draw, (x, 275, x + 200, 335), 9, "#FFF0E5" if selected else WHITE, ORANGE if selected else "#CED9DF", 2)
        draw.text((x + 100, 305), label, font=F_SMALL_B, fill=INK, anchor="mm", align="center")


def scene_title(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    pulse = 6 * math.sin(t * 1.2)
    round_rect(d, (60, 92, 1220, 640), 26, NAVY_2, "#3D5A6F", 2)
    d.ellipse((880 - pulse, 165 - pulse, 1130 + pulse, 415 + pulse), fill=(244, 123, 32, 30), outline=ORANGE, width=5)
    d.rounded_rectangle((945, 225, 1065, 350), 18, fill=ORANGE)
    d.ellipse((972, 185, 1038, 251), fill=WHITE)
    d.text((1005, 287), "ADMIN", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((95, 145), "R2C TRACKER", font=F_SMALL_B, fill=ORANGE)
    d.text((95, 205), "Administer your", font=F_TITLE, fill=WHITE)
    d.text((95, 285), "organization site", font=F_TITLE, fill=ORANGE)
    draw_wrapped(d, "Activate • Protect • Delegate • Enroll • Review", (100, 395), 700, F_H2, CREAM, 7)
    d.text((100, 555), "A narrated guide for new organization administrators", font=F_BODY_B, fill=MUTED)
    return im


def scene_invitation(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 1, "Receive the administrator invitation", dark=False)
    stages = [
        (95, "PLATFORM", "Organization created", "Designator + approved admin"),
        (465, "EMAIL", "Activation invitation", "Single-use • 7 days"),
        (835, "ADMIN", "Verify before opening", "Name • org • email"),
    ]
    for idx, (x, label, title, copy) in enumerate(stages):
        reveal = ease((t - idx * .35) / .8)
        y = 220 + int(24 * (1 - reveal))
        round_rect(d, (x, y, x + 330, y + 300), 20, WHITE, ORANGE if idx == 1 else "#D7D0C7", 3 if idx == 1 else 2)
        d.text((x + 28, y + 34), label, font=F_TINY, fill=ORANGE)
        d.text((x + 28, y + 105), "●" if idx != 1 else "✉", font=F_H1, fill=NAVY)
        draw_wrapped(d, title, (x + 28, y + 170), 275, F_BODY_B, INK, 5)
        draw_wrapped(d, copy, (x + 28, y + 232), 275, F_SMALL, NAVY_2, 5)
        if idx < 2:
            d.text((x + 350, y + 145), "→", font=F_H2, fill=ORANGE, anchor="mm")
    add_progress(d, 1, t / duration, dark=False)
    return im


def scene_activate(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 2, "Activate the administrator account")
    browser_panel(d, (60, 150, 790, 645), "r2c-tracker.com  •  Activate administrator")
    d.text((100, 225), "ACTIVATE ORGANIZATION ADMINISTRATOR", font=F_SMALL_B, fill=ORANGE)
    field(d, 100, 270, 300, "Organization", "NCSSAR")
    field(d, 430, 270, 300, "Invited email", "admin@example.org")
    round_rect(d, (100, 390, 730, 452), 10, "#E8F4F7", "#95B6C3", 2)
    d.text((415, 421), "CONTINUE WITH GOOGLE OR MICROSOFT", font=F_SMALL_B, fill=NAVY, anchor="mm")
    d.text((415, 478), "or", font=F_SMALL, fill=MUTED, anchor="mm")
    round_rect(d, (100, 505, 730, 575), 10, WHITE, "#C6D1D7", 2)
    d.text((125, 540), "Create an R2C password  •  12+ characters", font=F_SMALL_B, fill=INK, anchor="lm")
    notes = ["Exact invited identity", "Google, Microsoft, or R2C password", "Activation authorizes the account"]
    for idx, note in enumerate(notes):
        y = 255 + idx * 105
        check(d, 865, y, ease((t - idx * .35) / .8) > .45)
        draw_wrapped(d, note, (905, y - 18), 275, F_BODY_B, WHITE, 5)
    add_progress(d, 2, t / duration)
    return im


def scene_sign_in(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 3, "Sign in at the organization page", dark=False)
    browser_panel(d, (65, 150, 1215, 635), "r2c-tracker.com/nccsar")
    round_rect(d, (105, 230, 555, 545), 18, NAVY)
    d.text((145, 270), "ORGANIZATION LOGIN", font=F_TINY, fill=ORANGE)
    d.text((145, 325), "NCSSAR", font=F_H1, fill=WHITE)
    d.text((145, 380), "Google or Microsoft", font=F_BODY_B, fill=CREAM)
    d.text((145, 425), "or R2C password", font=F_BODY_B, fill=CREAM)
    round_rect(d, (145, 475, 510, 525), 9, ORANGE)
    d.text((327, 500), "SIGN IN", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((635, 245), "VERIFY YOUR ORGANIZATION", font=F_TINY, fill=ORANGE)
    values = [
        ("Organization", "Nevada County Sheriff's Search and Rescue"),
        ("Designator", "NCSSAR"),
        ("Signed in as", "Site Administrator"),
    ]
    for idx, (label, value) in enumerate(values):
        y = 305 + idx * 82
        d.text((635, y), label, font=F_SMALL_B, fill=NAVY)
        d.text((1160, y), value, font=F_SMALL_B, fill=GREEN, anchor="ra")
        d.line((635, y + 28, 1160, y + 28), fill="#D7D0C7", width=2)
    add_progress(d, 3, t / duration, dark=False)
    return im


def scene_privacy(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 6, "Set privacy and retention")
    admin_shell(d, "Privacy & retention", "Organization Configuration")
    field(d, 100, 365, 300, "Record visibility", "Authenticated users only")
    field(d, 430, 365, 300, "Notification email", "operations@example.org")
    field(d, 760, 365, 200, "Flight records", "365 days")
    field(d, 990, 365, 180, "Raw logs", "90 days")
    round_rect(d, (100, 510, 1170, 605), 12, "#E8F6EF", GREEN, 2)
    d.text((130, 540), "ORGANIZATION-OWNED POLICY", font=F_TINY, fill=GREEN)
    d.text((130, 575), "The platform administrator cannot view flight records or raw logs.", font=F_BODY_B, fill=INK)
    add_progress(d, 6, t / duration)
    return im


def scene_status(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 4, "Review service status and usage", dark=False)
    admin_shell(d, "Administration home  -  Service status", None)
    metrics = [
        (100, "ACCOUNT", "State"),
        (330, "PROVISIONING", "Status"),
        (560, "PLAN", "Subscription"),
        (790, "STREAMING", "Viewer-hours"),
        (1020, "HISTORY", "Activity"),
    ]
    for idx, (x, label, value) in enumerate(metrics):
        round_rect(d, (x, 365, x + 190, 475), 12, WHITE, "#CFDAE1", 2)
        d.text((x + 18, 392), label, font=F_TINY, fill=ORANGE)
        d.text((x + 18, 438), value, font=F_BODY_B, fill=NAVY)
    round_rect(d, (100, 510, 730, 605), 12, NAVY)
    d.text((130, 540), "STREAMING UTILIZATION", font=F_TINY, fill=ORANGE)
    d.text((130, 575), "Owners and billing admins: used and remaining viewer-hours", font=F_SMALL_B, fill=WHITE)
    round_rect(d, (770, 510, 1170, 605), 12, ORANGE)
    d.text((970, 542), "PLAN AND BILLING QUESTIONS", font=F_TINY, fill=WHITE, anchor="mm")
    d.text((970, 574), "See the managed pilot page", font=F_SMALL_B, fill=WHITE, anchor="mm")
    add_progress(d, 4, t / duration, dark=False)
    return im


def scene_config(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 5, "Review and publish the organization configuration")
    admin_shell(d, "Organization Configuration", "Organization Configuration")
    round_rect(d, (100, 360, 520, 460), 12, WHITE, "#CFDAE1", 2)
    d.text((120, 382), "CONNECTED RID2CALTOPO DEVICE", font=F_TINY, fill=ORANGE)
    d.text((120, 418), "Field tablet 1", font=F_BODY_B, fill=NAVY)
    round_rect(d, (400, 410, 500, 448), 8, ORANGE)
    d.text((450, 429), "Upload", font=F_SMALL_B, fill=WHITE, anchor="mm")
    rows = [("Added drones", "2"), ("Removed drones", "0"), ("Changed drones", "1"), ("Drone Ownership", "Review")]
    for idx, (label, value) in enumerate(rows):
        x = 550 + (idx % 2) * 320
        y = 360 + (idx // 2) * 52
        shown = ease((t - idx * .4) / .8) > .3
        round_rect(d, (x, y, x + 300, y + 44), 9, "#E8F6EF" if shown else WHITE, GREEN if shown else "#CFDAE1", 2)
        d.text((x + 16, y + 22), label, font=F_SMALL_B, fill=INK, anchor="lm")
        d.text((x + 284, y + 22), value, font=F_SMALL_B, fill=NAVY, anchor="rm")
    round_rect(d, (100, 490, 520, 600), 12, NAVY)
    d.text((120, 515), "NOTHING IS DISTRIBUTED", font=F_TINY, fill=ORANGE)
    d.text((120, 550), "until you review and approve it", font=F_BODY_B, fill=WHITE)
    round_rect(d, (550, 490, 860, 548), 12, ORANGE)
    d.text((705, 519), "Approve and publish", font=F_SMALL_B, fill=WHITE, anchor="mm")
    round_rect(d, (880, 490, 1170, 548), 12, WHITE, "#CFDAE1", 2)
    d.text((1025, 519), "Published history  •  Restore", font=F_SMALL_B, fill=INK, anchor="mm")
    d.text((550, 580), "Release notes (optional)", font=F_SMALL, fill="#61737F")
    add_progress(d, 5, t / duration)
    return im


def scene_members(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 7, "Invite members and delegate roles")
    admin_shell(d, "Members & delegated roles", "Members & roles")
    roles = [
        ("billing_admin", "Usage oversight"),
        ("config_admin", "Configuration"),
        ("user_admin", "Members + QR"),
        ("records_admin", "Manage records"),
        ("records_viewer", "View records"),
        ("video_requester", "Request streams"),
    ]
    d.text((105, 365), "MEMBER", font=F_TINY, fill=ORANGE)
    d.text((105, 405), "Jordan Example", font=F_BODY_B, fill=INK)
    d.text((105, 440), "jordan@example.org", font=F_SMALL, fill="#61737F")
    d.text((105, 500), "Pending until exact-email sign-in", font=F_SMALL_B, fill=GREEN)
    for idx, (role, copy) in enumerate(roles):
        col, row = idx % 2, idx // 2
        x = 515 + col * 350
        y = 360 + row * 78
        active = idx in (2, 5)
        round_rect(d, (x, y, x + 320, y + 58), 9, "#FFF0E5" if active else WHITE, ORANGE if active else "#CED9DF", 2)
        d.text((x + 18, y + 19), role, font=F_SMALL_B, fill=INK)
        d.text((x + 300, y + 39), copy, font=F_TINY, fill=NAVY_2, anchor="ra")
    d.text((865, 610), "Grant only what the job requires", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    add_progress(d, 7, t / duration)
    return im


def scene_enrollment(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 8, "Create device-enrollment QR codes", dark=False)
    admin_shell(d, "Administration home", None)
    field(d, 105, 365, 330, "Campaign label", "Spring training team")
    field(d, 465, 365, 220, "Valid for", "24 hours")
    field(d, 715, 365, 220, "Maximum devices", "12")
    round_rect(d, (970, 365, 1170, 457), 10, ORANGE)
    d.text((1070, 411), "CREATE QR", font=F_SMALL_B, fill=WHITE, anchor="mm")
    qr_x, qr_y = 120, 500
    round_rect(d, (qr_x, qr_y, qr_x + 120, qr_y + 120), 8, WHITE, NAVY, 2)
    for row in range(7):
        for col in range(7):
            if (row * 3 + col * 5 + row * col) % 4 in (0, 1):
                d.rectangle((qr_x + 12 + col * 14, qr_y + 12 + row * 14, qr_x + 22 + col * 14, qr_y + 22 + row * 14), fill=NAVY)
    d.text((105, 468), "ACCESS MODE:  Closed (member verified)  or  Open (QR possession)", font=F_TINY, fill=ORANGE)
    labels = ["Signed", "Expiring", "Revocable", "Limited uses", "No admin secret"]
    for idx, label in enumerate(labels):
        x = 330 + idx * 150
        check(d, x, 545, ease((t - idx * .3) / .8) > .45)
        d.text((x, 590), label, font=F_SMALL_B, fill=INK, anchor="ma")
    round_rect(d, (1030, 520, 1170, 600), 9, WHITE, "#B54B4B", 2)
    d.text((1100, 560), "REVOKE", font=F_SMALL_B, fill="#8B2525", anchor="mm")
    add_progress(d, 8, t / duration, dark=False)
    return im


def scene_records(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 9, "Manage flight records")
    admin_shell(d, "Flight Records", "Flight Records")
    actions = [
        (105, "REVIEW", "Incident and training flights"),
        (375, "EXPORT", "Organization records"),
        (645, "IMPORT", "Legacy flight archive"),
        (915, "ARCHIVE", "Archive and restore records"),
    ]
    for idx, (x, label, copy) in enumerate(actions):
        y = 365 + int(18 * (1 - ease((t - idx * .3) / .8)))
        round_rect(d, (x, y, x + 235, y + 190), 14, WHITE, ORANGE if idx == 0 else "#CFDAE1", 2)
        d.text((x + 20, y + 34), label, font=F_TINY, fill=ORANGE)
        d.text((x + 20, y + 83), "▤", font=F_H2, fill=NAVY)
        draw_wrapped(d, copy, (x + 20, y + 130), 195, F_SMALL_B, INK, 5)
    d.text((640, 610), "Verify organization and date range before import, export, or sharing.", font=F_SMALL_B, fill=MUTED, anchor="ma")
    add_progress(d, 9, t / duration)
    return im


def scene_operations(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 10, "Use operational access deliberately", dark=False)
    boxes = [
        (85, "IC MEMBER", "Requests an active stream"),
        (475, "FIELD PILOT", "Reviews the request"),
        (865, "VIDEO FLOWS", "Only after approval"),
    ]
    for idx, (x, title, copy) in enumerate(boxes):
        selected = idx == 1
        round_rect(d, (x, 235, x + 330, 510), 20, NAVY if selected else WHITE, ORANGE if selected else "#D7D0C7", 3 if selected else 2)
        d.text((x + 165, 285), title, font=F_SMALL_B, fill=ORANGE, anchor="ma")
        d.ellipse((x + 115, 320, x + 215, 420), fill="#E8F6EF", outline=GREEN, width=4)
        if idx > 0:
            d.line((x + 138, 370, x + 157, 389, x + 193, 348), fill=GREEN, width=10)
        else:
            d.text((x + 165, 370), "?", font=F_H1, fill=GREEN, anchor="mm")
        draw_wrapped(d, copy, (x + 35, 445), 260, F_BODY_B, WHITE if selected else INK, 5)
        if idx < 2:
            d.text((x + 350, 365), "→", font=F_H2, fill=ORANGE, anchor="mm")
    round_rect(d, (210, 560, 1070, 625), 12, NAVY)
    d.text((640, 592), "Administrators manage access; pilots approve each request.", font=F_BODY_B, fill=WHITE, anchor="mm")
    add_progress(d, 10, t / duration, dark=False)
    return im


def scene_checklist(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 11, "New administrator checklist")
    items = [
        "Confirm organization identity and notification email",
        "Review privacy, visibility, and retention",
        "Check service status, streaming utilization, and activity",
        "Review and publish the organization configuration",
        "Assign least-privilege roles and stream access",
        "Create a short-lived enrollment code, then revoke it",
    ]
    for idx, item in enumerate(items):
        col, row = idx % 2, idx // 2
        x = 90 + col * 585
        y = 190 + row * 130
        active = ease((t - .2 - idx * .35) / .8) > .45
        round_rect(d, (x, y, x + 520, y + 98), 14, NAVY_2, GREEN if active else "#3D5A6F", 2)
        check(d, x + 42, y + 49, active)
        draw_wrapped(d, item, (x + 80, y + 27), 410, F_BODY_B, WHITE, 5)
    round_rect(d, (300, 595, 980, 650), 12, ORANGE)
    d.text((640, 622), "READY FOR CONTROLLED FIELD USE", font=F_SMALL_B, fill=WHITE, anchor="mm")
    add_progress(d, 11, t / duration)
    return im


RENDERERS = [
    scene_title,
    scene_invitation,
    scene_activate,
    scene_sign_in,
    scene_status,
    scene_config,
    scene_privacy,
    scene_members,
    scene_enrollment,
    scene_records,
    scene_operations,
    scene_checklist,
]


def render_scene(index: int, scene: Scene, duration: float, audio: Path, output: Path, k: float = 1.0) -> None:
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex",
        f"[1:a]adelay={ADELAY_MS}|{ADELAY_MS},apad=pad_dur={duration:.3f},atrim=0:{duration:.3f},"
        f"afade=t=out:st={max(0, duration - .45):.3f}:d=0.45[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-t", f"{duration:.3f}", str(output),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    renderer = RENDERERS[index]
    for frame_number in range(int(math.ceil(duration * FPS))):
        t = frame_number / FPS
        frame = renderer(t * k, duration * k)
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
    scene_files: list[Path] = []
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
        render_scene(index, scene, duration, audio, output, k=pacing.animation_scale(scene.min_duration, timings, RATE, duration))
        scene_files.append(output)
        cues += captions.timed_cues(offset + NARRATION_DELAY, timings)
        offset += duration
    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in scene_files))
    final = OUT / "organization-site-administration.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    poster = OUT / "organization-site-administration-poster.jpg"
    scene_title(2.0, SCENES[0].min_duration).convert("RGB").save(poster, quality=88)
    captions.write_vtt(OUT / "organization-site-administration.vtt", cues)
    captions.write_transcript(OUT / "organization-site-administration.transcript.txt", [sc.narration for sc in SCENES])
    print(final)
    print(poster)
    print(f"Total {offset:.1f}s")


if __name__ == "__main__":
    main()
