"""Adendo versionado do Passo 01-B (parecer MORSM_AI_PARECER_01B_AUTORIZACAO_02.md §1): empates de RMSE, decomposição S1/S_rest,
esclarecimento do estimador Dirichlet, valores fora de faixa do Miller–Madow. SOMENTE LEITURA da evidência preservada: nenhuma
inferência nova do modelo, nenhum arquivo bruto ou relatório aprovado é alterado. Saída: ADENDO_01B_PARECER2.md + addenda/*.csv.
Uso: python addendum_01b.py runs/local_v1_r2/01B_cuda [runs/local_v1/01B_cuda]"""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
from analysis_core import summarise_synthetic, RANGE_TOL
from step01 import md, sha
VERSION='01B-addendum-1.0.0'
TIE_ATOL=1e-9;TIE_RTOL=1e-6   # co-winner if RMSE <= min + max(atol, rtol*min); declared before computing
METHODS=['plugin','miller_madow','dirichlet_half']

def cowinners(ss):
    """Per scenario (N,K,structure,metric): methods whose RMSE is within the tie tolerance of the minimum."""
    rows=[]
    for (n,k,st,me),g in ss.groupby(['N','K','structure','metric']):
        g=g.set_index('method').RMSE.reindex(METHODS);m=g.min();tol=max(TIE_ATOL,TIE_RTOL*m);win=[x for x in METHODS if g[x]<=m+tol]
        rows.append(dict(N=n,K=k,structure=st,metric=me,min_RMSE=float(m),cowinners=';'.join(win),n_winners=len(win),exclusive=win[0] if len(win)==1 else None,
                         **{f'RMSE_{x}':float(g[x]) for x in METHODS}))
    return pd.DataFrame(rows)

def published_counts(ss):
    """Reproduces the published rule: idxmin over the summary ordered by (N,K,structure,method,metric,truth) => ties go to the alphabetically first method."""
    best=ss.loc[ss.groupby(['N','K','structure','metric']).RMSE.idxmin()];return best.groupby(['metric','method']).size().unstack(fill_value=0).reindex(columns=METHODS,fill_value=0)

def win_counts(cw):
    rows=[]
    for me,g in cw.groupby('metric'):
        row=dict(metric=me,scenarios=len(g))
        for x in METHODS:
            row[f'{x}_exclusive']=int((g.exclusive==x).sum());row[f'{x}_cowinner']=int(g.cowinners.str.split(';').map(lambda s:x in s).sum())
        row['ties_gt1']=int((g.n_winners>1).sum());rows.append(row)
    return pd.DataFrame(rows)

def tie_structure(cw):
    t=cw[cw.n_winners>1];return t.groupby(['structure','metric','cowinners']).size().reset_index(name='scenarios')

def out_of_range(sim):
    """Miller–Madow (and the others) are never truncated; report estimates outside [0, log2 K] and negative values."""
    s=sim.copy();s['hi']=np.log2(s.K)
    s['below0']=s.value<-RANGE_TOL;s['above']=s.value>s.hi+RANGE_TOL
    return s.groupby(['method','metric']).agg(n=('value','size'),below_zero=('below0','sum'),above_log2K=('above','sum'),min_value=('value','min'),max_over_log2K=('value',lambda v:float((v/s.loc[v.index,'hi']).max()))).reset_index()

def dirichlet_illustration(cases,a=.5,draws=400000,seed=20261217):
    """H of the posterior-MEAN distribution (what the pipeline reports) vs the posterior EXPECTATION of H under Dirichlet(n_i + a).
    E[H] (nats) = psi(A+1) - sum_i (alpha_i/A) psi(alpha_i+1) (closed form), checked by Monte Carlo."""
    from scipy.special import digamma
    rng=np.random.default_rng(seed);rows=[]
    for counts in cases:
        al=np.asarray(counts,float)+a;A=al.sum();pm=al/A;h_mean=float(-(pm*np.log2(pm)).sum())
        e_h=float((digamma(A+1)-(al/A*digamma(al+1)).sum())/math.log(2))
        x=rng.dirichlet(al,size=draws);mc=float(np.mean(-(np.where(x>0,x*np.log2(np.where(x>0,x,1)),0)).sum(1)));se=float(np.std(-(np.where(x>0,x*np.log2(np.where(x>0,x,1)),0)).sum(1),ddof=1)/math.sqrt(draws))
        plug=np.asarray(counts,float);plug=plug[plug>0]/plug.sum()
        rows.append(dict(counts=str(list(counts)),plugin_H=float(-(plug*np.log2(plug)).sum())+0.0,H_of_posterior_mean=h_mean,posterior_expectation_of_H_closed_form=e_h,posterior_expectation_monte_carlo=mc,mc_se=se,diff_closed_vs_mc_in_se=(e_h-mc)/se))
    return pd.DataFrame(rows)

def decomposition(g):
    """S_seq = S_first + S_rest; CE_rest = S_rest/(L-1) only for L>1 (ND for L=1); by family and by target length."""
    g=g.copy();g['L']=g.target_tokens;g['len_class']=pd.cut(g.L,[0,1,3,5,100],labels=['L=1','L=2–3','L=4–5','L≥6']).astype(str)
    def agg(x):
        m=x[x.L>1];tot=float(x.S_seq.sum())
        return pd.Series(dict(textos=len(x),L_medio=float(x.L.mean()),soma_S_seq=tot,soma_S_first=float(x.S_first.sum()),soma_S_rest=float(x.S_rest.sum()) if len(m) else None,
                              participacao_1a_posicao=float(x.S_first.sum()/tot) if tot else None,textos_L_maior_1=len(m),CE_medio=float(x.CE.mean()),CE_rest_medio_L_maior_1=float(m.CE_rest.mean()) if len(m) else None,CE_rest_ND=int((x.L==1).sum())))
    f=g.groupby('family').apply(agg,include_groups=False).reset_index();c=g.groupby('len_class').apply(agg,include_groups=False).reset_index()
    return f,c

def build(run,old=None):
    run=Path(run);out=run/'addenda';out.mkdir(exist_ok=True);T=[];A=T.append
    sim=pd.read_csv(run/'simulation_raw.csv');ss=summarise_synthetic(sim);cw=cowinners(ss);wc=win_counts(cw);pc=published_counts(ss)
    gen=pd.read_csv(run/'analysis'/'generations.csv');fam,cls=decomposition(gen);oor=out_of_range(sim);ts=tie_structure(cw)
    dil=dirichlet_illustration([[3,0],[5,1,0,0],[10,0,0,0,0,0,0,0],[2,2]])
    for n,v in (('rmse_cowinners',cw),('rmse_win_counts',wc),('rmse_published_rule_counts',pc.reset_index()),('rmse_tie_structure',ts),('out_of_range',oor),('dirichlet_illustration',dil),('S1_decomposition_by_family',fam),('S1_decomposition_by_length',cls)):v.to_csv(out/(n+'.csv'),index=False)
    A(f'# Adendo versionado do Passo 01-B ao parecer 01-B (`{VERSION}`)')
    A('Escopo: **somente leitura** da evidência preservada; nenhuma inferência nova do modelo; o relatório aprovado e os arquivos brutos **não** foram alterados. Fonte do parecer: `MORSM_AI_PARECER_01B_AUTORIZACAO_02.md` §1. Complementa, sem substituir, o relatório de 01-B.')
    A(f'- Campanha lida: `{run.parent.name}/{run.name}`; relatório de 01-B (hash preservado) SHA-256 `{sha(run/"MORSM_AI_PASSO_01B_RELATORIO_FINAL.md")}`; `simulation_raw.csv` SHA-256 `{sha(run/"simulation_raw.csv")}`; `analysis/generations.csv` SHA-256 `{sha(run/"analysis"/"generations.csv")}`.')
    A(f'- Regra de empate declarada **antes** de calcular: método co-vencedor se RMSE ≤ mínimo + max({TIE_ATOL:g}, {TIE_RTOL:g}·mínimo). Vitória exclusiva = um único co-vencedor.')
    A('## 1. Empates de RMSE e co-vencedores')
    A('A contagem publicada usa `idxmin`, que em empate escolhe o **primeiro método em ordem alfabética** (`dirichlet_half` < `miller_madow` < `plugin`); portanto a contagem publicada **não** é uma medida de superioridade. Contagem publicada reproduzida desta campanha:\n\n'+md(pc.reset_index()))
    A('Vitórias exclusivas e participações como co-vencedor (por métrica; 60 cenários = 5 N × 4 K × 3 estruturas, cada métrica):\n\n'+md(wc))
    A('Onde ocorrem os empates (estrutura × métrica × conjunto de co-vencedores):\n\n'+md(ts))
    A('Leitura: os empates concentram-se nas sequências periódicas, nas quais a fase aleatória não altera a distribuição de contagens (ou o altera de modo idêntico entre métodos); ali a variabilidade entre réplicas é nula ou quase nula e dois ou mais estimadores atingem o mesmo erro. Isso é consequência da construção sintética, não evidência sobre linguagem. Nenhuma contagem aqui indica estimador universal; o desempenho depende de N, K e estrutura (decisão D16/parecer §1 e §2). Tabela completa por cenário: `addenda/rmse_cowinners.csv`.')
    if old:
        o=Path(old);sim0=pd.read_csv(o/'simulation_raw.csv');ss0=summarise_synthetic(sim0);        same=sha(o/'simulation_raw.csv')==sha(run/'simulation_raw.csv')
        A(f'### 1.1 Campanha 1.0.0 (a avaliada pelo parecer), `{o.parent.name}/{o.name}`\n\n`simulation_raw.csv` da 1.0.0 SHA-256 `{sha(o/"simulation_raw.csv")}`: '+('**byte a byte idêntico** ao da 1.1.0 (mesmo gerador com semente por sequência, D12; as mudanças da 1.1.0 afetaram a análise, não a simulação); portanto as contagens abaixo são as mesmas. ' if same else 'DIFERENTE do da 1.1.0; as duas contagens são mostradas. ')+'Contagem publicada 1.0.0 (reproduz 25/35/0, 12/46/2 e 10/23/27 do parecer):\n\n'+md(published_counts(ss0).reset_index())+'\n\nVitórias exclusivas e co-vencedores 1.0.0:\n\n'+md(win_counts(cowinners(ss0))))
        cowinners(ss0).to_csv(out/'rmse_cowinners_v1_0_0.csv',index=False);win_counts(cowinners(ss0)).to_csv(out/'rmse_win_counts_v1_0_0.csv',index=False)
    A('## 2. Valores fora de faixa e MI negativa (preservados, sem truncamento)')
    A('Estimativas fora de [0, log2 K] e valores negativos são reportados como produzidos; o Miller–Madow pode ultrapassar log2 K (H0) e gerar MI negativa por somar correções diferentes às três entropias; **nenhum valor foi truncado retroativamente**.\n\n'+md(oor))
    A('## 3. O que o estimador Dirichlet ½ calcula')
    A('O pipeline reporta **H(p̃)**, a entropia da distribuição posterior **média** p̃_i = (n_i + ½)/(n + K/2) (marginal) ou (n_ij + ½)/(n_pares + K²/2) (conjunta). Isto **não** é a esperança posterior da entropia E[H(p) | dados] com p ~ Dirichlet(n_i + ½): por convexidade, E[H(p)] ≠ H(E[p]). Fórmula fechada (nats): E[H] = ψ(A+1) − Σ_i (α_i/A) ψ(α_i+1), com α_i = n_i + ½ e A = Σα_i; verificada por Monte Carlo (400 000 sorteios; diferença em erros-padrão na última coluna).\n\n'+md(dil))
    A('Os números do 01-B referem-se a H(p̃). Trocar por E[H | dados] seria outro estimador e exigiria outro protocolo.')
    A('## 4. Verdades periódica e Markov: processo estacionário, fase e inicialização')
    A('- **IID:** símbolos uniformes independentes; verdade H0 = Hcond = log2 K.\n- **Periódico:** x_t = (t + φ) mod K, com fase φ uniforme em {0, …, K−1} sorteada **por sequência**; o processo é estacionário por mistura de fases; verdade Hcond = 0 e MI = log2 K. O sorteio da fase não altera Hcond (cada contexto tem um único sucessor), por isso vários estimadores empatam.\n- **Markov:** cadeia simétrica com P(ficar) = 0,7 e P(ir a cada outro estado) = 0,3/(K−1); estado inicial uniforme (= distribuição estacionária); verdade Hcond = −0,7 log2 0,7 − 0,3 log2(0,3/(K−1)) e H0 = log2 K. As verdades referem-se ao processo estacionário; a amostra finita começa no estado sorteado e não há *burn-in*.')
    A('## 5. Decomposição da surpresa: primeira posição × restante (84 referências)')
    A('S_seq = S_first + S_rest; CE_rest = S_rest/(L − 1) **apenas para L > 1** (ND para L = 1). S_first e CE usam o gabarito e **não** são características operacionais (parecer §1). Associação por construção: CE = S_seq/L contém S_first; não é descoberta causal.\n\nPor família:\n\n'+md(fam)+'\n\nPor comprimento do alvo (tokens):\n\n'+md(cls))
    A(f"Totais: ΣS_first/ΣS_seq = {gen.S_first.sum()/gen.S_seq.sum():.4f} (84 referências); restrito a L > 1: {gen[gen.target_tokens>1].S_first.sum()/gen[gen.target_tokens>1].S_seq.sum():.4f}. (Parecer, a partir de valores arredondados da tabela: 91,14 % e 86,35 %.)")
    A('## 6. Nenhuma nova inferência')
    A('Os testes de permutação (5/48 com p nominal ≤ 0,05; 0/48 após Bonferroni/Holm) **não** são reinterpretados: o teste é condicional ao histograma com suporte muito esparso e não demonstra ausência de estrutura. H0, Hcond e MI permanecem diagnósticos exploratórios, não objetivos de minimização.')
    p=run/'ADENDO_01B_PARECER2.md';p.write_text('\n\n'.join(T)+'\n',encoding='utf-8');return p

if __name__=='__main__':
    p=build(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None);print(p,sha(p))
