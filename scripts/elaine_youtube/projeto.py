"""Configuração compartilhada do template ELAINE EDIÇÃO YOUTUBE.
Todos os scripts leem o projeto.json indicado em ELAINE_PROJETO (ou ./projeto.json).
O projeto.json fica na pasta da edição, fora do Git: contém caminhos e textos reais."""
import json, os, subprocess
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RM = REPO / 'motion' / 'remotion'
CFG_PATH = Path(os.environ.get('ELAINE_PROJETO', 'projeto.json')).resolve()
if not CFG_PATH.exists():
    raise SystemExit(f'projeto.json não encontrado: {CFG_PATH} (defina ELAINE_PROJETO)')
CFG = json.load(open(CFG_PATH, encoding='utf-8'))
SRC = CFG['video']
BASE = Path(CFG.get('saida') or CFG_PATH.parent)
W = BASE / 'work'; W.mkdir(parents=True, exist_ok=True)
SONS = Path(CFG['sons']) if CFG.get('sons') else None
AJ = {'pausa_min': 0.40, 'margem_in': 0.12, 'margem_out': 0.10, 'ruido_db': -33,
      'zoom_camera': 1.15, 'zoom_slide': 1.65, 'segura_legenda': 0.6, 'cq_final': 18,
      **CFG.get('ajustes', {})}

def fps_fonte():
    """fps exato da fonte (fração) e duração em segundos."""
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=r_frame_rate:format=duration', '-of', 'json', SRC],
                                  capture_output=True, text=True, check=True).stdout)
    n, d = r['streams'][0]['r_frame_rate'].split('/')
    return Fraction(int(n), int(d)), float(r['format']['duration'])

def nome_final(sufixo=''):
    return BASE / (CFG.get('nome_final', Path(SRC).stem + ' - editado') + sufixo + '.mp4')
