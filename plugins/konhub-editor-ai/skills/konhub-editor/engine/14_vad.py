#!/usr/bin/env python3
"""Speech probability per 32 ms with Silero VAD (ONNX, no torch).
usage: python3 14_vad.py <wav> [out.npy]   → prints speech regions; saves probs (frame = 0.032 s)."""
import sys, os, subprocess, numpy as np, onnxruntime as ort, glob
def model_path():
    c = glob.glob('/usr/local/lib/python3*/site-packages/silero_vad/data/silero_vad.onnx') + glob.glob(os.path.expanduser('~/.konhub-editor-ai/models/silero_vad.onnx'))
    if not c: sys.exit('❌ silero_vad.onnx missing: pip install --break-system-packages silero-vad --no-deps')
    return c[0]
def probs(wav):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    s = ort.InferenceSession(model_path(), providers=['CPUExecutionProvider'])
    st = np.zeros((2, 1, 128), np.float32); ctx = np.zeros((1, 64), np.float32); sr = np.array(16000, np.int64); P = []
    for i in range(0, len(a) - 512, 512):
        x = np.concatenate([ctx, a[None, i:i + 512]], 1); o, st = s.run(None, {'input': x, 'state': st, 'sr': sr}); ctx = x[:, -64:]; P.append(float(o[0][0]))
    return np.array(P), a
def regions(P, hi=0.5, lo=0.35, fr=0.032):
    R = []; on = False
    for i, p in enumerate(P):
        if not on and p >= hi: on = True; s = i
        elif on and p < lo: on = False; R.append([s * fr, i * fr])
    if on: R.append([s * fr, len(P) * fr])
    return R
if __name__ == '__main__':
    P, _ = probs(sys.argv[1])
    if len(sys.argv) > 2: np.save(sys.argv[2], P)
    for s, e in regions(P): print(f'{s:.2f}-{e:.2f}')
