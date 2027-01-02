"""Makes the three camcorder recordings out of nothing: no sample, no voice of a real person.
From the mod folder:  python -B tools/tapes.py   (needs numpy, scipy and soundfile)

A voice is a buzz at the pitch of the throat, shaped by the resonances of the mouth. What makes it a scream is roughness
(the loudness shakes 50 to 100 times a second), a pitch that breaks, and a microphone that cannot take it."""
import numpy as np, soundfile as sf
from scipy import signal
from scipy.interpolate import CubicSpline

RATE = 44100
OUT = 'src/main/resources/assets/backrooms/sounds'
n_of = lambda seconds: int(seconds * RATE)

def drift(n, hz, r):
    """A random curve between -1 and 1 that turns about [hz] times a second."""
    k = max(4, int(n / RATE * hz) + 3)
    return np.clip(CubicSpline(np.arange(k), r.uniform(-1, 1, k))(np.linspace(0, k - 1, n)), -1.2, 1.2)
def curve(n, *points):
    """Straight lines through (place from 0 to 1, value)."""
    return np.interp(np.linspace(0, 1, n), [p[0] for p in points], [p[1] for p in points])
def band(x, low, high, order=2): return signal.sosfilt(signal.butter(order, [low, high], 'band', fs=RATE, output='sos'), x)
def lowpass(x, hz, order=2): return signal.sosfilt(signal.butter(order, hz, 'low', fs=RATE, output='sos'), x)
def level(x, rms): return x * rms / (np.sqrt(np.mean(x ** 2)) + 1e-9)

def buzz(f0, tilt, top=9500):
    """Vocal folds: every overtone of the pitch f0 up to [top], weaker and weaker."""
    f0 = f0.astype(np.float32); phase = np.remainder(np.cumsum(f0, dtype=np.float64) / RATE, 1).astype(np.float32); out = np.zeros(len(f0), np.float32)
    for h in range(1, int(top / f0.min()) + 1):
        out += np.float32(h ** -tilt) * np.sin(np.float32(2 * np.pi) * h * phase + np.float32((0.7 * h * h) % 6.2832)) * np.clip((top - h * f0) / (top * np.float32(.16)), 0, 1)
    return out.astype(np.float64)
def mouth(x, *shapes):
    """Resonances (frequency, width, strength), moving from one shape to the next during the sound."""
    f, t, s = signal.stft(x, RATE, nperseg=1024, noverlap=768)
    at = np.linspace(0, len(shapes) - 1, len(t)); gain = np.full(s.shape, 0.015)
    for i in range(len(shapes[0])):
        c, w, g = (np.interp(at, range(len(shapes)), [shape[i][k] for shape in shapes]) for k in range(3))
        gain += g / (1 + ((f[:, None] - c) / (w / 2)) ** 2)
    y = signal.istft(s * gain, RATE, nperseg=1024, noverlap=768)[1]
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]

A = ((1020, 190, 1), (1650, 220, .75), (2950, 330, .6), (3900, 420, .4), (5000, 600, .2))
E = ((760, 170, 1), (1950, 240, .7), (2850, 330, .55), (3800, 420, .35), (4900, 600, .2))
O = ((560, 140, 1), (1020, 180, .6), (2600, 320, .25), (3500, 420, .15), (4700, 600, .08))
BEAST = ((170, 90, 1), (480, 170, .9), (1050, 300, .5), (2100, 600, .28), (3300, 900, .12))
MAW = ((260, 120, 1), (760, 240, .9), (1450, 380, .55), (2500, 700, .3), (3700, 900, .15))

def scream(seconds, pitch, agony, r, shapes=(A, A, E)):
    n = n_of(seconds); up = min(.3, .11 / seconds)
    f0 = pitch * curve(n, (0, .55), (up, 1.0), (.35, 1 + .22 * agony), (.7, 1.06), (.88, .8), (1, .42))
    f0 *= 1 + .05 * drift(n, 7, r) + (.012 + .03 * agony) * drift(n, 55, r)
    for _ in range(r.poisson(1.2 + 2.2 * agony * seconds / 2)):   # the voice breaks
        a = r.integers(n // 6, n - n // 6); b = min(n, a + n_of(r.uniform(.05, .16))); f0[a:b] *= r.choice([.5, .67, 1.33])
    f0 = np.maximum(signal.filtfilt(*signal.butter(1, 45, fs=RATE), f0), 90)
    x = buzz(f0, .55) + (.25 + .5 * agony) * buzz(f0 / 2, .6) * np.clip(.4 + drift(n, 5, r), 0, 1)
    x = level(x, 1) + level(signal.lfilter([1, -.85], 1, r.normal(size=n)), .35 + .35 * agony)
    x *= 1 + (.35 + .4 * agony) * np.sin(2 * np.pi * np.cumsum(72 + 22 * drift(n, 4, r)) / RATE)
    x = mouth(x, *shapes)
    x *= curve(n, (0, 0), (up * .6, 1), (.75, .95), (.93, .45), (1, 0)) * (1 + .22 * drift(n, 9, r))
    return np.tanh(level(x, .55 + .35 * agony) * 1.8)
def slowed(x, factor): return np.interp(np.arange(0, len(x) - 1, factor), np.arange(len(x)), x)

def roar(seconds, r, force=1.0):
    n = n_of(seconds); x = np.zeros(n)
    for detune in (1, 1.07, .74):
        f0 = 58 * detune * curve(n, (0, .8), (.2, 1.35), (.55, 1.1), (1, .55)) * (1 + .12 * drift(n, 11, r) + .07 * drift(n, 40, r))
        x += level(buzz(np.maximum(f0, 32), .45, 4200), 1) * (1 + .4 * drift(n, 6, r))
    x = level(x, 1) + level(lowpass(r.normal(size=n), 3200), .8)
    x *= 1 + .7 * np.sin(2 * np.pi * np.cumsum(27 + 7 * drift(n, 5, r)) / RATE)   # the flutter of a throat far too wide
    x = level(mouth(x, BEAST, MAW, MAW, BEAST), 1)
    throat = slowed(scream(seconds * .34, 640, 1, r), .33)[:n]                       # and under it, something that learned to scream
    x[:len(throat)] += .55 * level(throat, 1)
    return np.tanh(level(x * curve(n, (0, 0), (.12, .8), (.35, 1), (.7, .8), (1, 0)), .5 * force) * 2.2)
def growl(seconds, r): return lowpass(roar(seconds, r, .6), 1400)

def breath(seconds, rate, fear, r):
    n = n_of(seconds); phase = np.cumsum(rate * (1 + .18 * drift(n, 2, r))) / RATE
    puff = np.clip(np.sin(2 * np.pi * phase), 0, 1) ** 1.3 + .7 * np.clip(-np.sin(2 * np.pi * phase), 0, 1) ** 2
    air = level(band(r.normal(size=n), 500, 3200), .16) * puff
    f0 = (330 + 90 * np.sin(2 * np.pi * phase)) * (1 + .03 * drift(n, 30, r))
    return .5 * air + .8 * fear * level(mouth(buzz(f0, 1), O, E), .10) * np.clip(np.sin(2 * np.pi * phase - .5), 0, 1) ** 2 * np.clip(.3 + drift(n, 1.5, r), 0, 1)
def thud(r, weight=1.0):
    n = n_of(.28); t = np.arange(n) / RATE
    return weight * (np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 17) + .35 * level(lowpass(r.normal(size=n), 900), 1) * np.exp(-t * 55))
def crunch(r):
    n = n_of(.55); x = np.zeros(n)
    for _ in range(26): a = int(n * r.beta(1.2, 3)); m = min(n - a, n_of(.02)); x[a:a + m] += r.uniform(.3, 1) * r.normal(size=m) * np.exp(-np.arange(m) / RATE * 320)
    return np.tanh(level(band(x, 300, 5200), .28) * 2)
def room(x, seconds, wet, r):
    n = n_of(seconds); tail = r.normal(size=n) * np.exp(-np.arange(n) / RATE * 6.9 / seconds); tail = band(tail, 200, 3800)
    y = signal.fftconvolve(x, tail / np.sqrt(np.sum(tail ** 2)))
    return np.pad(x, (0, len(y) - len(x))) * (1 - wet) + wet * y

class Tape:
    def __init__(self, seconds, seed): self.x = np.zeros(n_of(seconds + 2)); self.r = np.random.default_rng(seed); self.seconds = seconds
    def add(self, at, sound, gain=1.0, far=False):
        sound = room(lowpass(sound, 1900) if far else sound, 1.5 if far else .55, .75 if far else .16, self.r)
        a = n_of(at); b = min(len(self.x), a + len(sound)); self.x[a:b] += gain * sound[:b - a]
    def steps(self, start, end, every, gain, grow=1.0):
        t = start
        while t < end: self.add(t, thud(self.r, gain * grow ** (t - start))); t += every * self.r.uniform(.88, 1.12)
    def save(self, name, cut):
        """The camera and the worn tape: automatic volume, narrow sound, wobbling speed, hiss, holes."""
        r, n = self.r, n_of(self.seconds); x = self.x[:n].copy()
        loud = np.sqrt(signal.sosfiltfilt(signal.butter(1, 2.2, fs=RATE, output='sos'), x ** 2).clip(0) + 1e-5)
        x = np.tanh(1.5 * x / (loud ** .25 + .1))
        x[n_of(cut):] = 0   # the recording stops here, the tape runs on
        t = np.arange(n) / RATE
        x = np.interp(np.arange(n) + RATE * (.0016 * np.sin(2 * np.pi * .6 * t) + .00006 * np.sin(2 * np.pi * 8.7 * t) + .0006 * drift(n, 1.1, r)), np.arange(n), x)
        x = band(x, 65, 5600)
        for _ in range(int(self.seconds / 1.8)):
            a = r.integers(n_of(.5), n - n_of(.3)); m = n_of(r.uniform(.02, .08)); x[a:a + m] *= 1 - .85 * np.hanning(m)
        x += level(band(r.normal(size=n), 1200, 9000), .011) * (1 + .3 * drift(n, 2, r)) + .006 * np.sin(2 * np.pi * 120 * t)
        for at, size in ((.05, .5), (.13, .3), (cut, .55), (cut + .09, .25), (self.seconds - .2, .4)):   # buttons and the motor
            a = n_of(at); m = min(n - a, n_of(.05)); x[a:a + m] += size * band(r.normal(size=m), 400, 4500) * np.exp(-np.arange(m) / RATE * 110)
        x *= curve(n, (0, 0), (.004, 1), (.985, 1), (1, 0)); x *= .93 / np.abs(x).max()
        with sf.SoundFile(f'{OUT}/{name}.ogg', 'w', RATE, 1, format='OGG', subtype='VORBIS') as f:
            for i in range(0, n, 4096): f.write(x[i:i + 4096])
        print(f'{name}: {n / RATE:.2f} s = {round(n / RATE * 20)} ticks'); return x

def running():
    t = Tape(17.5, 41); r = t.r
    t.add(.4, breath(6.0, 2.6, .8, r), 1.1); t.steps(.5, 6.1, .19, .30)
    t.add(3.1, growl(2.0, r), .35, far=True); t.add(5.0, growl(1.5, r), .6)
    t.add(6.25, thud(r), 1.1); t.add(6.35, crunch(r), .35)
    t.add(6.7, scream(1.1, 690, .35, r), .8); t.add(7.5, roar(2.6, r), .85)
    t.add(8.2, scream(2.3, 760, .7, r), .95); t.add(10.3, crunch(r), .8); t.add(10.75, scream(2.9, 830, 1, r), 1.0)
    t.add(11.4, roar(2.4, r), .7); t.add(13.3, crunch(r), .9); t.add(13.8, scream(1.3, 430, .9, r, (E, O, O)), .6)
    t.steps(14.7, 16.4, .62, .55); t.add(15.0, growl(1.9, r), .8)
    return t.save('tape_1', 16.9)
def hiding():
    t = Tape(18.5, 77); r = t.r
    t.add(.4, breath(7.2, 1.3, 1.0, r), .8); t.steps(1.6, 8.0, .95, .16, 1.28)
    t.add(4.2, growl(1.8, r), .3, far=True); t.add(6.6, growl(1.7, r), .7)
    t.add(8.9, roar(2.3, r), 1.0); t.add(9.25, scream(2.0, 720, .6, r), .9); t.add(9.3, thud(r), 1)
    t.add(11.5, scream(3.1, 880, 1, r), 1.0); t.add(12.1, crunch(r), .9); t.add(13.0, roar(2.5, r), .75)
    t.add(14.8, scream(1.9, 600, 1, r, (A, E, O)), .8); t.add(15.3, crunch(r), .8); t.add(16.4, breath(1.3, .9, .2, r), .6); t.add(16.5, growl(1.4, r), .9)
    return t.save('tape_2', 17.9)
def somebody_else():
    t = Tape(16.0, 113); r = t.r
    t.add(.4, breath(7.6, 1.8, .5, r), .7); t.steps(.8, 3.4, .5, .22)
    t.add(1.9, scream(1.8, 700, .6, r), .8, far=True); t.add(4.1, scream(2.4, 780, .9, r), .95, far=True); t.add(5.0, roar(2.4, r), .8, far=True)
    t.add(6.9, scream(1.2, 560, 1, r, (A, O, O)), .8, far=True); t.steps(8.0, 10.1, .17, .34); t.add(8.0, breath(2.1, 3.1, 1, r), 1.1)
    t.add(9.6, growl(1.0, r), .8); t.add(10.2, roar(2.6, r), 1.0); t.add(10.4, thud(r), 1.1)
    t.add(10.7, scream(1.7, 740, .8, r), .9); t.add(12.1, crunch(r), .9); t.add(12.5, scream(3.4, 900, 1, r), 1.0); t.add(13.2, roar(2.3, r), .8)
    return t.save('tape_3', 15.1)   # cut in the middle of the last scream

if __name__ == '__main__':
    from multiprocessing import Process
    makers = [Process(target=f) for f in (running, hiding, somebody_else)]
    for m in makers: m.start()
    for m in makers: m.join()
