"""Copia os relatórios de entrega de uma campanha para entregas/PASSO_<etapa>/.
A pasta da campanha (runs/<id>/<etapa>_<perfil>/) continua sendo a fonte das evidências; aqui ficam só cópias
verificadas por SHA-256. Uso: python exportar_entrega.py 01 runs/local_v1/01_cuda"""
import argparse, hashlib, json, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    a=argparse.ArgumentParser();a.add_argument('stage');a.add_argument('campaign');a=a.parse_args()
    src=(ROOT/a.campaign).resolve();dst=ROOT/'entregas'/f'PASSO_{a.stage}'
    rep=src/f'MORSM_AI_PASSO_{a.stage}_RELATORIO_FINAL.md'
    if not rep.exists():raise SystemExit(f'Relatório final ausente em {src}')
    files=[rep,src/'REPORT_FOR_REVIEW.md',*sorted(src.glob('ADENDO_*.md')),*sorted((src/'figures').glob('*'))]
    if dst.exists():shutil.rmtree(dst)  # só cópias derivadas; a fonte não é tocada
    man=[]
    for p in files:
        if not p.is_file():continue
        rel=p.relative_to(src);q=dst/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
        if sha(p)!=sha(q):raise SystemExit(f'Cópia divergente: {rel}')
        man.append(dict(arquivo=str(rel).replace('\\','/'),sha256=sha(q),bytes=q.stat().st_size))
    zipf=sorted(src.glob('EVIDENCIAS_*.zip'))
    meta=dict(etapa=a.stage,origem=str(src.relative_to(ROOT)).replace('\\','/'),
              zip_evidencias=[dict(arquivo=str(z.relative_to(ROOT)).replace('\\','/'),sha256=sha(z)) for z in zipf],arquivos=man)
    (dst/'MANIFESTO.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (dst/'LEIA-ME.md').write_text(
        f'# Entrega do Passo {a.stage}\n\nCópias verificadas (SHA-256 em `MANIFESTO.json`) dos relatórios da campanha '
        f'`{meta["origem"]}`, que continua sendo a fonte das evidências.\n\n'
        f'- `MORSM_AI_PASSO_{a.stage}_RELATORIO_FINAL.md`: relatório científico completo\n'
        f'- `REPORT_FOR_REVIEW.md`: resumo para o avaliador\n'
        + ''.join(f'- `{p.name}`\n' for p in files if p.name.startswith('ADENDO_'))
        + '- `figures/`: figuras PNG e SVG referenciadas pelo relatório\n\n'
        + ''.join(f'ZIP de evidências (não copiado): `{z["arquivo"]}` (SHA-256 `{z["sha256"]}`).\n' for z in meta['zip_evidencias']),
        encoding='utf-8')
    print(f'{dst}: {len(man)} arquivos copiados e conferidos')

if __name__=='__main__':main()
