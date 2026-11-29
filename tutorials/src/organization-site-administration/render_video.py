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
    fade_value,
    round_rect,
    run,
)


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
        "This field guide introduces an organization's R Two C Tracker administration page and the setup process for a new site administrator. It covers account activation, privacy and retention, service status, usage oversight, member roles, device enrollment, and flight records. Use demonstration information during training and keep real credentials and invitation links private.",
        22.0,
    ),
    Scene(
        "invitation",
        "Receive the administrator invitation",
        "The R Two C Tracker platform administrator creates the organization and identifies its primary site administrator. The administrator receives an activation email at the approved organization address. Open the invitation promptly. Activation links are single use and normally expire after seven days. If the name, organization designator, or email address is wrong, stop and contact the platform administrator before activating.",
        24.0,
    ),
    Scene(
        "activate",
        "Activate the administrator account",
        "The activation page displays the organization designator and the exact invited email address. Continue with that Google account, or create an R Two C Tracker password of at least twelve characters. Activation confirms that you are authorized to enable the organization's account in the open-ended beta. During beta testing, each organization receives a generous platform-funded usage allowance.",
        27.0,
    ),
    Scene(
        "sign_in",
        "Sign in at the organization page",
        "After activation, sign in at R Two C Tracker dot com, slash, your organization designator. The organization directory can also take you there. Use the same approved Google identity or your R Two C password. The administration page shows the organization name, designator, and signed-in administrator so you can verify that you are working in the correct tenant before making changes.",
        23.0,
    ),
    Scene(
        "privacy",
        "Set privacy and retention",
        "Begin with Privacy and Retention. The organization owner chooses whether flight records are restricted to authenticated users or publicly visible, sets the notification email, and defines retention periods for flight records and raw logs. Restricted visibility is the safer default. These are organization-owned policies, and the platform administrator cannot view the organization's flight records or logs.",
        24.0,
    ),
    Scene(
        "status",
        "Review service status and usage",
        "The Service Status panel shows the organization's beta status, provisioning, usage allowance, and attributed usage. R Two C Tracker does not accept payments during beta testing. Organization owners and billing administrators should review usage before and during an operational period, then decide who receives the video requester role and coordinate when streaming is appropriate for the team's priorities and available allowance.",
        24.0,
    ),
    Scene(
        "members",
        "Invite members and delegate roles",
        "Use Members and Delegated Roles to add approved personnel. Enter the member's name and exact email address, then grant only the roles required for the job. Billing administrators monitor usage and service status. User administrators manage members and enrollment campaigns. Records administrators manage flight records, records viewers have read access, and video requesters may request pilot-authorized streams. Pending members activate by signing in with the exact invited Google address.",
        29.0,
    ),
    Scene(
        "enrollment",
        "Create device-enrollment QR codes",
        "Create an enrollment campaign when RID Two Cal Topo field devices need organization access. Give the campaign a clear operational label, choose a short validity period, and limit the number of device enrollments. The resulting Q R code contains a signed, expiring, and revocable enrollment capability. It does not contain administrator passwords, F A A credentials, or an unrestricted tracker upload secret. Revoke the campaign when distribution is complete or if the code may have escaped your control.",
        29.0,
    ),
    Scene(
        "records",
        "Manage flight records",
        "Organization owners and records administrators can open Flight Records and Migration. Use it to review incident and training flights, export organization records, import a legacy archive, or backfill weather and metadata from a full administrator C S V. Treat exports as organization records, store them according to policy, and verify the organization and date range before importing or sharing them.",
        23.0,
    ),
    Scene(
        "operations",
        "Use operational access deliberately",
        "The administration page controls who can manage the organization, but field authority stays with the field team. Site administrators decide who receives the video requester role and should coordinate when streaming serves the operation and fits the team's available allowance. A requester may ask to view an active stream, but video does not leave the field device until the pilot approves that request in RID Two Cal Topo. Review roles before each operational period and remove access that is no longer needed.",
        24.0,
    ),
    Scene(
        "checklist",
        "New administrator checklist",
        "Before the first operation, confirm the organization identity and notification email. Review privacy and retention. Check beta status, allowance usage, and recent activity. Add named members with least-privilege roles, and give the video requester role only to people responsible for coordinating streams. Create a short-lived enrollment campaign for the correct devices, then revoke it when enrollment is complete. Finally, verify that flight-record and video access match your organization's policy. Your R Two C Tracker site is now ready for controlled field use.",
        27.0,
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


def admin_shell(draw: ImageDraw.ImageDraw, title: str, active: str) -> None:
    round_rect(draw, (55, 145, 1225, 650), 20, "#EEF3F6", "#9DB0BC", 2)
    round_rect(draw, (75, 165, 1205, 245), 14, NAVY)
    draw.text((105, 195), "NCSSAR ADMINISTRATION", font=F_H2, fill=WHITE)
    draw.text((105, 228), "Nevada County Sheriff's Search and Rescue", font=F_SMALL, fill="#DCEAF0")
    panels = ["Privacy", "Service status", "Members", "Enrollment", "Flight records"]
    for idx, label in enumerate(panels):
        x = 85 + idx * 220
        selected = label == active
        round_rect(draw, (x, 275, x + 200, 330), 9, "#FFF0E5" if selected else WHITE, ORANGE if selected else "#CED9DF", 2)
        draw.text((x + 100, 302), label, font=F_SMALL_B, fill=INK, anchor="mm")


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
    d.text((415, 421), "CONTINUE WITH THE INVITED GOOGLE ACCOUNT", font=F_SMALL_B, fill=NAVY, anchor="mm")
    d.text((415, 478), "or", font=F_SMALL, fill=MUTED, anchor="mm")
    round_rect(d, (100, 505, 730, 575), 10, WHITE, "#C6D1D7", 2)
    d.text((125, 540), "Create an R2C password  •  12+ characters", font=F_SMALL_B, fill=INK, anchor="lm")
    notes = ["Exact invited identity", "Activation authorizes the account", "Platform-funded beta allowance"]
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
    d.text((145, 380), "Google identity", font=F_BODY_B, fill=CREAM)
    d.text((145, 425), "or R2C password", font=F_BODY_B, fill=CREAM)
    round_rect(d, (145, 475, 510, 525), 9, ORANGE)
    d.text((327, 500), "SIGN IN", font=F_SMALL_B, fill=WHITE, anchor="mm")
    d.text((635, 245), "VERIFY YOUR TENANT", font=F_TINY, fill=ORANGE)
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
    add_header(d, 4, "Set privacy and retention")
    admin_shell(d, "Privacy and retention", "Privacy")
    field(d, 100, 365, 300, "Record visibility", "Authenticated users only")
    field(d, 430, 365, 300, "Notification email", "operations@example.org")
    field(d, 760, 365, 200, "Flight records", "365 days")
    field(d, 990, 365, 180, "Raw logs", "90 days")
    round_rect(d, (100, 510, 1170, 605), 12, "#E8F6EF", GREEN, 2)
    d.text((130, 540), "ORGANIZATION-OWNED POLICY", font=F_TINY, fill=GREEN)
    d.text((130, 575), "The platform administrator cannot view flight records or raw logs.", font=F_BODY_B, fill=INK)
    add_progress(d, 4, t / duration)
    return im


def scene_status(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 5, "Review service status and usage", dark=False)
    admin_shell(d, "Service status", "Service status")
    metrics = [
        (100, "ACCOUNT", "Extended beta"),
        (330, "PROVISIONING", "Ready"),
        (560, "PAYMENTS", "Not accepted"),
        (790, "USAGE", "This month"),
        (1020, "ALLOWANCE", "Funded"),
    ]
    for idx, (x, label, value) in enumerate(metrics):
        round_rect(d, (x, 365, x + 190, 475), 12, WHITE, "#CFDAE1", 2)
        d.text((x + 18, 392), label, font=F_TINY, fill=ORANGE)
        d.text((x + 18, 438), value, font=F_BODY_B, fill=NAVY)
    round_rect(d, (100, 510, 730, 605), 12, NAVY)
    d.text((130, 540), "RECENT USAGE ACTIVITY", font=F_TINY, fill=ORANGE)
    d.text((130, 575), "Attributed usage helps your team plan streaming", font=F_BODY_B, fill=WHITE)
    round_rect(d, (770, 510, 1170, 605), 12, ORANGE)
    d.text((970, 558), "REVIEW USAGE", font=F_SMALL_B, fill=WHITE, anchor="mm")
    add_progress(d, 5, t / duration, dark=False)
    return im


def scene_members(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 6, "Invite members and delegate roles")
    admin_shell(d, "Members and delegated roles", "Members")
    roles = [
        ("billing_admin", "Usage oversight"),
        ("user_admin", "Members + QR"),
        ("records_admin", "Manage records"),
        ("records_viewer", "View records"),
        ("video_requester", "Request streams"),
    ]
    d.text((105, 365), "MEMBER", font=F_TINY, fill=ORANGE)
    d.text((105, 405), "Jordan Example", font=F_BODY_B, fill=WHITE)
    d.text((105, 440), "jordan@example.org", font=F_SMALL, fill=MUTED)
    d.text((105, 500), "Pending until exact-email sign-in", font=F_SMALL_B, fill=GREEN)
    for idx, (role, copy) in enumerate(roles):
        col, row = idx % 2, idx // 2
        x = 515 + col * 350
        y = 360 + row * 78
        active = idx in (1, 4)
        round_rect(d, (x, y, x + 320, y + 58), 9, "#FFF0E5" if active else WHITE, ORANGE if active else "#CED9DF", 2)
        d.text((x + 18, y + 19), role, font=F_SMALL_B, fill=INK)
        d.text((x + 300, y + 39), copy, font=F_TINY, fill=NAVY_2, anchor="ra")
    d.text((865, 610), "Grant only what the job requires", font=F_SMALL_B, fill=ORANGE, anchor="ma")
    add_progress(d, 6, t / duration)
    return im


def scene_enrollment(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 7, "Create device-enrollment QR codes", dark=False)
    admin_shell(d, "Device enrollment", "Enrollment")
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
    labels = ["Signed", "Expiring", "Revocable", "Limited uses", "No admin secret"]
    for idx, label in enumerate(labels):
        x = 310 + idx * 170
        check(d, x, 545, ease((t - idx * .3) / .8) > .45)
        d.text((x, 590), label, font=F_SMALL_B, fill=INK, anchor="ma")
    round_rect(d, (1030, 520, 1170, 600), 9, WHITE, "#B54B4B", 2)
    d.text((1100, 560), "REVOKE", font=F_SMALL_B, fill="#8B2525", anchor="mm")
    add_progress(d, 7, t / duration, dark=False)
    return im


def scene_records(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 8, "Manage flight records")
    admin_shell(d, "Flight records and migration", "Flight records")
    actions = [
        (105, "REVIEW", "Incident and training flights"),
        (375, "EXPORT", "Organization administrator CSV"),
        (645, "IMPORT", "Legacy flight archive"),
        (915, "BACKFILL", "Weather and metadata"),
    ]
    for idx, (x, label, copy) in enumerate(actions):
        y = 365 + int(18 * (1 - ease((t - idx * .3) / .8)))
        round_rect(d, (x, y, x + 235, y + 190), 14, WHITE, ORANGE if idx == 0 else "#CFDAE1", 2)
        d.text((x + 20, y + 34), label, font=F_TINY, fill=ORANGE)
        d.text((x + 20, y + 83), "▤", font=F_H2, fill=NAVY)
        draw_wrapped(d, copy, (x + 20, y + 130), 195, F_SMALL_B, INK, 5)
    d.text((640, 610), "Verify organization and date range before import, export, or sharing.", font=F_SMALL_B, fill=MUTED, anchor="ma")
    add_progress(d, 8, t / duration)
    return im


def scene_operations(t: float, duration: float) -> Image.Image:
    im = base_frame(CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 9, "Use operational access deliberately", dark=False)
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
    add_progress(d, 9, t / duration, dark=False)
    return im


def scene_checklist(t: float, duration: float) -> Image.Image:
    im = base_frame()
    d = ImageDraw.Draw(im, "RGBA")
    add_header(d, 10, "New administrator checklist")
    items = [
        "Confirm organization identity and notification email",
        "Review privacy, visibility, and retention",
        "Check beta status, allowance usage, and recent activity",
        "Assign least-privilege roles and stream access",
        "Create a short-lived device enrollment campaign",
        "Verify flight-record and video-access policy",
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
    add_progress(d, 10, t / duration)
    return im


RENDERERS = [
    scene_title,
    scene_invitation,
    scene_activate,
    scene_sign_in,
    scene_privacy,
    scene_status,
    scene_members,
    scene_enrollment,
    scene_records,
    scene_operations,
    scene_checklist,
]


def make_narration(scene: Scene, audio_path: Path) -> None:
    run(["say", "-v", "Samantha", "-r", "176", "-o", str(audio_path), scene.narration])
    if audio_path.stat().st_size < 10_000 or duration_of(audio_path) < .5:
        raise RuntimeError(f"Narration generation failed for {scene.slug}")


def render_scene(index: int, scene: Scene, duration: float, audio: Path, output: Path) -> None:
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
    assert proc.stdin is not None
    renderer = RENDERERS[index]
    for frame_number in range(int(math.ceil(duration * FPS))):
        t = frame_number / FPS
        frame = renderer(t, duration)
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
    for index, scene in enumerate(SCENES):
        audio = narration_dir / f"{index:02d}_{scene.slug}.aiff"
        output = scenes_dir / f"{index:02d}_{scene.slug}.mp4"
        print(f"Narrating {index + 1}/{len(SCENES)}: {scene.title}", flush=True)
        make_narration(scene, audio)
        duration = max(scene.min_duration, duration_of(audio) + 1.5)
        print(f"Rendering {scene.slug}: {duration:.1f}s", flush=True)
        render_scene(index, scene, duration, audio, output)
        scene_files.append(output)
    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in scene_files))
    final = OUT / "organization-site-administration.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    poster = OUT / "organization-site-administration-poster.jpg"
    scene_title(2.0, SCENES[0].min_duration).convert("RGB").save(poster, quality=92)
    print(final)
    print(poster)


if __name__ == "__main__":
    main()
