"""Adendo estatístico do Passo 02-B (pós-campanha, versionado): passa as comparações pareadas por instância e o modelo fatorial agrupado
pelo analisador obrigatório (`analise_estatistica.py`, skill academic-q1). Não altera evidências, o relatório congelado nem o código de geração.
Uso: python stats_addendum_02b.py runs/local_v1_r2/02B_cuda"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
from step01 import md, sha, jread
ANALYZER=Path.home()/'.claude'/'skills'/'academic-q1'/'scripts'/'analise_estatistica.py'
VERSION='02B-stats-addendum-1.0.0'
FACTORS={'style':('concise','detailed'),'contract':('plain','structured'),'temperature':(.3,.9)}
GROUPS={'dev':('pres','dev_new'),'test':('ext_test',)}
METRICS=['total_tokens','output_tokens','success_pp','normalized_success_pp','truncated_pp']
JUSTIFICATIVA=('O modelo fatorial agrupado de ln(T_tot) (execucoes do conjunto de desenvolvimento, fatores S, C e T, sem termo de bloco por familia ou instancia) nao e usado para decidir, otimizar nem estimar efeitos: a analise primaria do Passo 02-B sao contrastes por instancia com bootstrap por instancia dentro de cada familia, '
               'heterogeneidade entre familias (DerSimonian-Laird) e as comparacoes pareadas por instancia deste adendo. O R2 de predicao baixo ou negativo reflete a heterogeneidade entre familias e instancias (T_out medio e truncamento muito diferentes), que o modelo agrupado nao captura; o analisador nao oferece bloco. Nenhum intervalo do modelo agrupado e reportado.')

def run(args):
    r=subprocess.run([sys.executable,'-I',str(ANALYZER),*args,'--quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace');return r.returncode

def build(run_dir):
    run_dir=Path(run_dir);sd=run_dir/'analysis'/'stats';sd.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(run_dir/'records.csv');rows=[]
    for gname,blocks in GROUPS.items():
        m=d[d.block.isin(blocks)].copy()
        for f,(lo,hi) in FACTORS.items():
            for y in METRICS:
                g=m.groupby(['instance',f])[y].mean().reset_index().rename(columns={'instance':'bloco'});p=sd/f'in_{gname}_{y}_{f}.csv';g.to_csv(p,index=False);nome=f'passo02b_{gname}_{y}_{f}'
                rc=run(['grupos','--dados',str(p),'--valor',y,'--grupo',f,'--bloco','bloco','--uso','explicacao','--nome',nome,'--saida',str(sd)])
                j=jread(sd/f'{nome}.json');w=g.pivot(index='bloco',columns=f,values=y);diff=(w[hi]-w[lo]) if hi in w else None
                rows.append(dict(conjunto=gname,comparacao=f'{y} × {f}',n_blocos=len(w),veredito=j['veredito'],achados='; '.join(f"{a['severidade']}: {a['achado']}" for a in j['achados']) or '—',codigo=rc,
                                 diferenca_media_pareada=f'{float(diff.mean()):.4g} ({hi} − {lo})',instancias_pos_neg=f'{int((diff>0).sum())}/{int((diff<0).sum())}'))
    m=d[d.block.isin(GROUPS['dev'])]
    x=m.assign(S=np.where(m['style']=='detailed',1,-1),C=np.where(m.contract=='structured',1,-1),T=np.where(m.temperature==.9,1,-1))[['run_id','family','S','C','T','total_tokens']]
    p=sd/'in_factorial.csv';x.to_csv(p,index=False);nome='passo02b_fatorial_total_tokens'
    rc=run(['regressao','--dados',str(p),'--resposta','total_tokens','--fatores','S,C,T','--modelo','interacao','--log','--uso','explicacao','--nome',nome,'--saida',str(sd)]);j=jread(sd/f'{nome}.json')
    if j['n_erros']:
        subprocess.run([sys.executable,'-I',str(ANALYZER),'justificar',str(sd/f'{nome}.json'),'--texto',JUSTIFICATIVA],capture_output=True,text=True,encoding='utf-8',errors='replace');j=jread(sd/f'{nome}.json')
    T=[];A=T.append
    A(f'# Adendo — análise estatística obrigatória (Passo 02-B, campanha `{run_dir.parent.name}/{run_dir.name}`, `{VERSION}`)')
    A('Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py` (skill academic-q1), uso `explicacao` (nenhuma decisão ou otimização depende destes resultados). Entradas e relatórios completos: `analysis/stats/`.')
    A('**Unidade e pareamento.** Cada comparação usa as instâncias como blocos pareados (54 no desenvolvimento, 24 nas famílias externas); o valor de cada instância é a média das gerações do nível do fator (as combinações dos outros fatores × sementes). Isso evita tratar as milhares de gerações como independentes e mantém o pareamento por instância, mas as instâncias de uma mesma família não são independentes entre si: o intervalo por instância com bootstrap dentro da família e o intervalo entre famílias do relatório continuam sendo a referência.')
    A(md(pd.DataFrame(rows)))
    A(f"**Modelo fatorial `{nome}`** (execuções do desenvolvimento; ln da resposta; fatores S, C, T codificados ±1; modelo de interação): veredito **{j['veredito']}**, {j['n_erros']} ERRO(S), {j['n_avisos']} AVISO(S), código de saída {rc}.\n\n"+'\n'.join(f"- {a['severidade']} `{a['codigo']}`: {a['achado']} — {a['evidencia']}" for a in j['achados']))
    if j.get('justificativa'):A('Justificativa registrada com `justificar`: '+(j['justificativa']['texto'] if isinstance(j['justificativa'],dict) else str(j['justificativa'])))
    A('**Modelos fora do escopo do analisador.** Os contrastes por instância com bootstrap, a heterogeneidade entre famílias (DerSimonian–Laird) e a regressão logística com baselines (LOFO, CV agrupada por instância e teste externo) não são ajustes cobertos pelo analisador; são descrições com critérios pré-registrados (`PROTOCOL_02B.md`) e nenhuma delas é usada para otimizar ou decidir.')
    p=run_dir/'ADENDO_ANALISE_ESTATISTICA.md';p.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return p

if __name__=='__main__':
    p=build(sys.argv[1]);print(p,sha(p))
