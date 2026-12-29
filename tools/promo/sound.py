"""The sound of the promo:  python3 sound.py <folder> <out.wav> [voice]
The music and the noises are made from nothing (no samples, no songs) at 120 beats a minute, so that cuts lie on beats; the narrator comes from voice.py (<folder>/voice/<voice>), and the music makes room for every word.
A cheap little advert tune that falls over at every FAIL; waiting music for the other game; three hits; the drop from the phone to the wall; the last chord. The seconds are in times.json and cut.html."""
import sys, os, json, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.io import wavfile
M = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/times.json')); FAIL = (2, 3, 3.75, 4.5, 5.25); STORE, FARM, BUILT = 6, 8.5, 12; PHONE, TAP, GAME, SAVED, GAMES, WALL, END = (M[k] for k in ('phone', 'tap', 'game', 'saved', 'games', 'wall', 'end'))
R = 48000; LEN = M['len']; N = int(R*LEN); rng = np.random.default_rng(3); T = lambda d: np.arange(int(R*d))/R
bus = {k: np.zeros((N, 2)) for k in ('drums', 'music', 'fx', 'wet')}
def put(b, t, x, g=1, pan=0, wet=0):
    i = int(t*R); x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414; n = min(len(x), N-i)
    if n > 0:
        bus[b][i:i+n] += x[:n]*g
        if wet: bus['wet'][i:i+n] += x[:n]*g*wet
f = lambda m: 440*2**((m-69)/12)
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=R, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, min(hi, R*.45), 'lp', fs=R, output='sos'), x, axis=0)
    return x
env = lambda t, a, d: np.minimum(1, t/a)*np.exp(-np.maximum(0, t-a)/d); noise = lambda d: rng.standard_normal(int(R*d)); fade = lambda x, d=.01: x*np.minimum(1, np.arange(len(x))[::-1]/(R*d))
def saw(fr, t, k=0): p = (fr*t+k) % 1; return 2*p-1
def glide(a, b, t, c): return 2*np.pi*np.cumsum(b+(a-b)*np.exp(-t/c))/R
# drums
def kick(): t = T(.42); return fade(np.tanh(1.7*np.sin(glide(190, 47, t, .032))*env(t, .001, .17))+.25*filt(noise(.42), 2500)*np.exp(-t/.004))
def clap(): t = T(.3); e = sum(np.where(t >= d, np.exp(-(t-d)/.009), 0) for d in (0, .011, .022))*.5+np.where(t >= .03, np.exp(-(t-.03)/.075), 0); return fade(filt(noise(.3), 900, 7500)*e)
def hat(d=.03): t = T(.22); return fade(filt(noise(.22), 7500)*np.exp(-t/d))
def tom(m): t = T(.35); return fade(np.sin(glide(f(m)*1.7, f(m), t, .04))*env(t, .001, .12))
def crash(): t = T(2); return fade(filt(noise(2), 4200)*np.exp(-t/.55), .2)
# notes
def marimba(m, d=.5): t = T(d); return fade((np.sin(2*np.pi*f(m)*t)+.35*np.sin(2*np.pi*f(m)*3.93*t)*np.exp(-t/.05)+.12*np.sin(2*np.pi*f(m)*9.2*t)*np.exp(-t/.02))*env(t, .002, .16))
def uke(m, d=.4): t = T(d); return fade(sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(5+3.2*k))/k**1.1 for k in range(1, 9))*np.minimum(1, t/.002))
def bass(m, d): t = T(d); x = .75*saw(f(m), t)+.5*np.sin(2*np.pi*f(m)*t); return fade(np.tanh(1.5*filt(x, None, 620))*np.minimum(1, t/.004), .02)
def stab(ms, d, cut=3800):
    t = T(d); out = np.zeros((len(t), 2))
    for m in ms:
        for k, dt in enumerate((-.11, -.04, .05, .12)): p = -.7+1.4*k/3; x = saw(f(m+dt), t, rng.random()); out[:, 0] += x*(1-p)/2; out[:, 1] += x*(1+p)/2
    e = np.minimum(1, t/.004)*(.35+.65*np.exp(-t/.13)); return filt(out/len(ms)/2, 180, cut)*e[:, None]*np.minimum(1, t[::-1]/.03)[:, None]
def lead(m, d): t = T(d); v = 1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1, t/.2); p = np.cumsum(f(m)*v)/R; x = np.sign(np.sin(2*np.pi*p))*.4+.6*(2*np.abs(2*(p % 1)-1)-1); return fade(filt(x, 200, 5200)*env(t, .004, .28), .02)
def bell(m, d=1.2): t = T(d); return fade((np.sin(2*np.pi*f(m)*t)+.5*np.sin(2*np.pi*f(m)*2.0*t)*np.exp(-t/.2)+.3*np.sin(2*np.pi*f(m)*5.4*t)*np.exp(-t/.06))*env(t, .001, .3))
# noises
def whoosh(d=.45, up=True, lo=500, hi=6500):
    n = int(R*d); x = noise(d); e = np.sin(np.pi*np.linspace(0, 1, n)**(.8 if up else .5))**2; out = np.zeros(n); B = 14
    for i in range(B): c = lo*(hi/lo)**(i/(B-1)); w = np.exp(-((np.linspace(0, 1, n) if up else np.linspace(1, 0, n))-i/(B-1))**2/.018); out += sosfilt(butter(1, [c*.8, c*1.25], 'bp', fs=R, output='sos'), x)*w
    return out*e
def pop(m=76, d=.12): t = T(d); return fade(np.sin(glide(f(m)*.55, f(m), t, .012))*env(t, .001, .035))
def buzz(m, d=.42): t = T(d); return fade(filt(saw(f(m), t)+saw(f(m)*1.012, t)+.6*saw(f(m)*.5, t), 90, 2200)*np.minimum(1, t/.004)*(.55+.45*(np.sin(2*np.pi*27*t) > 0)), .05)
def thud(): t = T(.5); return fade(np.tanh(2.2*np.sin(glide(150, 38, t, .05))*env(t, .001, .16))+.5*filt(noise(.5), 200, 1800)*np.exp(-t/.035))
def boom(d=1.3): t = T(d); return fade(np.tanh(2*np.sin(glide(110, 30, t, .12))*env(t, .002, .4))+.7*filt(noise(d), 60, 1300)*env(t, .003, .28), .1)
def clicks(d, r0, r1, m=88):
    out = np.zeros(int(R*(d+.1))); t = 0
    while t < d: x = pop(m+7*t/d, .05); i = int(t*R); out[i:i+len(x)] += x; t += 1/(r0+(r1-r0)*t/d)
    return out
def pebbles(d, rate=160):
    out = np.zeros(int(R*(d+.1)))
    for a in rng.random(int(rate*d))*d: x = noise(.02)*np.exp(-T(.02)/.003); x = filt(x, rng.uniform(900, 3500), 9000); i = int(a*R); out[i:i+len(x)] += x*rng.uniform(.2, 1)
    return out

# ---- the advert
TUNE = [(0, 76), (.25, 79), (.5, 84), (.75, 79), (1.0, 81), (1.25, 77), (1.5, 79), (1.75, 76)]
for t, m in TUNE: put('music', t, marimba(m), .34, .2)
for t in np.arange(0, 2, .5): [put('music', t+.25*k, sum(uke(m+(0 if t < 1 else 5 if t < 1.5 else 7)) for m in (60, 64, 67)), .13, -.3) for k in (0, 1)]; put('drums', t+.25, clap(), .13); put('drums', t, tom(48), .3)
t = T(.5); put('music', 1.97, fade(sum(np.sin(2*np.pi*np.cumsum(f(m)*2**(-t*2.2))/R) for m in (72, 76, 79))*np.exp(-t/.2)), .16)   # the record runs down
for a, m in zip(FAIL, (43, 42, 41, 40, 39)): put('fx', a, thud(), .75); put('fx', a+.02, buzz(m, .5), .17)
for a, m in ((.7, 88), (1.15, 90), (1.6, 90)): put('fx', a, pop(m), .12, .5)
# ---- the store
put('fx', STORE-.02, whoosh(.35), .5); put('fx', STORE+1, pop(72), .5); put('fx', STORE+1, thud(), .25); put('fx', STORE+1.06, clicks(.88, 12, 36), .14); put('fx', STORE+1.98, bell(84, .5), .22, 0, .3); put('fx', STORE+2.02, bell(91, .5), .22, 0, .3)
# ---- the waiting room
def organ(m, d): t = T(d); v = 1+.006*np.sin(2*np.pi*5.2*t); p = 2*np.pi*np.cumsum(f(m)*v)/R; return fade((np.sin(p)+.4*np.sin(2*p)+.18*np.sin(3*p))*np.minimum(1, t/.02), .06)
for k, (ms, b) in enumerate((((64, 67, 71), 48), ((65, 69, 72), 50), ((62, 65, 71), 43), ((64, 67, 72), 48), ((62, 65, 71), 43))):
    a = FARM+k*.7; put('music', a, organ(b, .3), .20); [put('music', a+.35, organ(m, .22), .075, .2) for m in ms]
for a, m, d in ((0, 79, .5), (.52, 76, .3), (.87, 77, .3), (1.22, 81, .5), (1.75, 79, .3), (2.1, 74, .3), (2.45, 76, .35), (2.8, 74, .3), (3.1, 71, .3)): put('music', FARM+a, organ(m, d), .11, -.2, .25)
for a in np.arange(FARM, BUILT, .35): put('drums', a, hat(.012), .05, .3)
for a, m in ((9.5, 79), (10.25, 83), (10.75, 86), (11.25, 91)): put('fx', a, bell(m, .7), .24, 0, .3); put('fx', a+.07, bell(m+4, .7), .18, 0, .3); put('fx', a, pop(64), .4)
# ---- nothing but three hits
x = noise(.32); s = filt(x, 700, 5200)*np.sin(np.pi*np.linspace(0, 1, len(x)))**.5*np.sign(np.sin(glide(9, 40, T(.32), .1))); put('fx', BUILT-.12, s, .30)   # the needle
for a, m in ((12.15, 33), (12.65, 33), (13.15, 36)): put('drums', a, kick(), .8); put('drums', a, clap(), .40); put('music', a, stab((m+24, m+31, m+36), .16), .45); put('music', a, bass(m, .15), .4)
put('fx', PHONE-.5, whoosh(.55, True, 300, 9000), .8); [put('drums', PHONE-.5+k*.125, clap(), .10+.07*k) for k in range(4)]
# ---- the drop.  F G Am C, two seconds each half
CH = [((65, 69, 72), 29), ((67, 71, 74), 31), ((69, 72, 76), 33), ((67, 72, 76), 36)]; RIFF = [0, .375, .75, 1.0, 1.375, 1.625]; A0, A1 = PHONE, END
MEL = {0: ((0, 84), (.25, 81), (.5, 84), (.75, 88), (1.25, 86), (1.5, 84)), 1: ((0, 83), (.25, 79), (.5, 83), (.75, 86), (1.25, 83), (1.5, 79)), 2: ((0, 84), (.25, 81), (.5, 84), (.75, 88), (1.25, 91), (1.5, 88)), 3: ((0, 88), (.5, 86), (.75, 84), (1.25, 79), (1.5, 83))}
side = np.ones(N); put('drums', A0, crash(), .35); bar = 0; a = A0
while a < A1-1e-6:
    (ms, b), c = CH[bar % 4], bar % 4; busy = a >= GAMES-1   # the phone comes with a lighter beat, the games with everything
    for r in RIFF:
        if a+r < A1: put('music', a+r, stab(ms, .22, 2600+(1300 if busy else 0)), .40 if busy else .30, 0, .12)
    for k in range(8):
        q = a+k*.25
        if q < A1: put('music', q, bass(b+(12 if k in (3, 6) else 0), .2), .42 if k % 2 else .20)
    for k in range(4):
        q = a+k*.5
        if q < A1-.01:
            put('drums', q, kick(), .85 if busy else .7); i = int(q*R); n = min(N-i, int(.26*R)); side[i:i+n] = np.minimum(side[i:i+n], .30+.70*(np.arange(n)/(.26*R))**.8)
            if k % 2: put('drums', q, clap(), .42 if busy else .28, 0, .15)
            put('drums', q+.25, hat(.05), .20 if busy else .12, .25)
            if busy: [put('drums', q+h, hat(.018), .09, -.25) for h in (.125, .375)]
    if busy or a >= GAME:
        for r, m in MEL[c]:
            if a+r < A1: put('music', a+r, lead(m, .3), .16 if busy else .10, .15, .35)
    a += 2; bar += 1
for z in (GAMES, WALL): put('drums', z, crash(), .30); put('fx', z-.45, whoosh(.45, True, 300, 9000), .5)
for z in (TAP-.5, GAMES-.5, WALL-.5): [put('drums', z+k*.125, tom(50+3*k), .30, -.4+.27*k) for k in range(4)]
# what happens on the phone
put('fx', PHONE, whoosh(.55, True, 200, 3000), .5)
for z in M['swipes']: put('fx', z-.03, whoosh(.34, True, 700, 5000), .42, .2); put('fx', z+.30, pop(69, .1), .16)
put('fx', TAP, pop(79, .15), .6); put('fx', TAP, bell(88, .7), .20, 0, .4); put('fx', M['zoom'], whoosh(1.3, True, 150, 5000), .55)
for z, m in ((.45, 84), (.7, 86), (1.0, 88), (1.45, 86), (1.8, 91), (2.1, 93)): put('fx', GAME+z, pop(m, .12), .30); put('fx', GAME+z, bell(m, .4), .08)
put('fx', GAME+.3, pebbles(2.2), .10); put('fx', SAVED, pebbles(.9), .12); put('fx', SAVED+.2, whoosh(.8, False, 150, 1500), .6)
for k, m in enumerate((72, 76, 79, 84)): put('fx', SAVED+.95+k*.085, bell(m+12, .9), .24, -.2+.13*k, .4)
# the games
put('fx', 28.1, thud(), .45); put('fx', 28.12, clicks(.4, 30, 60, 84), .10); put('fx', 28.75, whoosh(.6, True, 200, 2500), .6); put('fx', 30.0, boom(.6), .5); put('fx', 30.45, clicks(.5, 30, 60, 80), .10)
put('fx', 31.1, pebbles(1.1, 420), .16); put('fx', 31.05, thud(), .5); put('fx', 32.27, boom(), .55); put('fx', 33.5, thud(), .4)
for k, m in enumerate((79, 83, 86, 91)): put('fx', 34.05+k*.07, bell(m, .5), .16)
put('fx', 34.75, boom(1.0), .6); put('fx', 34.8, whoosh(.9, True, 150, 4000), .55)
# ---- the last chord
put('drums', END, kick(), .95); put('drums', END, crash(), .5); put('drums', END, clap(), .4, 0, .4); d = LEN-END; t = T(d)
ch = stab((60, 64, 67, 72, 76), d, 3600)/(.35+.65*np.exp(-t/.13))[:, None]; put('music', END, ch*np.exp(-t/1.5)[:, None], .40, 0, .4); put('music', END, bass(24, 2.6)*np.exp(-T(2.6)/.8), .5)
for z, ms in ((M['say']['play']-.1, (84, 88)), (M['say']['free']-.1, (91, 96))): [put('fx', z+.06*i, bell(m, 1.4), .18, .2*(-1)**i, .5) for i, m in enumerate(ms)]
# ---- the narrator: every line at one loudness, a little presence, in the middle; while a word is spoken the rest steps back
D, OUT, V = sys.argv[1], sys.argv[2], (sys.argv+['af_heart'])[3]; voice = np.zeros(N); room = np.zeros(N)
for name, at in M['say'].items():
    r, w = wavfile.read(f'{D}/voice/{V}/{name}.wav'); w = resample_poly(w.astype(float)/32768, R//1000, r//1000); w = sosfilt(butter(2, 85, 'hp', fs=R, output='sos'), w); w += .55*sosfilt(butter(1, [2300, 6500], 'bp', fs=R, output='sos'), w)
    e = np.sqrt(np.convolve(w*w, np.ones(960)/960, 'same'))+1e-6; w = w*np.clip(e/np.percentile(e, 80), .12, 9)**-.35; w *= .165/np.sqrt((w[e > .1*e.max()]**2).mean()); i = int(at*R); w = w[:N-i]; voice[i:i+len(w)] += w; room[max(0, i-int(.05*R)):i+len(w)+int(.04*R)] = 1
k = int(.16*R); room = np.convolve(np.pad(room, k, 'edge'), np.hanning(k)/np.hanning(k).sum(), 'same')[k:-k]; down = lambda db: 10**(-db*room/20)[:, None]
# ---- together
d = 1.5; ir = np.stack([noise(d), noise(d)], 1)*np.exp(-T(d)/.33)[:, None]; ir = filt(ir, 300, 6500); ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([fftconvolve(bus['wet'][:, i], ir[:, i])[:N] for i in (0, 1)], 1)
bed = bus['drums']*down(7.5)+bus['music']*side[:, None]*down(12)+(bus['fx']*.95+wet*.55)*down(7.5); bed = filt(bed, 28); bed = np.tanh(bed*1.05)/np.tanh(1.05)*.62; voice = np.tanh(voice*1.25)/1.25*1.9; mix = bed+voice[:, None]
mix[-int(.35*R):] *= np.linspace(1, 0, int(.35*R))[:, None]**1.5; mix *= .92/np.abs(mix).max(); wavfile.write(OUT, R, (mix*32767).astype(np.int16))
rms = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
for name, at in M['say'].items(): r, w = wavfile.read(f'{D}/voice/{V}/{name}.wav'); s = slice(int(at*R), int((at+len(w)/r)*R)); print(f'{name:9s} {at:5.2f}-{at+len(w)/r:5.2f}  voice over the rest: {rms(voice[s])-rms(bed[s]):4.1f} dB')
