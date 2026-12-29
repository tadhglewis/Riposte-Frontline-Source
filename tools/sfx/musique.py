"""Musiques courtes et son de touche du jeu, écrits pour ce dépôt et rendus ici, avec les instruments de VSCO 2 Community Edition (CC0 1.0) :
fin de partie gagnée ou perdue (paquet fin), montée de niveau (assets/rankup.mp3), et l'échantillon de touche HIT_SAMPLE de src/05-audio.js (enregistrements CC0 du paquet impacts).
Chaque durée et chaque niveau sont ceux du son remplacé : le jeu n'a pas à changer ses réglages.

  git clone https://github.com/sgossner/VSCO-2-CE <dossier>      (révision 52ceb8232052f43e60090dbdccc6eff7d0252ac2)
  python3 tools/sfx/musique.py <dossier>                         (numpy, scipy et ffmpeg ; sans dossier : le son de touche seul)
"""
import base64, functools, json, pathlib, re, subprocess, sys, tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SR = 48000
RNG = np.random.default_rng(7)
DEMI = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
COR, TROMBONE, TROMPETTE, TUBA = 'Brass/F Horn/sus', 'Brass/Tenor Trombone/sus', 'Brass/Trumpet/sus', 'Brass/Tuba/sus'
VIOLONCELLE, CONTREBASSE = 'Strings/Cello Section/susvib', 'Strings/Solo Contrabass/SusVib'
P = 'Percussion/'


def midi(n):
    m = re.fullmatch(r'([A-G])(#?)(-?\d)', n)
    return DEMI[m[1]] + len(m[2]) + 12 * (int(m[3]) + 1)


@functools.lru_cache(None)
def lire(f):
    """Son stéréo à 48 kHz, sans le blanc du début, crête à 1."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
    a = np.abs(x).max(1)
    x = x[max(0, int(np.argmax(a > 0.06 * a.max())) - 96):]
    return x / a.max()


@functools.lru_cache(None)
def gamme(dossier):
    """{hauteur MIDI : fichier joué le plus fort}. Les noms de VSCO sont une octave sous la hauteur réelle."""
    out = {}
    for f in sorted((VSCO / dossier).glob('*.wav')):
        out[midi(re.search(r'_([A-G]#?-?\d)_', f.name)[1]) + 12] = str(f)  # tri par nom : la nuance la plus forte vient en dernier
    return out


def transpose(x, demi):
    n = int(len(x) / 2 ** (demi / 12))
    return np.stack([np.interp(np.arange(n) * 2 ** (demi / 12), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


class Piste:
    def __init__(self, duree):
        self.x = np.zeros((int(duree * SR) + 6 * SR, 2))

    def son(self, x, t, gain):
        i = int(t * SR)
        x = x[:len(self.x) - i]
        self.x[i:i + len(x)] += x * gain

    def note(self, instrument, notes, t, d, gain, attaque=0.012, chute=0.18):
        for n in notes.split():
            g = gamme(instrument)
            h = midi(n)
            src = min(g, key=lambda k: abs(k - h))
            x = transpose(lire(g[src]), h - src)[:int((d + chute) * SR)].copy()
            e = np.ones(len(x))
            a, c = int(attaque * SR), min(int(chute * SR), len(x))
            e[:a] = np.linspace(0, 1, a)
            e[-c:] *= np.linspace(1, 0, c) ** 1.6
            self.son(x * e[:, None], t + RNG.uniform(0, 0.008), gain)

    def coup(self, fichier, t, gain, demi=0, d=None):
        x = transpose(lire(str(VSCO / (P + fichier))), demi)
        if d:
            x = x[:int(d * SR)].copy()
            c = min(len(x), int(0.25 * SR))
            x[-c:] *= np.linspace(1, 0, c)[:, None]
        self.son(x, t, gain)

    def boum(self, t, gain, f0=95, f1=38, d=0.9):
        """Grave de synthèse sous les frappes : sinus qui descend, un peu saturé."""
        s = np.arange(int(d * SR)) / SR
        f = f1 + (f0 - f1) * np.exp(-s * 14)
        x = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-s * 4.2 / d) * np.minimum(1, s / 0.003)
        self.son(np.stack([x, x], 1), t, gain)


def salle(x, duree=1.6, part=0.22):
    """Réverbération : bruit qui décroît, assombri, différent à gauche et à droite."""
    n = int(duree * SR)
    ir = RNG.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / duree)[:, None]
    ir = signal.sosfilt(signal.butter(2, [180, 5200], 'band', fs=SR, output='sos'), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x + part * signal.fftconvolve(x, ir, axes=0)[:len(x)]


def sortie(piste, n, fondu, eclat, lufs, chemin, debit):
    """Graves (sous 140 Hz) et aigus (eclat, au-dessus de 1,5 kHz) relevés, coupe à n échantillons, fondu, niveau (LUFS) et MP3."""
    x = salle(piste.x)[:n]
    x = x + eclat * signal.sosfilt(signal.butter(1, 1500, 'high', fs=SR, output='sos'), x, axis=0) \
        + 1.1 * signal.sosfilt(signal.butter(1, 140, 'low', fs=SR, output='sos'), x, axis=0)
    c = int(fondu * SR)
    x[-c:] *= (np.cos(np.linspace(0, np.pi, c)) * 0.5 + 0.5)[:, None]
    x = np.tanh(1.3 * x / np.percentile(np.abs(x), 99.7)) / np.tanh(1.3)
    with tempfile.TemporaryDirectory() as tmp:
        wav = tmp + '/x.wav'
        wavfile.write(wav, SR, (x * 0.5).astype(np.float32))
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        gain = lufs - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
        y = x * 0.5 * 10 ** (gain / 20)
        y = np.where(np.abs(y) > 0.8, np.sign(y) * (0.8 + 0.17 * np.tanh((np.abs(y) - 0.8) / 0.17)), y)
        wavfile.write(wav, SR, y.astype(np.float32))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', debit, '-id3v2_version', '0', '-write_xing', '1',
                        str(chemin)], check=True)
    return y


def victoire():
    """Do mineur qui s'ouvre en do majeur : trois frappes, puis l'accord tenu."""
    p, b = Piste(4.1), 60 / 118
    for k, (t, basse, accord, chant) in enumerate([(0.03, 'C2', 'C3 G3 D#4', 'G4'), (0.03 + b, 'G#1', 'G#2 D#3 C4', 'G#4'), (0.03 + 1.5 * b, 'A#1', 'A#2 F3 D4', 'A#4')]):
        d = 0.34 if k else 0.44
        p.note(TUBA, basse, t, d, 0.55); p.note(CONTREBASSE, basse, t, d, 0.5); p.note(TROMBONE, accord, t, d, 0.42); p.note(COR, chant, t, d, 0.45)
        p.coup('Timpani/Timpani1_Hit_v3_rr1_Sum.wav', t, 0.7, midi(basse) + 12 - 41, 0.9); p.boum(t, 0.55, d=0.5)
        p.coup('Snare2-HitNS_v6_rr1_Sum.wav', t, 0.55)
    t = 0.03 + 2.5 * b
    p.coup('Snare2-rollNS_v5_rr1_Sum.wav', t - 0.42, 0.3, 0, 0.45)
    p.note(TUBA, 'C2', t, 1.5, 0.6); p.note(CONTREBASSE, 'C2', t, 1.5, 0.6); p.note(TROMBONE, 'C3 G3 E4', t, 1.45, 0.42)
    p.note(COR, 'C4 G4', t, 1.45, 0.42); p.note(TROMPETTE, 'E5 C5', t, 1.4, 0.26); p.note(VIOLONCELLE, 'C3 G3', t, 1.5, 0.4)
    p.coup('Timpani/Timpani1_Hit_v3_rr2_Sum.wav', t, 0.9, midi('C3') - 41); p.boum(t, 0.95, d=1.4)
    p.coup('cymbal-crash1_ff_rr1.wav', t, 0.75); p.coup('Snare2-HitNS_v6_rr2_Sum.wav', t, 0.6)
    return p


def defaite():
    """Ré mineur, basse qui descend de ré à la, puis retombe sur ré : cordes graves et cors, sans éclat."""
    p = Piste(7.3)
    p.coup('gongHit_mf.wav', 0.02, 0.3); p.boum(0.02, 0.8, 80, 36, 2.2); p.coup('Timpani/Timpani1_Hit_v3_rr1_Sum.wav', 0.02, 0.6, midi('D3') - 41 - 12)
    for t, d, basse, accord, chant in [(0.02, 1.35, 'D2', 'D3 A3', 'F4'), (1.3, 0.95, 'C2', 'C3 G3', 'E4'), (2.2, 0.95, 'A#1', 'A#2 F3', 'D4'), (3.1, 0.85, 'A1', 'A2 E3', 'C#4'), (3.95, 2.2, 'D2', 'D3 A3', 'D4')]:
        p.note(CONTREBASSE, basse, t, d, 0.62, 0.06, 0.5); p.note(VIOLONCELLE, accord, t, d, 0.5, 0.08, 0.5)
        p.note(TUBA, basse, t, d, 0.3, 0.05, 0.4); p.note(COR, chant, t, d, 0.42, 0.05, 0.45)
    p.coup('Timpani/Timpani1_Hit_v3_rr2_Sum.wav', 3.95, 0.55, midi('D3') - 41 - 12); p.boum(3.95, 0.7, 75, 36, 1.9)
    return p


def niveau():
    """Montée de niveau : roulement, arpège de trompettes en ré, accord brillant."""
    p, b = Piste(4.1), 60 / 129
    p.coup('Snare2-rollNS_v5_rr1_Sum.wav', 0.0, 0.35, 0, 2 * b)
    for k, (n, m, basse) in enumerate([('D4', 'A3', 'D2'), ('F4', 'D4', 'D2'), ('A4', 'F4', 'F2'), ('C5', 'G4', 'C2')]):
        t = 0.02 + k * b / 2
        p.note(TROMPETTE, n, t, 0.2, 0.5, 0.004, 0.09); p.note(TROMBONE, m, t, 0.2, 0.42, 0.006, 0.1); p.note(TUBA, basse, t, 0.2, 0.42, 0.006, 0.1)
        p.coup('Snare2-HitNS_v6_rr%d_Sum.wav' % (1 + k % 2), t, 0.6); p.boum(t, 0.5, d=0.35)
    for t, d, basse, accord, chant in [(0.02 + 2 * b, 0.62, 'A#1', 'A#2 F3 D4', 'F5 A#4'), (0.02 + 3.5 * b, 1.35, 'D2', 'D3 A3 F#4', 'F#5 D5 A4')]:
        p.note(TUBA, basse, t, d, 0.5); p.note(CONTREBASSE, basse, t, d, 0.5); p.note(TROMBONE, accord, t, d, 0.42); p.note(TROMPETTE, chant, t, d, 0.36)
        p.coup('Timpani/Timpani1_Hit_v3_rr1_Sum.wav', t, 0.75, midi(basse) + 12 - 41, 1.4); p.boum(t, 0.85, d=1.1)
        p.coup('cymbal-crash1_ff_rr2.wav', t, 0.85); p.coup('Snare2-HitNS_v6_rr1_Sum.wav', t, 0.6)
    return p


def touche():
    """Son de touche, 52 ms à 48 kHz, à partir d'enregistrements CC0 du paquet impacts : coup de poing (h_kill-1), balle dans un corps (i_flesh-2),
    balle sur du métal (i_metal-1), et un souffle aigu calculé ; le tout saturé. Rendu en 8 bits signés."""
    n = 2500
    s = np.arange(n) / SR
    rng = np.random.default_rng(5)

    def filtre(x, genre, f):
        return signal.sosfilt(signal.butter(2, f, genre, fs=SR, output='sos'), x)

    def prise(nom):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT / 'assets' / 'sfx' / 'impacts' / (nom + '.mp3')), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
        return x[max(0, int(np.argmax(np.abs(x) > 0.25 * np.abs(x).max())) - 40):]

    def cale(x):
        x = np.pad(x[:n], (0, max(0, n - len(x))))
        return x / np.abs(x).max()

    poing = filtre(prise('h_kill-1'), 'high', 90)
    poing = cale(np.interp(np.arange(0, len(poing) - 1, 1.7), np.arange(len(poing)), poing))
    corps = cale(filtre(prise('i_flesh-2'), 'band', [250, 3000]))
    metal = cale(filtre(prise('i_metal-1'), 'high', 2500))
    souffle = filtre(rng.standard_normal(n), 'high', 4500) * np.interp(s, [0, 0.002, 0.012, 0.02, 0.03, 1], [0.2, 0.5, 1, 0.8, 0.15, 0])
    x = (poing + 0.8 * corps + 0.9 * metal + 0.4 * souffle) * np.interp(s, [0, 0.002, 0.012, 0.024, 0.04, 0.052], [0.3, 0.6, 1, 0.7, 0.2, 0.03])
    x = np.tanh(2.6 * x / np.abs(x).max())
    x[-576:] *= np.linspace(1, 0, 576) ** 2
    x[:8] *= np.linspace(0, 1, 8)
    return np.round(x / np.abs(x).max() * 127).astype(np.int8)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        VSCO = pathlib.Path(sys.argv[1]).resolve()
        fin = ROOT / 'assets' / 'sfx' / 'fin'
        meta = {'rate': SR, 's': {}}
        for cle, piste, n, fondu, eclat, lufs, debit in (('m_defeat', defaite, 346248, 1.5, 2.2, -18, '80k'), ('m_victory', victoire, 192648, 0.7, 1.8, -13.4, '96k')):
            y = sortie(piste(), n, fondu, eclat, lufs, fin / (cle + '.mp3'), debit)
            meta['s'][cle] = [n, int(np.argmax(np.abs(y).max(1)))]
        (fin / 'meta.json').write_text(json.dumps(meta, separators=(',', ':')))
        sortie(niveau(), 194688, 0.6, 2.2, -15.9, ROOT / 'assets' / 'rankup.mp3', '160k')
    f = ROOT / 'src' / '05-audio.js'
    b64 = base64.b64encode(touche().tobytes()).decode()
    f.write_text(re.sub(r"(const HIT_SAMPLE = ')[^']*(')", lambda m: m[1] + b64 + m[2], f.read_text('utf-8')), 'utf-8')
