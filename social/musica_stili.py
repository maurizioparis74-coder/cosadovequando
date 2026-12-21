"""
Musiche nostre, generate al momento (nessun diritto d'autore di terzi), in più stili.
Uso: python social/musica_stili.py uscita.wav durata seme stile
stili: 'piano' (pianoforte morbido, 84 bpm), 'marimba' (marimba e battito di mani, 116 bpm),
       'synth' (quella di musica.py, per compatibilità).
"""
import sys, wave
import numpy as np

SR = 44100


def n2f(n):
    return 440 * 2 ** ((n - 69) / 12)


def genera(dur, seed, stile):
    rng = np.random.default_rng(seed)
    t = np.arange(int(SR * dur)) / SR
    out = np.zeros_like(t)

    def nota(f, st, ln, amp, tipo):
        i0, i1 = int(st * SR), min(len(t), int((st + ln) * SR))
        if i0 >= len(t) or i1 <= i0:
            return
        tt = np.arange(i1 - i0) / SR
        if tipo == 'piano':
            w = sum(np.sin(2 * np.pi * f * k * tt) * (0.6 ** (k - 1)) * np.exp(-tt * (1.5 + k)) for k in range(1, 6))
            env = np.minimum(1, tt / 0.004)
        elif tipo == 'pad':
            w = sum(np.sin(2 * np.pi * f * k * tt * (1 + 0.003 * k)) / k ** 2 for k in range(1, 5))
            env = np.minimum(1, tt / 0.6) * np.minimum(1, (ln - tt) / 0.6)
        elif tipo == 'marimba':
            w = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)
            env = np.exp(-tt * 9) * np.minimum(1, tt / 0.002)
        elif tipo == 'basso':
            w = np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)
            env = np.exp(-tt * 3) * np.minimum(1, tt / 0.01)
        out[i0:i1] += amp * w * env

    def colpo(st, tipo, amp):
        i0 = int(st * SR)
        n = int((0.3 if tipo == 'cassa' else 0.12) * SR)
        if i0 + n >= len(t):
            return
        tt = np.arange(n) / SR
        if tipo == 'cassa':
            out[i0:i0 + n] += amp * np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 28)) * tt) * np.exp(-tt * 10)
        elif tipo == 'mani':
            r = rng.standard_normal(n)
            env = sum(np.exp(-np.maximum(0, tt - d) * 60) * (tt >= d) for d in (0, 0.011, 0.022))
            out[i0:i0 + n] += amp * r * env * 0.5
        else:  # piatto
            m = int(0.05 * SR)
            out[i0:i0 + m] += amp * rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 90)

    if stile == 'piano':
        bpm = 84
        beat = 60 / bpm
        prog = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]] if seed % 2 else \
               [[62, 65, 69, 72], [58, 62, 65, 69], [60, 64, 67, 70], [57, 60, 64, 67]]
        bar = 4 * beat
        for b in range(int(dur / bar) + 1):
            ch = prog[b % 4]
            for n in ch[:3]:
                nota(n2f(n - 12), b * bar, bar + 0.4, 0.05, 'pad')
            nota(n2f(ch[0] - 24), b * bar, bar, 0.25, 'basso')
            arp = [ch[0], ch[1], ch[2], ch[3], ch[2], ch[1], ch[2], ch[3]]
            for k in range(8):
                nota(n2f(arp[k] + (12 if k in (3, 7) else 0)), b * bar + k * beat / 2, 1.8, 0.16 if k % 2 == 0 else 0.11, 'piano')
            colpo(b * bar, 'cassa', 0.25)
            colpo(b * bar + 2 * beat, 'cassa', 0.18)
            for k in range(4):
                colpo(b * bar + k * beat + beat / 2, 'piatto', 0.025)
    else:  # marimba
        bpm = 116
        beat = 60 / bpm
        prog = [[60, 64, 67], [65, 69, 72], [57, 60, 64], [62, 65, 69]] if seed % 2 else \
               [[62, 66, 69], [67, 71, 74], [64, 67, 71], [66, 69, 73]]
        bar = 4 * beat
        ritmo = [0, 0.75, 1.5, 2, 2.75, 3.5]
        for b in range(int(dur / bar) + 1):
            ch = prog[b % 4]
            for i, pos in enumerate(ritmo):
                nota(n2f(ch[i % 3] + 12), b * bar + pos * beat, 0.6, 0.22, 'marimba')
                if i % 2 == 0:
                    nota(n2f(ch[(i + 1) % 3]), b * bar + pos * beat, 0.6, 0.12, 'marimba')
            nota(n2f(ch[0] - 24), b * bar, beat * 1.5, 0.35, 'basso')
            nota(n2f(ch[0] - 24), b * bar + 2.5 * beat, beat, 0.28, 'basso')
            for k in range(4):
                colpo(b * bar + k * beat, 'cassa', 0.4 if k % 2 == 0 else 0.25)
                if k % 2 == 1:
                    colpo(b * bar + k * beat, 'mani', 0.22)
                colpo(b * bar + k * beat + beat / 2, 'piatto', 0.04)

    fade = np.minimum(1, np.minimum(t / 0.4, (dur - t) / 1.5))
    out *= fade
    out /= np.max(np.abs(out)) * 1.15
    return (out * 32767).astype(np.int16)


if __name__ == '__main__':
    uscita, dur, seed, stile = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if stile == 'synth':
        import os, subprocess
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'musica.py'), uscita, str(dur), str(seed)], check=True)
    else:
        d = genera(dur, seed, stile)
        w = wave.open(uscita, 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
