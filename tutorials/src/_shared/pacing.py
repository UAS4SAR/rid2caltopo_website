"""Narration pacing for every tutorial. Change the numbers here and re-render.

The voice is slowed for a non-technical audience, and silence is inserted between sentences,
between steps/bullet items, and at context changes (device -> app, one screen -> the next).
Narration text marks the pauses itself:

    ...end of sentence. Next sentence.        ordinary sentence break   -> PAUSE_SENTENCE_MS
    ...end of sentence. | Next step.          between steps / bullets   -> PAUSE_STEP_MS
    ...end of sentence. || Different place.   context change             -> PAUSE_CONTEXT_MS

(`|` and `||` always follow the sentence's final punctuation.) Each sentence is synthesized on
its own and joined with exact silence, so caption cues are timed per sentence.
"""

VOICE = "Samantha"

# macOS `say -r` words per minute (the original videos used 176 and 165).
RATE_AUGUST = 160   # bridge, stream, team drones, org admin, mutual aid
RATE_NOV23 = 155    # connect personal account, offline maps

PAUSE_SENTENCE_MS = 800
PAUSE_STEP_MS = 1200
PAUSE_CONTEXT_MS = 1900

# Scene timing: narration starts this long after the scene starts, and the scene holds this
# long after the last word. The next scene's start delay follows, so the pause across a scene
# change is roughly SCENE_TAIL + NARRATION_DELAY (about 2 s).
NARRATION_DELAY = 0.55
SCENE_TAIL = 1.4
MAX_EXTRA_HOLD = 1.5   # a scene's animation time may extend its hold by at most this much

# The slides' build animations (bullets appearing, arrows drawing) were timed for the original
# 176 wpm narration. animation_scale() rescales them in proportion, so they still land with the
# words: the renderer is given (t * k, duration * k).
ORIGINAL_RATE = 176


def animation_scale(min_duration: float, timings, rate: int, duration: float) -> float:
    speech = sum(end - start for start, end, _ in timings)
    gaps = 0.3 * max(0, len(timings) - 1)
    original = max(min_duration, 0.55 + speech * rate / ORIGINAL_RATE + gaps + 0.95)
    return original / duration   # > 1 compresses builds when the scene is shorter than designed
