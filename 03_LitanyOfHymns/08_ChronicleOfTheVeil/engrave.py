"""Engrave the hymn's compact, dependency-free SVG melody scores.

Durations are quarter-note beats; octave numbering follows scientific pitch.
Run with Python 3 from any directory. Output stays beside this source.
"""

from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent

# Each row is one lyric line, lasting two bars of 3/4.
REFRAIN = [
    ("Dm", "Dm", "F4 G4 A4 C5 A4", [1, .5, .5, 1, 3], "I will come look- ing"),
    ("C", "Am", "G4 G4 A4 G4 E4 G4 A4", [1, .5, .5, 1, 1, .5, 1.5], "through the hol- low, through the rain."),
    ("Dm", "Dm", "F4 G4 A4 C5 A4", [1, .5, .5, 1, 3], "I will come look- ing"),
    ("Gm", "Dm", "G4 G4 B4 A4 F4 E4 D4", [1, .5, .5, 1, 1, .5, 1.5], "with your lan- tern and your name."),
    ("Bb", "F", "F4 F4 G4 A4 B4 A4 G4 F4 A4", [.5, .5, .5, .5, 1, .5, .5, 1, 1], "If there is a road, I will walk it."),
    ("Gm", "Am", "G4 G4 A4 B4 D5 C5 B4 A4 A4", [.5, .5, .5, .5, 1, .5, .5, 1, 1], "If there is a door, I will find it."),
    ("Bb", "C", "B4 B4 A4 G4 F4 G4 A4 G4 E4", [.5, .5, .5, .5, 1, .5, .5, 1, 1], "If there is a dark be- yond the flame,"),
    ("Am", "Dm", "E4 G4 F4 D4", [1, 1, 1, 3], "I will light it."),
    ("Bb", "Gm", "F4 G4 A4 C5 B4", [1, .5, .5, 1, 3], "I will come look- ing."),
    ("Am", "Dm", "E4 G4 F4 E4 D4", [1, .5, .5, 1, 3], "I will come look- ing."),
]
ENDING = [
    ("Dm", "Dm", "F4 G4 A4 C5 A4", [1, .5, .5, 1, 3], "I will come look- ing,"),
    ("Bb", "C", "B4 B4 A4 G4 G4 A4 G4", [1, .5, .5, 1, 1, .5, 1.5], "past the end- ing, past the pain."),
    ("Gm", "Am", "G4 A4 B4 D5 C5", [1, .5, .5, 1, 3], "I will come look- ing,"),
    ("Am", "Dm", "A4 G4 F4 E4 F4 E4 D4", [1, .5, .5, 1, 1, .5, 1.5], "till we gath- er once a- gain."),
]


def text(x, y, value, size=16, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{escape(str(value))}</text>'


def line(x1, y1, x2, y2, width=1):
    return f'<path d="M{x1},{y1} L{x2},{y2}" stroke="black" stroke-width="{width}" fill="none"/>'


def staff(y):
    result = [line(35, y + i * 10, 925, y + i * 10) for i in range(5)]
    # An ordinary treble clef and one flat (B-flat): all B pitches are flattened.
    result += [text(55, y + 37, "𝄞", 53), text(83, y + 25, "♭", 28)]
    return result


def note(x, top, pitch, duration, chant=False):
    letter, octave = pitch[0], int(pitch[1])
    step = (octave - 4) * 7 + "CDEFGAB".index(letter) - 2  # E4 = bottom line
    y = top + 40 - step * 5
    parts = []
    for ledger in range(-2, step - 1, -2) if step < 0 else range(10, step + 1, 2):
        parts.append(line(x - 10, top + 40 - ledger * 5, x + 10, top + 40 - ledger * 5))
    hollow = chant or duration >= 2
    parts.append(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="4" transform="rotate(-18 {x} {y})" fill="{"white" if hollow else "black"}" stroke="black" stroke-width="1.4"/>')
    down = step >= 4
    sx = x - 5 if down else x + 5
    end = y + 30 if down else y - 30
    parts.append(line(sx, y, sx, end, 1.4))
    if duration == .5 and not chant:
        dy = -17 if down else 17
        parts.append(f'<path d="M{sx},{end} q{18 if not down else -18},{dy / 2} 3,{dy}" fill="none" stroke="black" stroke-width="2"/>')
    if duration in (1.5, 3) and not chant:
        parts.append(f'<circle cx="{x + 12}" cy="{y - 3}" r="2"/>')
    return parts


def write_svg(name, title, subtitle, height, parts):
    data = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img">',
            f'<title>{escape(title)}</title>', '<rect width="100%" height="100%" fill="white"/>',
            '<g fill="black" font-family="DejaVu Serif, Georgia, serif">',
            text(480, 32, title, 23), text(480, 58, subtitle, 14)]
    data.extend(parts)
    data += ['</g>', '</svg>']
    (ROOT / name).write_text("\n".join(data) + "\n", encoding="utf-8")


def measured(rows, filename, title):
    parts = []
    for index, (chord1, chord2, pitches, durations, syllables) in enumerate(rows):
        pitches, syllables = pitches.split(), syllables.split()
        assert len(pitches) == len(durations) == len(syllables), (index, syllables)
        assert sum(durations) == 6
        # Each system holds two lyric lines (four bars).
        system, side = divmod(index, 2)
        y = 110 + system * 145
        if side == 0:
            parts.extend(staff(y))
            parts += [text(104, y + 17, "3", 18), text(104, y + 37, "4", 18), text(35, y - 14, system * 4 + 1, 11)]
        left = 135 + side * 390
        parts += [text(left + 10, y - 17, chord1, 18, "start"), text(left + 205, y - 17, chord2, 18, "start")]
        elapsed = 0
        for pitch, duration, syllable in zip(pitches, durations, syllables):
            # No duration may cross a barline in this setting.
            assert elapsed % 3 + duration <= 3
            x = left + 15 + elapsed * 63
            parts.extend(note(x, y, pitch, duration))
            parts.append(text(x, y + 72, syllable, 14))
            elapsed += duration
        parts += [line(left + 190, y, left + 190, y + 40), line(left + 385, y, left + 385, y + 40)]
        if index == len(rows) - 1:
            parts.append(line(left + 381, y, left + 381, y + 40, 2))
    height = 110 + ((len(rows) + 1) // 2) * 145
    parts.append(text(480, height - 15, "All B notes are B-flat. Quarter note = 72–76. Breathe between lyric lines.", 13))
    write_svg(filename, title, "I Will Come Looking • D minor • Congregation in unison or octaves", height, parts)


def chant():
    parts = staff(130)
    pitches = ["D4", "E4", "F4", "F4", "F4", "E4", "C4", "D4"]
    labels = ["First", "Second", "Recite", "middle", "syllables", "Last", "three", "syllables"]
    for x, pitch, label in zip(range(160, 861, 100), pitches, labels):
        parts.extend(note(x, 130, pitch, 2, chant=True))
        parts.append(text(x, 205, label, 14))
    parts += [text(160, 108, "Dm", 18), text(660, 108, "C", 18), text(860, 108, "Dm", 18),
              text(480, 245, "Unmetered: open noteheads mark flexible speech rhythm, not counted half notes.", 16),
              text(480, 275, "D – E – F [recite as needed] – E – C – D", 19),
              text(480, 310, "Use one complete tone for each lyric line; breathe at its end.", 16),
              text(480, 340, "Four syllables: D – E – C – D. Five syllables: D – E – F – C – D.", 16),
              text(480, 370, "Introduction • Verses • Pre-choruses • Bridge • Build • Outro", 16)]
    write_svg("IWillComeLooking-Chant.svg", "Verse and response chant tone", "I Will Come Looking • D minor • Free speech rhythm", 405, parts)


if __name__ == "__main__":
    measured(REFRAIN, "IWillComeLooking-Refrain.svg", "Congregational chorus")
    measured(ENDING, "IWillComeLooking-Ending.svg", "Final chorus extension")
    chant()
    print("Generated three SVG scores; checked syllable counts and complete 3/4 bars.")
