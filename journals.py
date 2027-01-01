# The explorers' journals. build.py turns each one into a written book.
#
# $(red_w) and friends are filled in by the game from the real beacon positions:
#   <colour>_w  wing the beacon is in (north, east, south, west)
#   <colour>_f  paces from the Reception bell into that wing
#   <colour>_t  direction of the turn after that
#   <colour>_s  paces after the turn
#   blue_x      the WRONG wing, only for Corin (it is always the red beacon's wing)
#
# Who knows what (no journal is enough on its own):
#   where to count from, compass ... Ines      one beacon per wing ......... Ines
#   beacons need a battery ......... Tomas     all four, door behind desk .. Samuel, Lena
#   RED     first leg Tomas, Corin   turn Priya
#   YELLOW  first leg Priya          turn Walter
#   GREEN   first leg Walter         turn Hana
#   BLUE    first leg Samuel         turn Lena      FALSE first leg: Corin
#
# How players can tell that Corin is wrong about BLUE:
#   1. he puts it in the same wing as RED, and Ines says there is one per wing
#   2. he says the ceiling lights turned; Walter, Hana and the ceiling itself say they did not
#   3. Hana says outright that his directions went bad; Samuel gives the real wing
COLOURS = ['red', 'yellow', 'green', 'blue']
JOURNALS = [
 dict(title="Survey Notes", author="Ines Moreau", role="land surveyor", pages=[
"""Ines Moreau
Land surveyor

Day 1
I leaned on a wall in a car park and the wall let me through.

So I do the one thing I know how to do. I measure.""",
"""Day 3
There is one dark stone in the floor every four paces. Everywhere.

Somebody laid this place out on a grid. Good. A grid can be mapped.""",
"""Day 5
A real room at last: a reception, with a long desk and a bell.

Each doorway has a sign. North wing, east wing, south wing, west wing.""",
"""Day 6
I count every distance from that bell, and I told the others to do the same.

If we all start at the bell, our notes will fit together.""",
"""Day 9
My compass broke in the best way. The needle ignores north. It points at the bell.

If you find me, take it.""",
"""Day 12
The others found dead beacons. Four of them. One in each wing, never two in the same.

Tomas knows how to wake one. I only know where the middle is.""",
"""Day 14
He stands at the end of corridors.

I measured how far. Then I measured again.

I have stopped measuring."""]),

 dict(title="Night Shift Log", author="Tomas Reyes", role="night electrician", pages=[
"""Tomas Reyes
Night electrician

Day 2
The lights hum all night. It is company. I fixed a lamp for free. It went bad again behind my back.""",
"""Day 8
The ceiling lights stop, and there in the dark is a room with a black pillar. RED glass on top.

It is not broken. It has no power.""",
"""Day 8, later
There is a slot in the base. It takes a flashlight battery.

I pushed one in and red light went up to the ceiling. I cried a little.""",
"""How to get near it:
from the bell, go $(red_f) paces into the $(red_w) wing.

Then you have to turn. I wrote that part on my hand.""",
"""Day 9
Burned the hand on a lamp. Priya cleaned it. She writes everything down, so ask her for the rest.""",
"""Day 11
Went back. The red one is dark again and the battery is gone.

Somebody pulled it out.

Who would do that?"""]),

 dict(title="Patient Notes", author="Priya Nair", role="nurse", pages=[
"""Priya Nair
Nurse

Day 4
Eight of us. Same complaints: no sleep, and the feeling that someone is standing just behind the door.""",
"""Day 9
T. Reyes, burned hand. He made me copy the writing on it before I cleaned it:

"RED. After the long walk, turn $(red_t). $(red_s) paces." """.strip(),
"""Day 12
Found one myself. YELLOW glass.

From the bell, $(yellow_f) paces into the $(yellow_w) wing. After that I was running. I did not count the turn.""",
"""Day 13
Walter went back and counted it for me.

Walter is seventy-one and is not afraid of anything.""",
"""Day 15
C. Vale, student. Pulse 140. Says the ceiling lights have turned around.

He goes through our bags at night. He only takes batteries.""",
"""Day 17
When you look at the man, he leaves. When you look away, he has only moved.

I do not have a treatment for this."""]),

 dict(title="Walter's Book", author="Walter Boone", role="janitor", pages=[
"""Walter Boone
Janitor

I cleaned offices for forty years.

This one does not get clean.""",
"""Day 13
For the nurse.

YELLOW: at the end of the long walk, turn $(yellow_t). $(yellow_s) paces. There it stands, dead as a doornail.""",
"""Day 16
Found a GREEN one.

$(green_f) paces from the bell, in the $(green_w) wing. Then you turn off, and there my knee gave up.

Hana went on with her camera.""",
"""Day 18
The boy Corin asked me which way the ceiling lights run.

Long side east to west, son. Same as the day I came.

He did not like that.""",
"""Day 20
I draw chalk arrows on the floor so I can find my way back.

Somebody turns them around."""]),

 dict(title="MAP OF EVERYTHING", author="Corin Vale", role="geography student", pages=[
"""Corin Vale
Geography student

Day 2
A place nobody has ever mapped! This is the best thing that has ever happened to me.""",
"""Day 10
Checked Tomas and his beacon. He is right.

RED: $(red_w) wing, $(red_f) paces from the bell.

My map works.""",
"""Day 11
The ceiling lights used to run east to west. Today they run north to south.

Nobody else noticed. I turned my map to match.""",
"""Day 14
They all say the lights never moved. They practised saying it.

I turned the map again. Now it fits. Now it fits.""",
"""Day 16
I know where BLUE is and they do not.

BLUE: $(blue_x) wing, $(blue_f) paces from the bell.

Go and look. Go and look. Go and look.""",
"""Day 17
The lights are how HE finds us. Every one I put out is a favour to you.

My coat is full of batteries. They are warm. They tick.""",
"""day
he is very polite

he waits until i stop looking

the lights run north
the lights run north
the lights run"""]),

 dict(title="Contact Sheet", author="Hana Okabe", role="photographer", pages=[
"""Hana Okabe
Photographer

Day 6
Forty frames left. I photograph ceilings. A ceiling cannot look back.""",
"""Day 16
GREEN, for Walter and his knee:

when the long walk ends, turn $(green_t), $(green_s) paces.

Green glass, no power. Frame 22.""",
"""Day 17
Put frame 3 next to frame 31. Two weeks apart.

The lights run east to west in both. They never moved.

Corin's map did.""",
"""So do not go where Corin sends you.

He still counts well. He counts every step out loud. It is his directions that went bad.""",
"""Day 19
Frame 38: a corridor, empty.

Frame 39: the same corridor, not empty.

I did not take frame 39."""]),

 dict(title="Guard Report", author="Samuel Adeyemi", role="security guard", pages=[
"""Samuel Adeyemi
Security
Post: Reception

Day 5
Nobody signs in.
Nobody signs out.""",
"""Day 8
Four dark squares in the wall behind the desk.

Tonight the first one turned red, and Tomas came back shouting that he had lit his beacon. The wall knows.""",
"""Day 15
Four squares, four beacons. Between the squares the wall sounds hollow.

I think it is a door. I think it wants all four lit at once.""",
"""Day 18
Went to see BLUE for myself.

$(blue_f) paces from the bell, $(blue_w) wing. Then my lamp died and I came back.

Lena has a better lamp.""",
"""Day 21
For the record: each time a light comes on, he stands nearer.

One light, one step.

Light them anyway."""]),

 dict(title="Last Page", author="Lena Fischer", role="courier", pages=[
"""Lena Fischer
Courier

Day 19
I deliver things. I think I am the last one who still writes.""",
"""Day 20
BLUE, for Samuel:

after the long walk, turn $(blue_t). $(blue_s) paces.

The glass is cold, like a window at night.""",
"""Day 22
I know the way to all four now. I do not have four batteries.

Corin had them. Nobody can find Corin.""",
"""Day 23
Lit one. He was closer when I turned around.

Lit two. He did not bother to hide.""",
"""Day 24
Nobody is left to put them out again. Light all four and they will stay lit.

Then go back to the bell. The way out is behind the desk.""",
"""I do not know what is on the other side.

It is not this. That is enough."""]),
]

# ---------- does every page fit in the book screen? (114 pixels wide, 14 lines) ----------
_W = {c: 1 for c in "i!,.:;|'"}
_W.update({'l': 2, '`': 2, 'I': 3, 't': 3, '[': 3, ']': 3, ' ': 3, '"': 3, '(': 3, ')': 3, '*': 3, 'f': 4, 'k': 4, '<': 4, '>': 4, '{': 3, '}': 3, '@': 6, '~': 6})
def width(s): return sum(_W.get(c, 5) + 1 for c in s)
def lines(page):
    n = 0
    for para in page.split('\n'):
        cur = ''; n += 1
        for word in para.split(' '):
            new = word if not cur else cur + ' ' + word
            if width(new) > 114: n += 1; cur = word
            else: cur = new
    return n
def widest(page):
    for c in COLOURS:
        for k, v in dict(w='north', t='north', x='north', f='128', s='64').items(): page = page.replace(f'$({c}_{k})', v)
    return page
def check():
    for j in JOURNALS:
        assert len(j['title']) <= 32, j['title']
        for i, p in enumerate(j['pages'], 1):
            assert '$(' not in widest(p), (j['title'], i)
            assert lines(widest(p)) <= 14, (j['title'], i, lines(widest(p)))
            p.encode('ascii')
if __name__ == '__main__':
    check(); print('journals fit:', sum(len(j['pages']) for j in JOURNALS), 'pages, longest', max(lines(widest(p)) for j in JOURNALS for p in j['pages']), 'lines')
