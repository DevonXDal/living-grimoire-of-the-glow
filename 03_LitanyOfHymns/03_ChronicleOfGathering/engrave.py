"""A Seat for All in the Lantern Sanctum: compact printable melody scores.

Run with Python 3; no external packages required. Pitches use scientific
octaves. Durations are eighth-note units. Hyphens mark lyric syllables.
SVG and MusicXML are generated from the same section data.
"""
from pathlib import Path
from html import escape
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
TITLE = 'A Seat for All in the Lantern Sanctum'
STEM = 'ASeatForAllInTheLanternSanctum'
SECTIONS = {
    'Introduction': '''Down be-low the streets of stone,
where no moth need sit a-lone,
lan-terns bloom where sha-dows thin,
wan-der-ing moth, come wan-der in.''',
    'Verse1': '''You saw the gate and felt the chill,
black-winged stone on moon-lit hill.
You heard the bells be-neath the ground,
thought some wick-ed thing was found.
But step in-side and look a-gain,
see the ta-ble, hear the friends.
Harps are sing-ing, can-dles sway,
the dread-ful gate was all our play.''',
    'PreChorus1': '''Dim-bug, Glow-bug, tired wing,
you need not know a sa-cred thing.
Fol-low warmth and fol-low sound,
there is mer-cy un-der-ground.''',
    'Chorus': '''There is a seat in the Lan-tern Sanc-tum,
saved for the moth who finds the flame.
There is a song where the lost may an-swer,
there is a friend who learns your name.
There is a seat in the Lan-tern Sanc-tum,
bread by the light and room to breathe.
If you came seek-ing hope or pur-pose,
come rest your wings be-neath the wreath.''',
    'Verse2': '''Some bugs glow by oth-er roads,
car-ry-ing their pri-vate codes.
Some must leave to chase their sky;
we wish them warmth and wave good-bye.
Some may come and some may go,
some re-turn when cold winds blow.
No door is locked, no chain is spun,
the path is yours when night is done.''',
    'PreChorus2': '''Dim-bug, Glow-bug, near or far,
ev-ery soul may choose its star.
If your lan-tern chang-es hue,
may the road be kind to you.''',
    'Verse3': '''Moth-er dan-ces where lamps are bright,
La-dy of Moths in fold-ed light.
Mis-chief smiles in ev-ery thread,
flow-ers bloom where fear once bled.
Moth-er walks where paths are gone,
lan-tern lift-ed to-ward the dawn.
When your dreams are blurred by rain,
she marks the road to rise a-gain.''',
    'Bridge': '''No skin too strange, no name too new,
there is a place pre-pared for you.
No mind too loud, no heart too strange,
come as you are, with room to change.
Wo-man, man, and nei-ther flame,
ma-ny souls with ma-ny names.
Those the cru-el world cast a-side,
find the warm room o-pen wide.''',
    'CommunalRefrain': '''Come for the mu-sic, stay for the tea,
come for the se-cret you thought you’d see.
Come for the sha-dows, stay for the bread,
come hear the liv-ing bless the dead.
Come for the mis-chief, stay for the care,
come for the moths with lan-terns there.
Come as a ques-tion, come as a scar,
come as the strange lit-tle thing you are.''',
    'Verse4': '''We do not prom-ise pain-less skies,
we do not pol-ish pret-ty lies.
But if the world has made you small,
we built a room that wel-comes all.
Here the harps and or-gans play,
here the moths make night o-bey.
Here the lone-ly learn to sing,
here the bro-ken mend a wing.''',
}
LABELS = {'Introduction': 'Introduction / outro', 'PreChorus1': 'First pre-chorus',
          'PreChorus2': 'Second pre-chorus', 'Chorus': 'Congregational chorus',
          'CommunalRefrain': 'Communal refrain', 'Bridge': 'Bridge',
          **{f'Verse{i}': f'Verse {i}' for i in range(1, 5)}}
RHYTHMS = {
    6: [2, 2, 4, 2, 2, 4],
    7: [2, 2, 2, 2, 2, 2, 4],
    8: [2] * 8,
    9: [1, 1, 2, 2, 2, 2, 2, 2, 2],
    10: [1, 1, 2, 2, 2, 1, 1, 2, 2, 2],
}
VERSE = ['E4 A4 B4 C5 B4 G4 A4', 'G4 A4 C5 B4 A4 G4 E4',
         'A4 B4 C5 D5 C5 A4 B4', 'C5 B4 A4 G4 E4 G4 A4']
RESPONSE = ['A4 B4 C5 C5 B4 A4 G4', 'G4 A4 B4 C5 B4 A4 E4',
            'A4 A4 C5 D5 C5 B4 G4', 'B4 A4 G4 E4 G4 B4 A4']
CHORUS = [
    'G4 G4 A4 C5 C5 B4 A4 G4 A4 C5',
    'C5 B4 A4 G4 A4 G4 E4 G4',
    'G4 G4 A4 C5 D5 C5 B4 A4 B4 D5',
    'C5 B4 A4 G4 A4 B4 C5 C5',
    'G4 G4 A4 C5 C5 B4 A4 G4 A4 C5',
    'C5 B4 A4 G4 E4 G4 A4 G4',
    'A4 A4 C5 D5 E5 D5 C5 B4 A4',
    'G4 A4 C5 B4 A4 G4 B4 C5',
]
VERSE_CHORDS = [('Am', 'Am'), ('C', 'Em'), ('F', 'Dm'), ('Em', 'Am')]
RESPONSE_CHORDS = [('F', 'C'), ('G', 'Am'), ('Dm', 'G'), ('Em', 'Am')]
CHORUS_CHORDS = [('C', 'Am'), ('F', 'C'), ('C', 'G'), ('F', 'C'),
                 ('C', 'Am'), ('F', 'C'), ('Am', 'F'), ('G', 'C')]


def syllables(lyric):
    return [s + ('-' if i < len(word.split('-')) - 1 else '')
            for word in lyric.split() for i, s in enumerate(word.split('-'))]


def setting(section, index, lyric):
    words = syllables(lyric)
    if section == 'Chorus':
        pitches = CHORUS[index].split()
        chords = CHORUS_CHORDS[index]
    else:
        response = section.startswith('PreChorus') or section == 'Bridge'
        pitches = (RESPONSE if response else VERSE)[index % 4].split()
        if len(words) >= 7:
            pitches = [pitches[0]] * (len(words) - 7) + pitches
        else:
            pitches = pitches[:len(words) - 3] + pitches[-3:]
        chords = (RESPONSE_CHORDS if response else VERSE_CHORDS)[index % 4]
    durations = RHYTHMS[len(words)]
    assert len(words) == len(pitches) == len(durations), (section, index, words)
    assert sum(durations) == 16
    elapsed = 0
    for duration in durations:
        assert elapsed % 8 + duration <= 8, (section, index, elapsed)
        elapsed += duration
    return words, pitches, durations, chords


def text(x, y, value, size=16, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{escape(str(value))}</text>'


def line(x1, y1, x2, y2, width=1):
    return f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="black" stroke-width="{width}"/>'


def note(x, top, pitch, duration):
    step = (int(pitch[1]) - 4) * 7 + 'CDEFGAB'.index(pitch[0]) - 2
    y = top + 40 - step * 5
    parts = [f'<ellipse cx="{x}" cy="{y}" rx="6" ry="4" transform="rotate(-18 {x} {y})" fill="{"white" if duration == 4 else "black"}" stroke="black" stroke-width="1.3"/>']
    down = step >= 4
    sx = x - 5 if down else x + 5
    end = y + 30 if down else y - 30
    parts.append(line(sx, y, sx, end, 1.4))
    if duration == 1:
        dy = -17 if down else 17
        parts.append(f'<path d="M{sx},{end} q{18 if not down else -18},{dy/2} 3,{dy}" fill="none" stroke="black" stroke-width="2"/>')
    return parts


def engrave(section, lyrics):
    rows = lyrics.splitlines()
    height = 110 + len(rows) * 125
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" role="img">',
             f'<title>{TITLE} — {LABELS[section]}</title>', '<rect width="100%" height="100%" fill="white"/>',
             '<g fill="black" font-family="Georgia, DejaVu Serif, serif">',
             text(550, 30, TITLE + ' — ' + LABELS[section], 21),
             text(550, 58, 'A minor / C major • 4/4 • Quarter note = 76–80 • Unison or octaves', 16)]
    for index, lyric in enumerate(rows):
        y = 105 + index * 125
        parts.extend(line(35, y + i * 10, 1065, y + i * 10) for i in range(5))
        parts += [text(58, y + 37, '𝄞', 53), text(102, y + 17, '4', 18), text(102, y + 37, '4', 18), text(35, y - 13, index * 2 + 1, 11)]
        words, pitches, durations, chords = setting(section, index, lyric)
        parts += [text(150, y - 16, chords[0], 18), text(615, y - 16, chords[1], 18)]
        elapsed = 0
        for word, pitch, duration in zip(words, pitches, durations):
            x = 150 + elapsed * 57
            parts.extend(note(x, y, pitch, duration))
            parts.append(text(x, y + 73, word, 17))
            elapsed += duration
        parts += [line(585, y, 585, y + 40), line(1065, y, 1065, y + 40)]
        if index == len(rows) - 1:
            parts.append(line(1060, y, 1060, y + 40, 2))
    parts += [text(550, height - 15, 'No key-signature accidentals. Breathe between lyric lines; let the chorus open warmly.', 14), '</g></svg>']
    (ROOT / f'{STEM}-{section}.svg').write_text('\n'.join(parts) + '\n', encoding='utf-8')


def musicxml():
    score = ET.Element('score-partwise', version='4.0')
    work = ET.SubElement(score, 'work')
    ET.SubElement(work, 'work-title').text = TITLE + ' — section reference score'
    listing = ET.SubElement(score, 'part-list')
    desc = ET.SubElement(listing, 'score-part', id='P1')
    ET.SubElement(desc, 'part-name').text = 'Voice'
    part = ET.SubElement(score, 'part', id='P1')
    number = 0
    for section, lyrics in SECTIONS.items():
        for index, lyric in enumerate(lyrics.splitlines()):
            words, pitches, durations, chords = setting(section, index, lyric)
            elapsed = 0
            for si, (word, pitch, duration) in enumerate(zip(words, pitches, durations)):
                if elapsed % 8 == 0:
                    number += 1
                    measure = ET.SubElement(part, 'measure', number=str(number))
                    if number == 1:
                        attrs = ET.SubElement(measure, 'attributes')
                        ET.SubElement(attrs, 'divisions').text = '2'
                        key = ET.SubElement(attrs, 'key')
                        ET.SubElement(key, 'fifths').text = '0'
                        ET.SubElement(key, 'mode').text = 'minor'
                        time = ET.SubElement(attrs, 'time')
                        ET.SubElement(time, 'beats').text = '4'
                        ET.SubElement(time, 'beat-type').text = '4'
                        clef = ET.SubElement(attrs, 'clef')
                        ET.SubElement(clef, 'sign').text = 'G'
                        ET.SubElement(clef, 'line').text = '2'
                        direction = ET.SubElement(measure, 'direction')
                        dtype = ET.SubElement(direction, 'direction-type')
                        met = ET.SubElement(dtype, 'metronome')
                        ET.SubElement(met, 'beat-unit').text = 'quarter'
                        ET.SubElement(met, 'per-minute').text = '78'
                    if index == 0 and elapsed == 0:
                        direction = ET.SubElement(measure, 'direction')
                        dtype = ET.SubElement(direction, 'direction-type')
                        ET.SubElement(dtype, 'rehearsal').text = LABELS[section]
                    chord = chords[0 if elapsed == 0 else 1]
                    harmony = ET.SubElement(measure, 'harmony')
                    r = ET.SubElement(harmony, 'root')
                    ET.SubElement(r, 'root-step').text = chord[0]
                    ET.SubElement(harmony, 'kind').text = 'minor' if chord.endswith('m') else 'major'
                n = ET.SubElement(measure, 'note')
                p = ET.SubElement(n, 'pitch')
                ET.SubElement(p, 'step').text = pitch[0]
                ET.SubElement(p, 'octave').text = pitch[1]
                ET.SubElement(n, 'duration').text = str(duration)
                ET.SubElement(n, 'type').text = {1: 'eighth', 2: 'quarter', 4: 'half'}[duration]
                ly = ET.SubElement(n, 'lyric')
                previous = words[si - 1].endswith('-') if si else False
                continuation = word.endswith('-')
                ET.SubElement(ly, 'syllabic').text = ('middle' if continuation else 'end') if previous else ('begin' if continuation else 'single')
                ET.SubElement(ly, 'text').text = word.rstrip('-')
                elapsed += duration
    ET.indent(score)
    ET.ElementTree(score).write(ROOT / f'{STEM}.musicxml', encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    for section, lyrics in SECTIONS.items():
        engrave(section, lyrics)
    musicxml()
    print('Generated ten SVG scores and MusicXML; checked complete 4/4 bars and syllable alignment.')
