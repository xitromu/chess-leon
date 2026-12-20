"""Music of the cartoon, drawn from nothing: a bright major tune for ukulele, marimba, glockenspiel, tuba and hand claps.
Two boring bars with a clock at the start, then the band comes in when Leon eats the fly. Original tune, no samples.
Also the comedy noises (fx:) of the cartoon.
"""
import numpy as np

RATE = 44100
BPM, BEAT = 120, .5
SWING = .08                                           # the off-beat comes this much of a beat late


def mhz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq, dur=1.0, bright=.5, seed=0):
    """Karplus-Strong string, a period at a time."""
    n, p = int(dur * RATE), max(2, int(RATE / freq))
    rng = np.random.default_rng(seed + int(freq))
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    buf = buf * bright + np.roll(buf, 1) * (1 - bright)
    out = np.zeros(n + p, np.float32)
    for i in range(0, n, p):
        out[i:i + p] = buf
        buf = .5 * (buf + np.roll(buf, 1)) * .994
    return out[:n] * np.minimum(1, (n - np.arange(n)) / 800)


def marimba(freq, dur=.55):
    t = np.arange(int(dur * RATE)) / RATE
    w = np.sin(6.2832 * freq * t) * np.exp(-t / .2) + .35 * np.sin(6.2832 * freq * 4 * t) * np.exp(-t / .035) + .12 * np.sin(6.2832 * freq * 10 * t) * np.exp(-t / .012)
    return (w * np.minimum(1, t / .002)).astype(np.float32)


def glock(freq, dur=1.1):
    t = np.arange(int(dur * RATE)) / RATE
    w = np.sin(6.2832 * freq * t) * np.exp(-t / .45) + .3 * np.sin(6.2832 * freq * 2.76 * t) * np.exp(-t / .12)
    return (w * np.minimum(1, t / .001)).astype(np.float32)


def tuba(freq, dur=.42):
    t = np.arange(int(dur * RATE)) / RATE
    w = sum(np.sin(6.2832 * freq * h * t + h) / h ** 1.6 for h in range(1, 6))
    return (w * np.minimum(1, t / .02) * np.minimum(1, (dur - t) / .08)).astype(np.float32)


def clap(rng):
    n = int(.11 * RATE)
    t = np.arange(n) / RATE
    x = rng.standard_normal(n).astype(np.float32)
    x = np.diff(x, prepend=0)
    env = np.exp(-t / .03) + .6 * np.exp(-np.maximum(0, t - .012) / .012) * (t > .012) + .5 * np.exp(-np.maximum(0, t - .024) / .012) * (t > .024)
    return x * env.astype(np.float32)


def shake(rng):
    n = int(.05 * RATE)
    x = np.diff(rng.standard_normal(n).astype(np.float32), prepend=0)
    return x * np.exp(-np.arange(n) / RATE / .012).astype(np.float32)


def woodblock(freq):
    t = np.arange(int(.09 * RATE)) / RATE
    return (np.sin(6.2832 * freq * t) * np.exp(-t / .018)).astype(np.float32)


def bassoon(freq, dur):
    t = np.arange(int(dur * RATE)) / RATE
    w = sum(np.sin(6.2832 * freq * h * t + h * .7) / h for h in (1, 2, 3, 4, 5, 6))
    vib = 1 + .08 * np.sin(6.2832 * 4.5 * t)
    return (w * vib * np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .1)).astype(np.float32)


UKE = {  # the four strings of a ukulele, high G tuning
    'C': (67, 60, 64, 72), 'Am': (69, 60, 64, 69), 'F': (69, 60, 65, 69), 'G': (67, 62, 67, 71),
    'Dm': (69, 62, 65, 69), 'Em': (67, 64, 67, 71), 'G7': (67, 62, 65, 71),
}
ROOT = {'C': (36, 43), 'Am': (33, 40), 'F': (29, 36), 'G': (31, 38), 'Dm': (38, 33), 'Em': (40, 35), 'G7': (31, 38)}

# bar: chord(s) and the melody (beat, midi note)
A = [
    ('G', [67, 71, 74, 76, 74, 71, 69, 67]),
    ('Em', [64, 67, 71, 74, 76, 74, 71, 67]),
    ('Am', [69, 72, 76, 79, 76, 74, 72, 69]),
    ('G', [71, 74, 79, 78, 76, 74, 71, 69]),
    ('C', [72, 76, 79, 81, 79, 76, 74, 72]),
    ('Am', [76, 72, 69, 67, 69, 72, 74, 76]),
    ('G', [74, 71, 67, 66, 67, 69, 71, 74]),
    ('G', [79, 76, 74, 71, 69, 71, 74, 67]),
]
B = [
    ('C', [76, 79, 84, 83, 81, 79, 76, 74]),
    ('Em', [79, 78, 76, 74, 71, 74, 76, 79]),
    ('Am', [81, 79, 76, 72, 74, 76, 79, 81]),
    ('G', [79, 74, 71, 69, 71, 74, 78, 79]),
    ('C', [84, 79, 76, 74, 76, 79, 81, 79]),
    ('Am', [81, 76, 72, 69, 72, 74, 76, 79]),
    ('G', [78, 79, 74, 71, 69, 71, 74, 78]),
    ('G', [79, 76, 74, 71, 69, 67, 66, 67]),
]


def music(total):
    n = int((total + 1) * RATE)
    left, right = np.zeros(n, np.float32), np.zeros(n, np.float32)
    rng = np.random.default_rng(89)
    beat = 60 / 128
    rhythm = (0, .5, .75, 1.5, 2, 2.5, 3.25, 3.5)
    form = A + B

    def keys(freq, duration=.20):
        t = np.arange(int(duration * RATE)) / RATE
        tone = np.sin(2 * np.pi * freq * t) + .28 * np.sin(4 * np.pi * freq * t)
        tone += .10 * np.sin(6 * np.pi * freq * t)
        envelope = np.minimum(1, t / .003) * np.minimum(1, (duration - t) / .012) * np.exp(-t / .12)
        return (tone * envelope).astype(np.float32)

    def bass(freq):
        t = np.arange(int(.25 * RATE)) / RATE
        tone = np.sin(2 * np.pi * freq * t) + .35 * np.sin(4 * np.pi * freq * t)
        return (tone * np.minimum(1, t / .004) * np.exp(-t / .09) * np.minimum(1, (.25 - t) / .01)).astype(np.float32)

    def kick():
        t = np.arange(int(.22 * RATE)) / RATE
        phase = 2 * np.pi * (48 * t + 4.0 * (1 - np.exp(-t * 35)))
        return (np.sin(phase) * np.exp(-t / .05) * np.minimum(1, t / .002)).astype(np.float32)

    def put(sound, at, gain, pan=0.0):
        i = int(at * RATE)
        if i >= n or i < 0:
            return
        s = sound[:n - i] * gain
        left[i:i + len(s)] += s * (1 - max(0.0, pan))
        right[i:i + len(s)] += s * (1 + min(0.0, pan))

    for step in range(8):
        put(woodblock(1400 if step % 2 else 1050), step * .5, .12)
    put(bassoon(mhz(40), .9), 0, .07)
    put(bassoon(mhz(39), .9), 1.0, .07)
    put(bassoon(mhz(38), 1.4), 2.0, .06)

    drum = kick()
    for b in range(int(np.ceil(max(0, total - 4) / (4 * beat)))):
        chord, tune = form[b % len(form)]
        t0 = 4 + b * 4 * beat
        root, fifth = ROOT[chord]
        for step, note in zip((0, .75, 1.5, 2, 2.75, 3.5), (root, root + 12, fifth, root, root + 10, fifth)):
            put(bass(mhz(note)), t0 + step * beat, .25, -.05)
        for step in (.5, 1.5, 2.5, 3.5):
            for i, note in enumerate(UKE[chord]):
                put(keys(mhz(note), .12), t0 + step * beat + i * .004, .055, -.25)
        for i, (step, note) in enumerate(zip(rhythm, tune)):
            put(keys(mhz(note), .22 if i % 3 == 0 else .15), t0 + step * beat, .27 if i % 3 == 0 else .22, .18)
        for step in (0, 1.75, 2.5):
            put(drum, t0 + step * beat, .30)
        for step in (1, 3):
            put(clap(rng), t0 + step * beat, .12, .08)
        for k in range(8):
            put(shake(rng), t0 + k * beat / 2, .04 if k % 2 else .028, -.2)
        if b % 8 == 7:
            for step, note in zip((3, 3.25, 3.5, 3.75), (tune[-1], tune[-1] + 2, tune[-1] + 4, tune[-1] + 7)):
                put(marimba(mhz(note), .16), t0 + step * beat, .15, .3)
    mix = np.stack([left, right])[:, :int(total * RATE)]
    return (mix * (.11 / np.sqrt(np.mean(mix ** 2)))).astype(np.float32)


# ---------------------------------------------------------------- comedy noises
def glide(f0, f1, dur, shape=2.0, wave='sine', decay=None):
    t = np.arange(int(dur * RATE)) / RATE
    f = f0 + (f1 - f0) * (t / dur) ** shape
    ph = 6.2832 * np.cumsum(f) / RATE
    w = np.sin(ph) if wave == 'sine' else np.sign(np.sin(ph)) * .4 + np.sin(ph) * .6
    env = np.minimum(1, t / .004) * np.minimum(1, (dur - t) / .02)
    if decay:
        env = env * np.exp(-t / decay)
    return (w * env).astype(np.float32)


def noise_band(dur, f0, f1, seed=1, env_pow=1.0):
    rng = np.random.default_rng(seed)
    n = int(dur * RATE)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    t = np.arange(n) / RATE
    y1 = y2 = 0.0
    for i in range(n):                                 # a simple resonant filter that slides from f0 to f1
        w = 2 * np.sin(np.pi * (f0 + (f1 - f0) * t[i] / dur) / RATE)
        y1 += w * (x[i] - y2 - .9 * y1)
        y2 += w * y1
        out[i] = y1
    env = np.sin(np.pi * t / dur) ** env_pow
    return (out * env / np.max(np.abs(out) + 1e-6)).astype(np.float32)


def make_fx():
    fx = {}
    fx['whip'] = glide(500, 2600, .16, 1.5) * .8                        # the tongue goes out
    fx['boing'] = np.concatenate([glide(180, 620, .09), glide(620, 300, .17, 1, decay=.09)]) * .7     # a jump
    fx['whoosh'] = noise_band(.45, 500, 2600, 3) * .8
    fx['burst'] = noise_band(.5, 3400, 500, 4, .5) * .9
    fx['slideup'] = glide(380, 1500, .55, 1.3, 'square') * .3            # a slide whistle
    fx['slidedown'] = glide(1500, 300, .5, .8, 'square') * .3
    fx['bubbleup'] = np.concatenate([glide(300 + 170 * i, 700 + 170 * i, .06) * .7 for i in range(5)])
    fx['roll'] = np.concatenate([noise_band(.07, 900, 1500, 10 + i, .7) * .9 for i in range(8)])
    fx['plod'] = np.concatenate([glide(150, 95, .16, 1, decay=.12), np.zeros(int(.2 * RATE), np.float32), glide(130, 85, .16, 1, decay=.12)]) * .9
    fx['patter'] = np.concatenate([np.concatenate([glide(900 + (i % 3) * 180, 640, .035), np.zeros(int(.075 * RATE), np.float32)]) for i in range(26)]) * .5
    fx['rattle'] = np.concatenate([np.concatenate([noise_band(.03, 2600, 2000, 20 + i, .5), np.zeros(int(.025 * RATE), np.float32)]) for i in range(9)]) * .7
    fx['pop_lid'] = np.concatenate([glide(260, 1400, .05), noise_band(.09, 3000, 900, 6, .6) * .7])
    fx['splash'] = noise_band(.36, 2600, 500, 7, .6) * .85
    fx['zoom'] = glide(300, 1000, .7, .8, 'square') * .22
    fx['rocket'] = noise_band(.8, 700, 3400, 8, .8) * .55
    return fx
