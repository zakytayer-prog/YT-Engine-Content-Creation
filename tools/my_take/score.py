"""Code-built tense score for My Take 001. All cues come from timeline.json (trimmed voice times)."""
import json, numpy as np, soundfile as sf
SR = 48000
tl = json.load(open('timeline.json')); S = {s['i']: s for s in tl['segments']}
DUR = tl['duration']; N = int(DUR * SR); t = np.arange(N) / SR
rng = np.random.default_rng(4242)

def env(points):
    """piecewise-linear envelope from [(time, value), ...]"""
    xs, ys = zip(*points); return np.interp(t, xs, ys)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y

def place(buf, sound, at, gain=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sound))
    if 0 <= i < len(buf): buf[i:j] += gain * sound[:j - i]

# --- one-shot sounds
def thump(f0=52, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 1.5 * np.exp(-tt * 30)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 9)
def heartbeat(): s = np.zeros(int(0.6 * SR)); s[:len(thump())] += thump(); b = thump(46) * 0.7; s[int(.17*SR):int(.17*SR)+len(b)] += b; return s
def tick(bright=1.0):
    n = int(0.05 * SR); tt = np.arange(n) / SR
    click = np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 260) + 0.5 * rng.standard_normal(n) * np.exp(-tt * 400)
    wood = np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 120)
    return bright * click + 0.6 * wood
def glitch(d):
    n = int(d * SR); tt = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * rng.uniform(300, 1400) * tt)) * 0.5
    return (sq + 0.4 * rng.standard_normal(n)) * np.exp(-tt * 25)

mix = np.zeros(N)

# --- 1. low drone, A minor (A1 + E2 + A2), slow breathing; thickens for "the end"
drone = (np.sin(2*np.pi*55*t) + 0.6*np.sin(2*np.pi*82.41*t) + 0.35*np.sin(2*np.pi*110.3*t)) * (0.85 + 0.15*np.sin(2*np.pi*0.11*t))
saw = sum(np.sin(2*np.pi*55.4*k*t) / k for k in range(1, 14)) * 0.5
saw = lowpass(saw, 260)
s9, s15, s18, s19, s20, s21 = S[9]['start'], S[15]['start'], S[18]['start'], S[19]['start'], S[20]['start'], S[21]['start']
d_env = env([(0,0),(2.4,0),(3.0,.25),(14.05,.3),(15,.5),(22.14,.55),(33.4,.8),(57.9,.7),(64.6,.55),(69.4,.7),(S[19]['end'],1.0),(S[19]['end']+.02,.35),(s21-.6,.25),(s21,0),(DUR,0)])
th_env = env([(0,0),(22.14,0),(27,.35),(33.4,.55),(36,.25),(61.5,.4),(64.6,.3),(69.4,.4),(S[19]['end'],.9),(S[19]['end']+.02,0),(DUR,0)])
mix += 0.30 * drone * d_env + 0.35 * saw * th_env

# --- 2. thin high line, rising slowly (A5 glide up a quarter tone), with a Bb cluster for tension
pitch = 880 * 2 ** (env([(0,0),(22.14,0),(33.4,.35),(64.6,.5),(S[19]['end'],1.0),(DUR,1.0)]) / 12)
vib = 1 + 0.004 * np.sin(2*np.pi*5.2*t)
hi = np.sin(2*np.pi*np.cumsum(pitch*vib)/SR) + 0.5*np.sin(2*np.pi*np.cumsum(pitch*1.003)/SR)
cl = np.sin(2*np.pi*932.33*t) * 0.6
h_env = env([(0,0),(22.14,0),(30,.12),(33.4,.18),(40,.08),(57.9,.14),(64.6,.12),(69.4,.18),(S[19]['end'],.45),(S[19]['end']+.02,0),(DUR,0)])
c_env = env([(0,0),(29.76,0),(33.4,.10),(36,0),(61.5,0),(64.2,.1),(69.4,.06),(S[19]['end'],.3),(S[19]['end']+.02,0),(DUR,0)])
mix += h_env * hi * 0.35 + c_env * cl * 0.35

# --- 3. distorted noise texture under the "all gone" swell
tex = np.tanh(3 * lowpass(rng.standard_normal(N), 700)) * env([(0,0),(61.5,0),(64.2,.08),(64.6,0),(69.4,0),(S[19]['end'],.5),(S[19]['end']+.02,0),(DUR,0)])
mix += 0.25 * tex

# --- 4. hook: fast-forward ticks speeding up + glitches, hard stop at the stamp (2.4s)
x = 0.05; gap = 0.13
while x < 2.35:
    place(mix, tick(.7), x, 0.35); x += gap; gap = max(0.045, gap * 0.93)
for g in (0.6, 1.1, 1.5, 1.9, 2.2): place(mix, glitch(0.09), g, 0.22)
place(mix, thump(40, .8), 2.4, 1.1)            # the stamp lands

# --- 5. heartbeat pulse: soft in the hype, gone at the turn, back and speeding up for "anyone can"
def beats(a, b, bpm0, bpm1, gain):
    x = a
    while x < b:
        place(mix, heartbeat(), x, gain); f = (x - a) / max(1e-6, b - a); x += 60 / (bpm0 + (bpm1 - bpm0) * f)
beats(4.07, 14.0, 70, 70, 0.30)
beats(s9, S[15]['start'], 70, 84, 0.45)
beats(S[14]['start'], 61.4, 88, 96, 0.55)       # channels multiplying
beats(s18, S[19]['end'] - .1, 76, 100, 0.65)     # the swell

# --- 6. dry clock for "a year, two at most"
x = S[17]['start']
while x < s18: place(mix, tick(1.0), x, 0.55); x += 0.5

# --- 7. silence from "we'll see"; one low hit on the end frame
mix[int((s21 - .05) * SR):] *= 0
place(mix, thump(38, 1.2), tl['voice_end'] + 0.15, 0.7)

mix /= np.max(np.abs(mix)) + 1e-9
sf.write('score.wav', (mix * 0.9).astype(np.float32), SR)
print('score', round(DUR, 2), 's')
