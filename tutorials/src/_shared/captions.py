"""Caption helpers shared by every tutorial script.

The narration strings are written for the text-to-speech voice (spelled-out letters such as
"R I D Two Cal Topo"). Captions and on-page transcripts must show the real product names
("RID2Caltopo"), so this module converts narration text to display text and writes WebVTT
files whose cue times follow the actual narration audio.

Site copy rules enforced here (the website tests check the same things): no "beta",
"TestFlight" or tester language, and no use of the word "aircraft" (the site says "drone").
"""

from __future__ import annotations

import re
from pathlib import Path

# Order matters: specific phrases first, then the generic spelled-letter collapse.
_PHRASES = [
    (r"R I D Two Cal Topo|RID Two Cal Topo", "RID2Caltopo"),
    (r"R Two C dash Tracker dot com, slash, ", "r2c-tracker.com/"),
    (r"R Two C dash Tracker dot com", "r2c-tracker.com"),
    (r"R Two C Tracker", "R2C Tracker"),
    (r"\bR Two C\b|\bR 2 C\b", "R2C"),
    (r"cal topo dot com", "caltopo.com"),
    (r"\bCal Topo\b", "CalTopo"),
    (r"\bD S one hundred\b", "DS100"),
    (r"\bD S one ten\b", "DS110"),
    (r"\bAutel Evo two Dual six forty T\b", "Autel EVO 2 Dual 640T"),
    (r"\bone nine two dot one six eight dot one dot X\b", "192.168.1.x"),
    (r"\bone nine two dot one six eight dot fifty dot X\b", "192.168.50.x"),
    (r"\bU S B C\b", "USB-C"),
    (r"\bU A S four S A R\b", "UAS4SAR"),
    (r"\bone S A R seven min four p\b", "1SAR7min4p"),
    (r"\bPart one oh seven\b", "Part 107"),
    (r"\bU\.S\.G\.S\.", "USGS"),
    (r"\bU\.S\.F\.S\.", "USFS"),
    (r"\bD\.E\.M\.", "DEM"),
    (r"\bA\.O\.L\.", "AOL"),
    (r"\bO\.S\.M\.", "OSM"),
    (r"\bQ R\b", "QR"),
    (r"\btwo point four gigahertz\b", "2.4 GHz"),
    (r"\bfive point eight gigahertz\b", "5.8 GHz"),
    (r"\bat five or 5\.8 GHz\b", "at 5 or 5.8 GHz"),
]
# Applied after the spelled-out letters are joined.
_POST = [
    (r"\bDJI Pilot Two\b", "DJI Pilot 2"),
    (r"\bPilot Two\b", "Pilot 2"),
    (r"\bX ten\b", "X10"),
    (r"\bLyve View\b", "Live View"),
]
# Any run of single capital letters separated by spaces ("R T M P", "F A A", "I D") is spelled
# out for the voice; show it as one word.
_LETTERS = re.compile(r"\b(?:[A-Z] )+[A-Z]\b")

_FORBIDDEN = [
    (re.compile(r"\bbeta\b", re.I), "beta"),
    (re.compile(r"testflight|tester|test team", re.I), "TestFlight/tester wording"),
    (re.compile(r"\baircraft\b", re.I), "the word 'aircraft' (the site says 'drone')"),
]


def display_text(speech: str) -> str:
    """Narration text -> caption/transcript text."""
    text = " ".join(speech.split())
    text = re.sub(r"\s*\|\|?\s*", " ", text)  # pacing markers (see pacing.py)
    for pattern, repl in _PHRASES:
        text = re.sub(pattern, repl, text)
    text = _LETTERS.sub(lambda m: m.group(0).replace(" ", ""), text)
    for pattern, repl in _POST:
        text = re.sub(pattern, repl, text)
    return text


def check_display_text(text: str, where: str = "", strict: bool = True) -> None:
    """Guard: raise when copy rules are broken or spelled-out letters leaked into the captions."""
    leftover = re.search(r"\b[A-Z] [A-Z]\b", text)
    if leftover:
        raise ValueError(f"Spelled-out letters left in caption text{where}: {leftover.group(0)!r}")
    if strict:
        for pattern, label in _FORBIDDEN:
            if pattern.search(text):
                raise ValueError(f"Caption text{where} contains {label}: {text[:80]!r}")


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


def chunks(text: str, limit: int = 110) -> list[str]:
    """Split text into caption-sized pieces at sentence ends, then at commas/semicolons."""
    out: list[str] = []
    for sentence in _split_sentences(text):
        if len(sentence) <= limit:
            out.append(sentence)
            continue
        pieces = re.split(r"(?<=[,;:])\s+", sentence)
        current = ""
        for piece in pieces:
            if current and len(current) + 1 + len(piece) > limit:
                out.append(current)
                current = piece
            else:
                current = f"{current} {piece}".strip()
        if current:
            out.append(current)
    return out


def scene_cues(start: float, end: float, speech: str, strict: bool = True) -> list[tuple[float, float, str]]:
    """Cues for one scene, spread over [start, end] in proportion to caption length."""
    text = display_text(speech)
    check_display_text(text, strict=strict)
    pieces = chunks(text)
    total = sum(len(p) for p in pieces) or 1
    cues = []
    t = start
    for piece in pieces:
        span = (end - start) * len(piece) / total
        cues.append((t, t + span, piece))
        t += span
    return cues


def timed_cues(base: float, timings: list[tuple[float, float, str]], strict: bool = True) -> list[tuple[float, float, str]]:
    """Cues from per-sentence timings (seconds from the start of the scene's audio).

    `base` is the video time at which that audio starts. Each sentence gets its own cue(s);
    a sentence longer than one caption is split at commas in proportion to its length.
    """
    cues = []
    for start, end, sentence in timings:
        text = display_text(sentence)
        check_display_text(text, strict=strict)
        pieces = chunks(text)
        total = sum(len(p) for p in pieces) or 1
        t = base + start
        for piece in pieces:
            span = (end - start) * len(piece) / total
            cues.append((t, t + span, piece))
            t += span
    return cues


def _stamp(seconds: float) -> str:
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds - h * 3600 - m * 60
    return f"{h:02}:{m:02}:{s:06.3f}"


def write_vtt(path: Path, cues: list[tuple[float, float, str]]) -> None:
    lines = ["WEBVTT", ""]
    for a, b, text in cues:
        lines += [f"{_stamp(a)} --> {_stamp(b - 0.05)}", text, ""]
    Path(path).write_text("\n".join(lines))


def write_transcript(path: Path, speeches: list[str], strict: bool = True) -> None:
    """One paragraph per scene, in display form (used for the page's 'Read the tutorial')."""
    paragraphs = []
    for speech in speeches:
        text = display_text(speech)
        check_display_text(text, strict=strict)
        paragraphs.append(text)
    Path(path).write_text("\n\n".join(paragraphs) + "\n")
