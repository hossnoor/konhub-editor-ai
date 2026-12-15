#!/usr/bin/env python3
"""V1.6 — retime: توقيت الكلمات بالمللي بعد القص (لما sync يغلط).

ليش: sync يثبّت كل كلمة على أقرب بداية صوت — وأحياناً يثبّتها على صوت كلمة ثانية (خصوصاً بعد قصّات كثيرة)، وفحص sync --check
ما يكشف هذا لأنه يقيس المسافة لأقرب بداية صوت أياً كانت. هنا ثلاث طرق مستقلة على صوت الناتج نفسه (speech.wav):
  1) sync الحالي (caps.json)
  2) Whisper DTW (توقيت كلمة كلمة من انتباه النموذج)
  3) «الجزر»: كل مقطع كلام بين سكتتين يتفرّغ لحاله — بدايته مضبوطة بالطاقة، والكلمات تتوزع داخله بالحروف
وكل كلمة تاخذ التوقيت اللي تتفق عليه طريقتين (±250ms)، وإلا الوسط، ثم تنثبت على بداية الصوت لو قريبة (±90ms).

usage: python3 21_retime.py <work> [--islands] [--check كلمة1,كلمة2,…]
  --islands: الطريقة الثالثة (أدق لكن بطيئة على CPU: ~دقيقة لكل مقطع كلام). بدونها: sync + DTW، ولو اختلفوا فوق 250ms ينثبت على أقرب بداية صوت للـDTW.
  --check: يفرّغ أول 0.6ث من كل كلمة مذكورة لحالها ويطبع وش انسمع — للكلمات اللي عليها موشن أو كابشن كبير أو صوت.
"""
import difflib, json, os, re, shutil, subprocess, sys
import numpy as np

W = os.path.abspath(sys.argv[1]); ISL = '--islands' in sys.argv; CHECK = sys.argv[sys.argv.index('--check') + 1].split(',') if '--check' in sys.argv else []
ENV = {}
for ln in open(os.path.expanduser('~/.konhub-editor-ai/env'), encoding='utf-8'):
    m = re.match(r'export (\w+)="?([^"]*)"?', ln.strip())
    if m: ENV[m.group(1)] = m.group(2)
BIN, MOD = ENV['WHISPER_BIN'], ENV['WHISPER_MODEL']
SP = os.path.join(W, 'speech.wav'); TMP = os.path.join(W, '_retime'); os.makedirs(TMP, exist_ok=True)


def nz(s):
    s = re.sub(r'[ًٌٍَُِّْـ؟?،.!]', '', s or '')
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')


def whisper(wav, *extra):
    return subprocess.run([BIN, '-m', MOD, '-l', 'ar', *extra, '-f', wav], capture_output=True, text=True).stdout


def energy():
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SP, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    h = 160; return np.array([20 * np.log10(np.sqrt((a[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(a) - h, h)])


def align_to(W_, words, interp=True):
    """map caption tokens to (time, word) list by text; unmatched → interpolate (or None with interp=False)."""
    A = [nz(w['t'].split()[0]) for w in W_]; B = [nz(x[1]) for x in words]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False); T = [None] * len(W_)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): T[i1 + k] = words[j1 + k][0]
    for i in [i for i, x in enumerate(T) if x is None and interp]:
        p = next((j for j in range(i - 1, -1, -1) if T[j] is not None), None); q = next((j for j in range(i + 1, len(T)) if T[j] is not None), None)
        T[i] = W_[i]['s'] if p is None or q is None else T[p] + (T[q] - T[p]) * (i - p) / (q - p)
    return T


def main():
    C = json.load(open(os.path.join(W, 'caps.json')))
    if C.get('retimed') and os.path.exists(os.path.join(W, 'caps_sync.json')):   # never retime a retimed file — start from the sync backup
        C = json.load(open(os.path.join(W, 'caps_sync.json')))
    else: shutil.copy(os.path.join(W, 'caps.json'), os.path.join(W, 'caps_sync.json'))
    WS = [w for c in C['cards'] for w in c['w']]
    S = [w['s'] for w in WS]
    # 2) DTW
    wav16 = os.path.join(TMP, 'a16.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-i', SP, '-ar', '16000', '-ac', '1', '-y', wav16])
    dj = os.path.join(TMP, 'dtw.json')
    if not (os.path.exists(dj) and os.path.getmtime(dj) > os.path.getmtime(SP)):   # reuse a DTW pass made on this same speech.wav
        whisper(wav16, '-ml', '1', '-sow', '-dtw', 'large.v3', '-oj', '-of', os.path.join(TMP, 'dtw'))
    dw = [[x['offsets']['from'] / 1000, x['text'].strip()] for x in json.load(open(os.path.join(TMP, 'dtw.json')))['transcription'] if x['text'].strip()]
    D = align_to(WS, dw, interp=False); print(f'⏱ DTW: {len(dw)} كلمة')
    e = energy(); I = None
    if ISL: I = islands(WS, e)
    # consensus + snap to voice onsets
    th = np.percentile(e, 90) - 20; on = e > th
    return finish(C, WS, S, D, I, e, on)


def islands(WS, e):
    th = np.percentile(e, 90) - 20; th = np.percentile(e, 90) - 20; on = e > th; isl = []; i = 0; n = len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and (on[j] or (j + 12 < n and on[j:j + 12].any())): j += 1
            if j - i >= 8: isl.append([i / 100, j / 100])
            i = j
        else: i += 1
    words = []
    for s, t in isl:
        clip = os.path.join(TMP, 'isl.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, s - 0.05)}', '-t', f'{t - s + 0.1}', '-i', SP, '-ar', '16000', '-ac', '1', '-af', 'apad=pad_dur=0.4', '-y', clip])
        ws = [w for w in re.split(r'\s+', whisper(clip, '-nt').strip()) if re.search(r'[؀-ۿ0-9A-Za-z]', w)]
        if not ws: continue
        vt = np.where(on[int(s * 100):int(t * 100)])[0]; L = np.array([max(1, len(nz(w))) for w in ws], float); cum = np.concatenate([[0], np.cumsum(L)]) / L.sum()
        for k, w in enumerate(ws): words.append([round(s + vt[min(len(vt) - 1, int(cum[k] * len(vt)))] / 100, 3), w])
    I = align_to(WS, words); print(f'⏱ الجزر: {len(isl)} مقطع كلام'); return I


def finish(C, WS, S, D, I, e, on):
    ons = np.array([i / 100 for i in range(6, len(e)) if (on[i] and not on[i - 6:i].any()) or (e[i] - e[i - 3] > 6 and on[i])])
    prev = -1; moved = []
    gap = np.array([abs(S[i] - D[i]) if D[i] is not None else 9 for i in range(len(WS))])
    lost = [np.median(gap[max(0, i - 3):i + 4]) > 0.6 for i in range(len(WS))]   # DTW drifted off over several words
    print(f'⏱ DTW ضايع/ناقص عند {sum(lost)} كلمة ← توقيت sync')
    for i, w in enumerate(WS):
        if I is not None:
            c3 = sorted([S[i], D[i], I[i]])
            t = (c3[0] + c3[1]) / 2 if c3[1] - c3[0] <= 0.25 else (c3[1] + c3[2]) / 2 if c3[2] - c3[1] <= 0.25 else c3[1]
        elif D[i] is None or lost[i]: t = S[i]                      # whisper skipped/lost this stretch → keep sync
        elif abs(S[i] - D[i]) <= 0.25: t = (S[i] + D[i]) / 2
        else:                                                      # disagree: the one sitting on a real voice onset wins
            dS, dD = np.abs(ons - S[i]).min(), np.abs(ons - D[i]).min()
            t = D[i] if dD <= dS else S[i]
            o = S[i] if t == D[i] else D[i]
            if t <= prev + 0.1 < o: t = o                           # the pick would collapse onto the previous word → take the other
        j = np.abs(ons - t).argmin()
        if abs(ons[j] - t) < 0.09: t = float(ons[j])
        if t <= prev + 0.06: t = prev + 0.06
        moved.append(t - w['s']); w['s'] = round(t, 3); prev = t
    for i, w in enumerate(WS): w['e'] = round(max(w['s'] + 0.08, (WS[i + 1]['s'] if i + 1 < len(WS) else w['s'] + 0.5) - 0.02), 3)
    for c in C['cards']: c['s'] = round(max(0, c['w'][0]['s'] - 0.1), 3)
    for k, c in enumerate(C['cards']):
        if k + 1 < len(C['cards']): c['e'] = round(C['cards'][k + 1]['s'] - 0.02, 3)
    C['retimed'] = True
    json.dump(C, open(os.path.join(W, 'caps.json'), 'w'), ensure_ascii=False, indent=1)
    m = np.abs(moved); print(f'✅ retime: {len(WS)} كلمة · تحرّكت {int((m > 0.07).sum())} أكثر من 70ms · أقصى {m.max():.2f}ث (النسخة القديمة: caps_sync.json)')
    if CHECK: check(WS)


def check(WS):
    """listen to the first 0.6 s of each anchor word — all clips in ONE whisper pass (1 s of silence between them)."""
    picks, seen = [], set()
    for w in WS:
        if w['t'] in CHECK and w['t'] not in seen: seen.add(w['t']); picks.append(w)
    if not picks: return
    sil = np.zeros(16000, np.float32); parts = []; GAP = 1.6
    for w in picks:
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, w["s"] - 0.06)}', '-t', '0.6', '-i', SP, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
        a = np.pad(a, (0, max(0, 9600 - len(a))))[:9600]; parts += [a, sil]
    allw = os.path.join(TMP, 'chk.wav'); raw = os.path.join(TMP, 'chk.f32'); open(raw, 'wb').write(np.concatenate(parts).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '16000', '-ac', '1', '-i', raw, '-y', allw])
    whisper(allw, '-ml', '1', '-sow', '-dtw', 'large.v3', '-oj', '-of', os.path.join(TMP, 'chk'))
    segs = [(x['offsets']['from'] / 1000, x['text'].strip()) for x in json.load(open(os.path.join(TMP, 'chk.json')))['transcription'] if x['text'].strip()]
    for k, w in enumerate(picks):
        heard = ' '.join(t for s0, t in segs if k * GAP - 0.1 <= s0 < k * GAP + 0.9)
        ok = nz(w['t'].split()[0])[:3] in nz(heard)
        print(f"{'✅' if ok else '⚠️'} «{w['t']}» @{w['s']:.2f}ث ← انسمع: {heard}")

if __name__ == '__main__':
    if '--check-only' in sys.argv: check([w for c in json.load(open(os.path.join(W, 'caps.json')))['cards'] for w in c['w']])
    else: main()
