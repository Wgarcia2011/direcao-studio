"""Transcrição local palavra a palavra (faster-whisper, GPU se houver) -> work/transcricao.json.
O vocabulário do projeto.json entra como initial_prompt para acertar nomes e siglas."""
import importlib.util, json, os, subprocess, time
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # noqa

# expõe as DLLs CUDA instaladas por pip (nvidia-cublas-cu12 etc.) no Windows
for _mod in ('nvidia.cublas', 'nvidia.cudnn', 'nvidia.cuda_runtime'):
    try:
        _spec = importlib.util.find_spec(_mod)
    except ModuleNotFoundError:
        _spec = None
    for _loc in (_spec.submodule_search_locations or []) if _spec else []:
        _b = os.path.join(_loc, 'bin')
        if os.path.isdir(_b):
            os.add_dll_directory(_b); os.environ['PATH'] = _b + os.pathsep + os.environ['PATH']

from faster_whisper import WhisperModel

audio = W / 'audio16k.wav'
if not audio.exists():
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-vn', '-ac', '1', '-ar', '16000', str(audio)], check=True)
t = time.time()
modelo = CFG.get('whisper_modelo', 'medium')
for dev, ct in (('cuda', 'float16'), ('cpu', 'int8')):
    try:
        m = WhisperModel(modelo, device=dev, compute_type=ct, local_files_only=True); break
    except Exception as e:
        print('falhou', dev, e, flush=True)
segs, info = m.transcribe(str(audio), language=CFG.get('idioma', 'pt'), word_timestamps=True, vad_filter=False,
                          condition_on_previous_text=False, initial_prompt=CFG.get('vocabulario'), beam_size=5)
res = []
for s in segs:
    res.append({'s': s.start, 'e': s.end, 't': s.text.strip(),
                'words': [{'w': w.word.strip(), 's': w.start, 'e': w.end, 'p': w.probability} for w in (s.words or [])]})
    if len(res) % 50 == 0: print(f'{s.end:.0f}s', flush=True)
json.dump({'device': dev, 'segments': res}, open(W / 'transcricao.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(W / 'transcricao.txt', 'w', encoding='utf-8') as f:
    for s in res: f.write(f"{s['s']:.1f} {s['t']}\n")
print('ok', len(res), 'segmentos', f'{time.time() - t:.0f}s', dev)
