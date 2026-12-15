"""Adendo estatístico do Passo 02 (pós-campanha, versionado): passa as comparações e o modelo fatorial pelo analisador obrigatório
(`analise_estatistica.py`, skill academic-q1) e compara, em modo somente leitura, as duas campanhas do Passo 02 (reprodutibilidade
por semente no mesmo perfil). Não altera evidências nem o relatório. Uso: python stats_addendum_02.py runs/local_v1_r2/02_cuda [runs/local_v1/02_cuda]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
from step01 import md, sha, jread
ANALYZER=Path.home()/'.claude'/'skills'/'academic-q1'/'scripts'/'analise_estatistica.py'
VERSION='02-stats-addendum-1.0.0'
FACTORS={'style':('concise','detailed'),'temperature':(.3,.9),'top_p':(.8,1.)}
JUSTIFICATIVA=('O modelo fatorial agrupado de ln(T_tot) (480 geracoes, sem termo de bloco por familia) nao e usado para decidir, otimizar nem estimar efeitos: a analise primaria do Passo 02 sao contrastes por familia e medias entre as 6 familias (descritivos, com bootstrap exploratorio) e as comparacoes pareadas por familia. '
               'O R2 de predicao negativo reflete a heterogeneidade entre familias (T_out medio de 2 a 48 tokens e truncamento de 0 a 100% por familia e estilo), que o modelo agrupado nao captura; o analisador nao oferece bloco de familia. Residuos nao normais: nenhum intervalo do modelo agrupado e reportado.')
METRICS=['total_tokens','output_tokens','success_pp','normalized_success_pp','truncated_pp']

def run(args,out):
    r=subprocess.run([sys.executable,'-I',str(ANALYZER),*args,'--quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    return r.returncode

def build(run_dir,other=None):
    run_dir=Path(run_dir);sd=run_dir/'analysis'/'stats';sd.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(run_dir/'analysis'/'generations.csv');m=d[d.phase=='main'].copy();rows=[]
    for f,(lo,hi) in FACTORS.items():
        for y in METRICS:
            g=m.groupby(['family',f])[y].mean().reset_index().rename(columns={'family':'bloco'});p=sd/f'in_{y}_{f}.csv';g.to_csv(p,index=False);nome=f'passo02_{y}_{f}'
            rc=run(['grupos','--dados',str(p),'--valor',y,'--grupo',f,'--bloco','bloco','--uso','explicacao','--nome',nome,'--saida',str(sd)],sd)
            j=jread(sd/f'{nome}.json');w=g.pivot(index='bloco',columns=f,values=y);diff=(w[hi]-w[lo]) if hi in w else None
            rows.append(dict(comparacao=f'{y} × {f}',n_blocos=len(w),veredito=j['veredito'],achados='; '.join(f"{a['severidade']}: {a['achado']}" for a in j['achados']) or '—',codigo=rc,
                             diferenca_media_pareada=f'{float(diff.mean()):.4g} ({hi} − {lo})',familias_pos_neg=f'{int((diff>0).sum())}/{int((diff<0).sum())}'))
    x=m.assign(S=np.where(m['style']=='detailed',1,-1),T=np.where(m.temperature==.9,1,-1),P=np.where(m.top_p==1.,1,-1))[['run_id','family','S','T','P','total_tokens','normalized_success_pp']]
    p=sd/'in_factorial.csv';x.to_csv(p,index=False);reg=[]
    for resp,extra in (('total_tokens',['--log']),):
        nome=f'passo02_fatorial_{resp}';rc=run(['regressao','--dados',str(p),'--resposta',resp,'--fatores','S,T,P','--modelo','interacao',*extra,'--uso','explicacao','--nome',nome,'--saida',str(sd)],sd)
        j=jread(sd/f'{nome}.json')
        if j['n_erros']:   # ERRO kept only with a written justification, attached by the analyzer itself
            subprocess.run([sys.executable,'-I',str(ANALYZER),'justificar',str(sd/f'{nome}.json'),'--texto',JUSTIFICATIVA],capture_output=True,text=True,encoding='utf-8',errors='replace');j=jread(sd/f'{nome}.json')
        reg.append((nome,j,rc))
    T=[];A=T.append
    A(f'# Adendo — análise estatística obrigatória (Passo 02, campanha `{run_dir.parent.name}/{run_dir.name}`, `{VERSION}`)')
    A(f'Saída separada; não altera evidências nem o código congelado. Ferramenta: `analise_estatistica.py` (skill academic-q1), uso `explicacao` (nenhuma decisão ou otimização depende destes resultados). Entradas e relatórios completos: `analysis/stats/`.')
    A('**Unidade e pareamento.** Cada comparação usa as 6 famílias como blocos pareados; o valor de cada família é a média das gerações do nível do fator (as 4 combinações dos outros dois fatores × 10 sementes). Isso evita tratar as 480 gerações como independentes e mantém o pareamento por família, mas deixa **n = 6** e valores-*p* exatos de pouco poder; são exploratórios e **não** são gate. Direção explícita: nível alto − nível baixo (detailed − concise; 0,9 − 0,3; 1,0 − 0,8). O analisador ordena os níveis alfabeticamente, mas a direção usada aqui é a da coluna `diferenca_media_pareada`.')
    A(md(pd.DataFrame(rows)))
    for nome,j,rc in reg:
        A(f"**Modelo fatorial `{nome}`** (480 gerações; ln da resposta; fatores S, T, P codificados ±1; modelo de interação do analisador): veredito **{j['veredito']}**, {j['n_erros']} ERRO(S), {j['n_avisos']} AVISO(S), código de saída {rc}.\n\n"+'\n'.join(f"- {a['severidade']} `{a['codigo']}`: {a['achado']} — {a['evidencia']} → {a['consequencia']}" for a in j['achados'])+(f"\n\n**ERRO mantido com justificativa** (anexada por `analise_estatistica.py justificar`; o relatório declara o mesmo em §6.9): {(j['justificativa'] or {}).get('texto') if isinstance(j['justificativa'],dict) else j['justificativa']}" if j.get('justificativa') else ''))
    A('**Interpretação do ajuste.** O modelo agrupa famílias que diferem em ordens de grandeza de T_out e em formato de resposta; qualquer ERRO ou AVISO acima deve ser lido como limite do **modelo agrupado**, que não é usado para decidir. A análise principal do relatório são contrastes por família e médias entre famílias (§6.3), descritivos.')
    A('**Modelos fora do escopo do analisador.** A regressão logística *Leave-One-Family-Out* e os AUC (§6.6) são descrições exploratórias; nenhum deles é usado para otimizar, decidir ou prever fora destes dados; a generalização é testada no 02-B.')
    if other:
        o=Path(other);po={r['run_id']:r for r in map(jread,sorted((o/'raw').glob('*.json')))};pn={r['run_id']:r for r in map(jread,sorted((run_dir/'raw').glob('*.json')))}
        common=sorted(set(po)&set(pn));same=[po[k]['output_ids']==pn[k]['output_ids'] for k in common];ph=pd.DataFrame(dict(run_id=common,same_output_ids=same,phase=[pn[k]['phase'] for k in common]))
        ph.to_csv(sd/'reproducibility_between_campaigns.csv',index=False)
        A(f"## Reprodutibilidade por semente entre campanhas (mesmo perfil GPU)\n\nA campanha `{o.parent.name}/{o.name}` (protocolo 02-local-1.0.0) foi interrompida por falha de infraestrutura (D32) com {len(po)} registros válidos; a campanha atual refez tudo sob o protocolo 02-local-1.0.1. Dos {len(common)} `run_id` presentes nas duas, **{sum(same)} têm `output_ids` idênticos** e {len(same)-sum(same)} diferem. Por fase: "+', '.join(f'{k}: {int(g.same_output_ids.sum())}/{len(g)}' for k,g in ph.groupby('phase'))+'. Isto é evidência de reprodutibilidade por semente **neste hardware, nestas versões**, não uma promessa bit a bit em outro ambiente. As campanhas não são combinadas em nenhuma estimativa.')
    p=run_dir/'ADENDO_ANALISE_ESTATISTICA.md';p.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return p

if __name__=='__main__':
    p=build(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None);print(p,sha(p))
