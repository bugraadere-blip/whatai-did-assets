"""Royalty-free generated soundtrack for reels: soft chord pad, light beat, whooshes on scene changes."""
import wave
import numpy as np

SR = 44100


def _note(f):
    return 440.0 * 2 ** ((f - 69) / 12)


def soundtrack(path, total, cuts, bpm=96, seed=0, hits=(), booms=()):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    # chord pad (Am - F - C - G), two beats... one bar each
    chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
    bar = 4 * 60 / bpm
    for b in range(int(total / bar) + 1):
        a, z = int(b * bar * SR), min(n, int((b + 1) * bar * SR))
        if a >= n:
            break
        seg = t[a:z] - b * bar
        env = np.minimum(1, seg / 0.4) * np.minimum(1, (bar - seg) / 0.4)
        for m in chords[b % 4]:
            f = _note(m)
            out[a:z] += 0.05 * env * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2 * f * seg + 0.5))
        bass = _note(chords[b % 4][0] - 12)
        out[a:z] += 0.07 * env * np.sin(2 * np.pi * bass * seg)

    # soft kick on every beat, hat on off-beats
    beat = 60 / bpm
    k = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-k * 30)) * k) * np.exp(-k * 14) * 0.35
    h = np.arange(int(0.05 * SR)) / SR
    for i in range(int(total / beat) + 1):
        s = int(i * beat * SR)
        if s < n:
            e = min(n, s + len(kick)); out[s:e] += kick[: e - s]
        s2 = int((i + 0.5) * beat * SR)
        if s2 < n:
            hat = rng.standard_normal(len(h)) * np.exp(-h * 90) * 0.04
            e = min(n, s2 + len(hat)); out[s2:e] += hat[: e - s2]

    # whoosh before each cut
    for c in cuts:
        w = int(0.45 * SR); s = int(c * SR) - w // 2
        if s < 0 or s + w > n:
            continue
        noise = rng.standard_normal(w)
        noise = np.convolve(noise, np.ones(40) / 40, mode="same")
        env = np.sin(np.linspace(0, np.pi, w)) ** 2
        out[s:s + w] += noise * env * 0.5

    # soft tick on every word pop, deep boom on stat reveals (kinetic reels)
    tk = np.arange(int(0.06 * SR)) / SR
    tick = np.sin(2 * np.pi * 1800 * tk) * np.exp(-tk * 70) * 0.06
    for c in hits:
        s = int(c * SR)
        if 0 <= s < n:
            e = min(n, s + len(tick)); out[s:e] += tick[: e - s]
    bk = np.arange(int(0.8 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 120 * np.exp(-bk * 18)) * bk) * np.exp(-bk * 5) * 0.6
    for c in booms:
        s = int(c * SR)
        if 0 <= s < n:
            e = min(n, s + len(boom)); out[s:e] += boom[: e - s]

    # fade in/out, normalize
    fade = int(0.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / (np.abs(out).max() + 1e-9) * 0.6
    pcm = (np.repeat(out[:, None], 2, axis=1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
