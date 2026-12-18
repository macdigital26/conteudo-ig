"""Batida original estilo trap/hip-hop (808 pesado, hi-hats com rolos, sinos), feita de raiz.
Referência de ambiente dada pelo Diogo em 2026-12-18 (instrumental hip-hop ~108 BPM); nada é copiado.

Uso: musica_trap.py <saida.wav> <duracao s> <bpm> <variante 0|1|2> <cortes,...> <pops,...>
Variante muda a progressão, o padrão do 808 e a melodia, para os vídeos não soarem iguais.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

out, D, BPM, V = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
cuts, pops = [[float(x) for x in a.split(",") if x] for a in sys.argv[5:7]]
SR = 44100
N = int(D * SR)
L = np.zeros(N + SR * 4)
R = L.copy()
rng = np.random.default_rng(11 + V)
b = 60 / BPM
BAR = 4 * b
f = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
flt = lambda x, c, k: sosfilt(butter(2, c, k, fs=SR, output="sos"), x)


def put(x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(L) - i)
    if n > 0:
        L[i:i + n] += x[:n] * g * np.sqrt((1 - pan) / 2)
        R[i:i + n] += x[:n] * g * np.sqrt((1 + pan) / 2)


# progressões em ré menor / fá menor (i-VI-III-VII e variações)
PROG = [
    [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])],   # Dm Bb F C
    [(38, [62, 65, 69]), (36, [60, 64, 67]), (34, [62, 65, 70]), (33, [61, 64, 69])],   # Dm C Bb A
    [(41, [60, 65, 68]), (37, [61, 65, 68]), (39, [63, 67, 70]), (36, [60, 63, 67])],   # Fm Db Eb Cm
][V % 3]
P808 = [[(0, 1.4), (1.5, .9), (2.75, 1.2)], [(0, 1.1), (.75, .6), (2.5, 1.4)], [(0, 1.9), (2.25, .6), (3, .9)]][V % 3]
MEL = [[0, 2, 1, 2, 0, 1, 2, 1], [2, 1, 0, 1, 2, 2, 1, 0], [0, 1, 2, 2, 1, 0, 1, 2]][V % 3]


def b808(m, d, glide=None):
    t = T(d)
    fr = f(m) * (1 + .5 * np.exp(-t * 40))
    if glide is not None:
        fr = fr * 2 ** ((glide - m) / 12 * np.clip((t - d * .6) / (d * .3), 0, 1))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.tanh(2.2 * np.sin(ph)) * np.exp(-t * 1.2) * np.minimum(1, (d - t) / .03)
    return x


def kick():
    t = T(.18)
    return np.sin(2 * np.pi * (55 * t + 90 * (1 - np.exp(-t * 45)) / 45)) * np.exp(-t * 22) + .3 * rng.standard_normal(len(t)) * np.exp(-t * 300)


def clap():
    t = T(.25)
    n = flt(rng.standard_normal(len(t)), [1200, 6000], "band")
    env = sum(np.exp(-np.maximum(0, t - o) * 60) * (t >= o) for o in (0, .011, .022)) * .5 + np.exp(-t * 14) * .6
    return n * env


def hat(d=.04, op=False):
    t = T(.25 if op else d * 3)
    return flt(rng.standard_normal(len(t)), 8000, "high") * np.exp(-t / (.08 if op else d) * 2.5)


def bell(m, d=1.2):
    t = T(d)
    x = np.sin(2 * np.pi * f(m) * t + 2.2 * np.exp(-t * 4) * np.sin(2 * np.pi * f(m) * 3.5 * t))
    return x * np.exp(-t * 3) * np.minimum(1, t / .003)


def pad(ch, d):
    t = T(d)
    x = sum(np.sin(2 * np.pi * f(m) * t * k) for m in ch for k in (1, 1.003, .997)) / 9
    return flt(x, 1500, "low") * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4)


def whoosh():
    t = T(.7)
    return flt(rng.standard_normal(len(t)), [400, 4000], "band") * np.sin(np.pi * t / .7) ** 3


def blip():
    t = T(.15)
    return np.sin(2 * np.pi * (900 * t + 600 * t * t)) * np.exp(-t * 28)


bar = 0
t0 = 0.0
ent = BAR  # a bateria entra no 2.º compasso; o 1.º é só sinos e pad
while t0 < D:
    root, ch = PROG[bar % 4]
    put(pad(ch, BAR), t0, .10)
    for j, k in enumerate(MEL):
        m = ch[k] + 12 + (12 if (bar % 2 and j == 6) else 0)
        put(bell(m), t0 + j * b / 2, .085, (-.4, .4)[j % 2])
    if t0 >= ent - .01:
        nxt = PROG[(bar + 1) % 4][0]
        for i, (s, d) in enumerate(P808):
            gl = nxt if (i == len(P808) - 1 and bar % 2) else None
            put(b808(root, min(d, 4 - s) * b, gl), t0 + s * b, .4)
            put(kick(), t0 + s * b, .45)
        for s in (1, 3):
            put(clap(), t0 + s * b, .32)
        for j in range(8):
            put(hat(), t0 + j * b / 2, .09 if j % 2 else .12, .25)
        if bar % 2:  # rolo de 1/16 e tercinas no fim do compasso
            for j in range(4):
                put(hat(.025), t0 + 3 * b + j * b / 4, .08, .25)
            for j in range(3):
                put(hat(.02), t0 + 3.5 * b + j * b / 6, .07, .25)
        else:
            put(hat(op=True), t0 + 2.5 * b, .06, -.2)
    t0 += BAR
    bar += 1

for c in cuts:
    put(whoosh(), c - .35, .18)
for p in pops:
    put(blip(), p, .14)

x = np.stack([L, R], 1)[:N]
fo = int(1.2 * SR)
x[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
x[: int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]
x = np.tanh(x * 1.4)
x /= np.abs(x).max()
wavfile.write(out, SR, (x * .88 * 32767).astype(np.int16))
