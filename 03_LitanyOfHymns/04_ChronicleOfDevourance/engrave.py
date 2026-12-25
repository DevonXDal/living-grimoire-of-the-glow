"""The Devourance: syllabic melody and dependency-free SVG engraving.

Run with Python 3. Durations are eighth-note units; each lyric line is two
bars of 6/8. Hyphens in the source mark sung syllables within a word.
"""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
SECTIONS = {
    'Introduction': '''La la la, the lan-tern glows,
Moth-day comes and hun-ger knows.
La la la, the ta-ble’s near,
wan-der-ing moth, come in here.''',
    'Verse1': '''Did the world bite hard to-day?
Did it take your name a-way?
Did it leave you cold and small,
with no one an-swer-ing your call?
Come in-side, the can-dles grin,
wipe the road-dust from your skin.
Moth-er says the door stays wide,
hun-gry moths may come in-side.''',
    'PreChorus': '''Do not wor-ry, do not run,
we be-gin with bread and fun.
You need not be-lieve a thing,
just come sit be-neath the wing.''',
    'Chorus': '''Come, come, come to the De-vour-ance,
bring your hun-ger, take your chance.
Bo-dy, Mind, and Spir-it too,
Mem-o-ry waits, should you wish to.
Come, come, come where the lan-terns play,
Moth-day eats the dark a-way.
If you hun-ger, we hun-ger too,
lit-tle moth, we saved a seat for you.''',
    'Verse2': '''First we feed the bo-dy’s need,
soup and sug-ar, fruit and seed.
Bread for hands that shook all day,
tea to steam the cold a-way.
Bo-dy’s De-vour, soft and sweet,
rest your wings and warm your feet.
No one learns on emp-ty bone,
no one eats to-night a-lone.''',
    'Verse3': '''Then we feed the hun-gry mind,
ques-tions sharp and an-swers kind.
Stor-ies, sym-bols, books, and flame,
ev-ery truth may learn your name.
Mind’s De-vour, bite by bite,
chew the sha-dow in-to light.
Ig-no-rance may bare its teeth,
but we have sweet-er teeth be-neath.''',
    'Bridge1': '''Ask us why the lan-tern laughs,
ask us why the moon is half.
Ask us why the moths all sing,
ask what waits be-neath the wing.
Ask us once and ask us twice,
won-der asks no en-trance price.
Bring the ques-tions doubt has made;
e-ven lan-terns cast some shade.''',
    'Verse4': '''Then we feed the spir-it’s spark,
games and glit-ter af-ter dark.
Dance with Moth-er, clap your hands,
joy has room where sor-row stands.
Spir-it’s De-vour, wild and bright,
joy is fu-el and joy is right.
Those who call our sing-ing strange,
come and see what play can change.''',
    'Bridge2': '''Last there waits a qui-et door,
no one push-es, none im-plore.
Mem-o-ry sits be-side the flame,
if you wish to speak its name.
Mem-o-ry’s De-vour, slow and kind,
lan-terns guide the knot-ted mind.
Se-crets of-fered, se-crets stay,
shame may burn or walk a-way.''',
    'CommunalRefrain': '''Eat the ache that eats your chest,
lay the old thing down to rest.
Eat the fear that fol-lowed you,
we will hold the bowl there too.
Eat the lie that made you small,
eat the si-lence, eat it all.
Not by force and not by chain,
on-ly what you free-ly name.''',
}

RHYTHMS = {
    6: [2, 1, 3, 2, 1, 3],
    7: [2, 1, 1, 2, 2, 1, 3],
    8: [1, 1, 1, 1, 2, 2, 1, 3],
    9: [1, 1, 1, 1, 2, 1, 1, 1, 3],
    10: [1, 1, 1, 1, 1, 1, 1, 1, 1, 3],
}
# Four reusable phrase shapes, seven syllables each; A minor, no alterations.
VERSE = ['E4 E4 A4 B4 C5 B4 A4', 'G4 A4 B4 A4 G4 E4 E4',
         'A4 B4 C5 D5 C5 A4 B4', 'C5 B4 A4 G4 E4 G4 A4']
CHORUS = ['A4 C5 E5 D5 C5 B4 A4', 'G4 A4 C5 B4 A4 G4 E4',
          'C5 C5 D5 E5 D5 C5 A4', 'B4 A4 G4 E4 G4 B4 A4']
VERSE_CHORDS = [('Am', 'Am'), ('C', 'Em'), ('F', 'Dm'), ('Em', 'Am')]
CHORUS_CHORDS = [('Am', 'Am'), ('C', 'C'), ('F', 'F'), ('Em', 'Am')]


def syllables(line):
    return [part + ('-' if i < len(word.split('-')) - 1 else '')
            for word in line.split() for i, part in enumerate(word.split('-'))]


def setting(section, index, lyric):
    words = syllables(lyric)
    pitches = (CHORUS if section == 'Chorus' else VERSE)[index % 4].split()
    # Keep the cadence stable; add repeated initial notes for longer lines.
    if len(words) >= 7:
        pitches = [pitches[0]] * (len(words) - 7) + pitches
    else:
        pitches = pitches[:len(words) - 3] + pitches[-3:]
    durations = RHYTHMS[len(words)]
    assert len(words) == len(pitches) == len(durations)
    assert sum(durations) == 12
    elapsed = 0
    for duration in durations:
        assert elapsed % 6 + duration <= 6, (section, index)
        elapsed += duration
    return words, pitches, durations


def text(x, y, value, size=16, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{escape(str(value))}</text>'


def line(x1, y1, x2, y2, width=1):
    return f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="black" stroke-width="{width}"/>'


def note(x, top, pitch, duration):
    step = (int(pitch[1]) - 4) * 7 + 'CDEFGAB'.index(pitch[0]) - 2
    y = top + 40 - step * 5
    parts = [f'<ellipse cx="{x}" cy="{y}" rx="6" ry="4" transform="rotate(-18 {x} {y})" fill="black"/>']
    down = step >= 4
    sx = x - 5 if down else x + 5
    end = y + 30 if down else y - 30
    parts.append(line(sx, y, sx, end, 1.4))
    if duration == 1:
        dy = -17 if down else 17
        parts.append(f'<path d="M{sx},{end} q{18 if not down else -18},{dy/2} 3,{dy}" fill="none" stroke="black" stroke-width="2"/>')
    if duration == 3:
        parts.append(f'<circle cx="{x + 12}" cy="{y - 3 if step % 2 == 0 else y}" r="2"/>')
    return parts


def engrave(section, lyrics):
    # One two-bar lyric line per system leaves comfortable space for underlay.
    rows = lyrics.splitlines()
    height = 110 + len(rows) * 125
    title = {'PreChorus': 'Pre-chorus', 'CommunalRefrain': 'Communal refrain'}.get(section, section.replace('Verse', 'Verse ').replace('Bridge', 'Bridge '))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img">',
             f'<title>The Devourance — {escape(title)}</title>', '<rect width="100%" height="100%" fill="white"/>',
             '<g fill="black" font-family="Georgia, DejaVu Serif, serif">',
             text(500, 30, 'The Devourance — ' + title, 23),
             text(500, 58, 'A minor • 6/8 • Dotted quarter = 54–60 • Unison or octaves', 16)]
    for index, lyric in enumerate(rows):
        y = 105 + index * 125
        parts.extend(line(35, y + i * 10, 965, y + i * 10) for i in range(5))
        parts += [text(58, y + 37, '𝄞', 53), text(102, y + 17, '6', 18), text(102, y + 37, '8', 18), text(35, y - 13, index * 2 + 1, 11)]
        chords = (CHORUS_CHORDS if section == 'Chorus' else VERSE_CHORDS)[index % 4]
        parts += [text(145, y - 16, chords[0], 18), text(565, y - 16, chords[1], 18)]
        words, pitches, durations = setting(section, index, lyric)
        elapsed = 0
        for word, pitch, duration in zip(words, pitches, durations):
            x = 150 + elapsed * 68
            parts.extend(note(x, y, pitch, duration))
            parts.append(text(x, y + 73, word, 17))
            elapsed += duration
        parts += [line(540, y, 540, y + 40), line(965, y, 965, y + 40)]
        if index == len(rows) - 1:
            parts.append(line(960, y, 960, y + 40, 2))
    parts += [text(500, height - 15, 'No key-signature accidentals. Breathe at line endings; retain the two-beat lilt.', 14), '</g></svg>']
    (ROOT / f'TheDevourance-{section}.svg').write_text('\n'.join(parts) + '\n', encoding='utf-8')


def musicxml():
    """Portable notation source for later re-engraving in score editors."""
    import xml.etree.ElementTree as ET
    score = ET.Element('score-partwise', version='4.0')
    work = ET.SubElement(score, 'work')
    ET.SubElement(work, 'work-title').text = 'The Devourance — section reference score'
    listing = ET.SubElement(score, 'part-list')
    desc = ET.SubElement(listing, 'score-part', id='P1')
    ET.SubElement(desc, 'part-name').text = 'Voice'
    part = ET.SubElement(score, 'part', id='P1')
    number = 0
    for section, lyrics in SECTIONS.items():
        for index, lyric in enumerate(lyrics.splitlines()):
            words, pitches, durations = setting(section, index, lyric)
            elapsed = 0
            for syllable_index, (word, pitch, duration) in enumerate(zip(words, pitches, durations)):
                if elapsed % 6 == 0:
                    number += 1
                    measure = ET.SubElement(part, 'measure', number=str(number))
                    if number == 1:
                        attrs = ET.SubElement(measure, 'attributes')
                        ET.SubElement(attrs, 'divisions').text = '2'
                        key = ET.SubElement(attrs, 'key')
                        ET.SubElement(key, 'fifths').text = '0'
                        ET.SubElement(key, 'mode').text = 'minor'
                        time = ET.SubElement(attrs, 'time')
                        ET.SubElement(time, 'beats').text = '6'
                        ET.SubElement(time, 'beat-type').text = '8'
                        clef = ET.SubElement(attrs, 'clef')
                        ET.SubElement(clef, 'sign').text = 'G'
                        ET.SubElement(clef, 'line').text = '2'
                        direction = ET.SubElement(measure, 'direction')
                        dtype = ET.SubElement(direction, 'direction-type')
                        met = ET.SubElement(dtype, 'metronome')
                        ET.SubElement(met, 'beat-unit').text = 'quarter'
                        ET.SubElement(met, 'beat-unit-dot')
                        ET.SubElement(met, 'per-minute').text = '56'
                    if index == 0 and elapsed == 0:
                        direction = ET.SubElement(measure, 'direction')
                        dtype = ET.SubElement(direction, 'direction-type')
                        ET.SubElement(dtype, 'rehearsal').text = section
                    chords = (CHORUS_CHORDS if section == 'Chorus' else VERSE_CHORDS)[index % 4]
                    chord = chords[0 if elapsed == 0 else 1]
                    harmony = ET.SubElement(measure, 'harmony')
                    root = ET.SubElement(harmony, 'root')
                    ET.SubElement(root, 'root-step').text = chord[0]
                    ET.SubElement(harmony, 'kind').text = 'minor' if chord.endswith('m') else 'major'
                n = ET.SubElement(measure, 'note')
                p = ET.SubElement(n, 'pitch')
                ET.SubElement(p, 'step').text = pitch[0]
                ET.SubElement(p, 'octave').text = pitch[1]
                ET.SubElement(n, 'duration').text = str(duration)
                ET.SubElement(n, 'type').text = 'eighth' if duration == 1 else 'quarter'
                if duration == 3:
                    ET.SubElement(n, 'dot')
                ly = ET.SubElement(n, 'lyric')
                continuation = word.endswith('-')
                previous = words[syllable_index - 1].endswith('-') if syllable_index else False
                ET.SubElement(ly, 'syllabic').text = ('middle' if continuation else 'end') if previous else ('begin' if continuation else 'single')
                ET.SubElement(ly, 'text').text = word.rstrip('-')
                elapsed += duration
    ET.indent(score)
    ET.ElementTree(score).write(ROOT / 'TheDevourance.musicxml', encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    for section, lyrics in SECTIONS.items():
        engrave(section, lyrics)
    musicxml()
    print('Generated ten SVG scores and MusicXML; checked syllable alignment and complete 6/8 bars.')
