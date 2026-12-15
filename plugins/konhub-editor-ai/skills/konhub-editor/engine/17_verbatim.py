#!/usr/bin/env python3
"""Verbatim transcript of the SOURCE audio, chunk by chunk (≤ 10 s, split at speech-detector pauses) so Whisper
does not skip or 'clean' repeats and false starts. Every word gets a DTW time.
usage: python3 17_verbatim.py <work>   → <work>/verbatim.json  [[t, word], …] (source time) + verbatim.txt (readable, one chunk per line)"""
import sys, os, re, json, subprocess, importlib.util
W = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('vad', os.path.join(HERE, '14_vad.py')); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
ENV = {}
for ln in open(os.path.expanduser('~/.konhub-editor-ai/env'), encoding='utf-8'):
    m = re.match(r'export (\w+)="?([^"]*)"?', ln.strip())
    if m: ENV[m.group(1)] = m.group(2)
wav = os.path.join(W, 'a.wav'); P, _ = V.probs(wav); R = V.regions(P, 0.4, 0.25)
chunks = []; cur = None
for s, e in R:
    if cur and e - cur[0] <= 10 and s - cur[1] < 1.5: cur[1] = e
    else:
        if cur: chunks.append(cur)
        cur = [s, e]
if cur: chunks.append(cur)
out, txt = [], []; tmp = os.path.join(W, '_verb'); os.makedirs(tmp, exist_ok=True)
for k, (s, e) in enumerate(chunks):
    s0 = max(0, s - 0.25); d = e - s0 + 0.3; c = os.path.join(tmp, 'c.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-t', f'{d:.3f}', '-i', wav, '-ar', '16000', '-ac', '1', '-af', 'apad=pad_dur=0.4', '-y', c])
    subprocess.run([ENV['WHISPER_BIN'], '-m', ENV['WHISPER_MODEL'], '-l', 'ar', '-ml', '1', '-sow', '-dtw', 'large.v3', '-oj', '-of', os.path.join(tmp, 'c'), '-f', c], capture_output=True)
    ws = [[round(s0 + x['offsets']['from'] / 1000, 2), x['text'].strip()] for x in json.load(open(os.path.join(tmp, 'c.json')))['transcription'] if x['text'].strip()]
    out += ws; line = f"{s:7.2f}–{e:7.2f}  " + ' '.join(f'{w}' for t, w in ws); txt.append(line); print(line, flush=True)
json.dump(out, open(os.path.join(W, 'verbatim.json'), 'w'), ensure_ascii=False, indent=0)
open(os.path.join(W, 'verbatim.txt'), 'w').write('\n'.join(txt) + '\n')
print(f'✅ {len(out)} كلمة · {len(chunks)} مقطع ← verbatim.txt')
