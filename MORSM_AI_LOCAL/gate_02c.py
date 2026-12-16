"""Gate de entrada do Passo 02-C e relatório consolidado de encerramento (02-B + 02-B.M). Só lê arquivos, calcula hashes e roda os testes;
não executa inferência, não carrega o modelo (a sonda de GPU importa só o torch num processo separado) e não cria nem altera decisões humanas.
Uma condição só fica CUMPRIDA se a evidência for verificada aqui; o que depende de pessoa fica PENDENTE HUMANO e bloqueia o 02-C."""
import argparse, json, re, subprocess, sys, zipfile
from pathlib import Path
import pandas as pd
import step02bm as M
from step01 import md, jread

VERSION='gate-02C-1.1.0'   # 1.1.0: C13 exige todos os hashes do prompt do 02-C e confere cada um com o arquivo; C05 exige o adendo de encerramento do 02-B.H; C14/C15 incorporam step02c (oráculo, materiais, congelamento)
ROOT=Path(__file__).resolve().parent
ADD02B=ROOT/'runs'/'02B_addendum_cpu'/'02b_add_v1';CLOSE=ROOT/'runs'/'02BM_cpu'/'02bm_v1_rev1';OUTREL='runs/encerramento_02B_02BM'
P02B='MORSM_AI_PARECER_02B_AUTORIZACAO_CONDICIONADA_02C.md';P02B_SHA='b8589a71413146921ba2ae2576f21af9839324c396cbe0760eb17b724a2d1c45'
P02BM='MORSM_AI_PARECER_02BM_ENCERRAMENTO_E_TRANSICAO_02C.md'
R02B='runs/local_v1_r2/02B_cuda/MORSM_AI_PASSO_02B_RELATORIO_FINAL.md';R02B_SHA='9d6a8eda947a6e4a9cc5909effa352825a47010e65ee42743d77c5adf3badb42'
R02BM='runs/02BM_cpu/02bm_v1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL.md';R02BM_SHA='4f3fa25830414b71ef8bd62ef6202570663cc4360f379b74f1645d30b91ca01f'
FIXED={'MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md':'0d9c19f6e2b2e353de6574249716cc7816e7fc744e6280edca5870ef34aa7c53',
       'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md':'45e231f20ffa008f9cf9bbb89ad029e5a86ba15aa9f2ec1940c132ae1654c291',
       'decisions/02BM.md':'4406f8745b9fd31158366e196a9dc89ea46a38c92bfed5d1b1f44098ec8124f9'}
DECISAO_02BM='decisions/02BM_encerramento.md';REVIEW_FILE='REVISAO_ADVERSARIAL_ENCERRAMENTO.md'
TESTS=[('tests_local.py',['tests_local.py']),('tests/test_step02bm.py',['tests/test_step02bm.py']),('tests/test_closing.py',['tests/test_closing.py']),('tests/test_step02bh.py',['tests/test_step02bh.py']),('tests/test_step02c.py',['tests/test_step02c.py'])]

def h(p):p=ROOT/p;return M.sha(p) if p.exists() else None
def status(folder):p=folder/'STATUS.json';return jread(p) if p.exists() else {}

def corpus_02c():
    """Static checks of the frozen 02-C corpus (no code is executed): 12 cases, 4 families x 3 defects, 4 public + 6 confirmation tests,
    disjoint inputs, the initial code fails the public tests as recorded."""
    c=jread(ROOT/'data'/'corpus_02C.json');fam=pd.Series([x['family'] for x in c]).value_counts().to_dict()
    pub=[x['public']['tests_total'] for x in c];conf=[x['confirmation']['tests_total'] for x in c]
    disj=all(not ({json.dumps(d['input']) for d in x['public']['details']}&{json.dumps(d['input']) for d in x['confirmation']['details']}) for x in c)
    fails=all(x['public']['functional'] is False for x in c)
    ok=len(c)==12 and fam=={'TRIM':3,'SECOND':3,'DESC':3,'MIDRANGE':3} and set(pub)=={4} and set(conf)=={6} and disj and fails
    return ok,f'{len(c)} casos; famílias {fam}; públicos {sorted(set(pub))}; confirmação {sorted(set(conf))}; entradas disjuntas={disj}; código inicial reprova os públicos={fails}'

def gpu_probe():
    code='import torch,json;a=torch.cuda.is_available();print(json.dumps(dict(cuda=a,device=torch.cuda.get_device_name(0) if a else None,torch=torch.__version__)))'
    try:
        r=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=180);return json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode==0 else dict(cuda=None,erro=r.stderr[-300:])
    except Exception as e:return dict(cuda=None,erro=str(e))

def run_tests(logdir):
    out=[]
    for name,args in TESTS:
        r=subprocess.run([sys.executable,'-m','pytest',*args,'-q','-p','no:cacheprovider'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
        (logdir/f'pytest_{Path(name).stem}.log').write_text(r.stdout+r.stderr,encoding='utf-8')
        m=re.search(r'(\d+) passed',r.stdout);f=re.search(r'(\d+) failed',r.stdout)
        out.append(dict(suite=name,passed=int(m.group(1)) if m else 0,failed=int(f.group(1)) if f else 0,codigo=r.returncode,resumo=(r.stdout.strip().splitlines() or [''])[-1]))
    return pd.DataFrame(out)

ACCEPT_C05='PENDÊNCIA C05 ACEITA PELO RESPONSÁVEL'   # literal marker the human must write in decisions/02B.md to accept the blind-review pendency
PROV_OK='REVISÃO HUMANA INDEPENDENTE CONFIRMADA'       # literal marker the human must write in decisions/02BH_procedencia.md (with reviewer, method, AI assistance)
BH=ROOT/'runs'/'02BH_cpu'/'02bh_v1'
CLOSING_BH=ROOT/'runs'/'02BH_cpu'/'02bh_v1_encerramento'
REQUIRED_HASHES_V11={'adendo 02-B':'runs/02B_addendum_cpu/02b_add_v1/ADENDO_CORRECOES_02B.md','relatório 02-B.M rev1':'runs/02BM_cpu/02bm_v1_rev1/MORSM_AI_PASSO_02BM_RELATORIO_FINAL_rev1.md',
                     'relatório consolidado':'runs/encerramento_02B_02BM/MORSM_AI_ENCERRAMENTO_02B_02BM_E_GATE_02C.md','relatório 02-B.H':'runs/02BH_cpu/02bh_v1/MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md',
                     'adendo de encerramento 02-B.H':'runs/02BH_cpu/02bh_v1_encerramento/ADENDO_ENCERRAMENTO_02BH.md'}
CLOSING_SCRIPTS=['addendum_02b.py','closing_02bm.py','closing_02bm_report.py','build_referencial_v1_1.py','gate_02c.py','step02bh.py','step02bh_report.py','closing_02bh.py','step02c_retro.py']
def decision_02b():
    """Minimum content of decisions/02B.md checkable by script: date, the required hashes, the words autoriz* and escopo.
    The human text itself is not verifiable by script."""
    p=ROOT/'decisions'/'02B.md'
    if not p.exists():return False,False,'ausente; não é criado por script (proibido fabricar autorização)'
    t=p.read_text(encoding='utf-8');need={'data dd/mm/aaaa':bool(re.search(r'\d{2}/\d{2}/\d{4}',t)),'hash relatório 02-B':R02B_SHA in t,'hash parecer 02-B':P02B_SHA in t,
                                          'hash parecer de encerramento':(h(P02BM) or 'x') in t,'autorização':'autoriz' in t.lower(),'escopo':'escopo' in t.lower()}
    for lab,rel in REQUIRED_HASHES_V11.items():need[f'hash completo e atual: {lab}']=(h(rel) or 'x') in t   # 1.1.0: each full hash must equal the file as it is now
    miss=[k for k,v in need.items() if not v];return not miss,ACCEPT_C05 in t,('conteúdo mínimo presente; o texto humano exige conferência humana' if not miss else 'faltam: '+', '.join(miss))
def review_done():
    """C09: the adversarial review file must hold the review and a treatment table that covers every finding id (A1, A2, …) it lists."""
    p=ROOT/OUTREL/REVIEW_FILE
    if not p.exists():return False,'não executada'
    t=p.read_text(encoding='utf-8');ids=set(re.findall(r'\bA(\d{1,2})\.',t.split('## Tratamento dos achados')[0]));tr=t.split('## Tratamento dos achados')[1] if '## Tratamento dos achados' in t else ''
    miss=sorted((i for i in ids if not re.search(rf'^\| A{i} \|',tr,flags=re.M)),key=int)
    return bool(ids) and not miss,f'{len(ids)} achados; sem tratamento: {", ".join("A"+i for i in miss) or "nenhum"}'
def checklist(tests,gpu,corpus):
    s02b=status(ADD02B);s02bm=status(CLOSE);rows=[];d_ok,d_acc,d_msg=decision_02b();r_ok,r_msg=review_done()
    hc=lambda *ps:'; '.join(f'{p} {M.sha(ADD02B/"analysis"/p)[:16]}…' for p in ps if (ADD02B/'analysis'/p).exists())
    def C(cid,cond,fonte,ok,evid,estado=None,bloqueia=True):
        rows.append(dict(id=cid,condicao=cond,fonte=fonte,estado=estado or ('CUMPRIDO' if ok else 'NÃO CUMPRIDO'),bloqueia_02C=bool(bloqueia and (estado or ('CUMPRIDO' if ok else 'x'))!='CUMPRIDO'),evidencia=evid))
    C('C01','Parecer original do 02-B copiado para a raiz, sem substituição',f'{P02BM} §1, §4',h(P02B)==P02B_SHA,f'{P02B} SHA-256 {h(P02B)}')
    C('C02','Relatórios de referência íntegros (02-B e 02-B.M originais)',f'{P02BM} §1',h(R02B)==R02B_SHA and h(R02BM)==R02BM_SHA,f'{R02B} {h(R02B)}; {R02BM} {h(R02BM)}')
    integ=pd.read_csv(ADD02B/'analysis'/'integrity_checks.csv') if (ADD02B/'analysis'/'integrity_checks.csv').exists() else pd.DataFrame(dict(ok=[False]))
    a_ok=s02b.get('status')=='COMPUTACIONAL_COMPLETO' and bool(integ.ok.all())
    C('C03','02-B §3.1: G10 corrigida, predições individuais, consistência, AUC por família, limite do Brier no truncamento',f'{P02B} §3.1',a_ok,f'{ADD02B.relative_to(ROOT).as_posix()}/ADENDO_CORRECOES_02B.md SHA-256 {h(ADD02B.relative_to(ROOT)/"ADENDO_CORRECOES_02B.md")}; {int(integ.ok.sum())}/{len(integ)} verificações')
    C('C04','02-B §3.2: cinco contrastes externos, replicação dos 17, métodos de intervalo e multiplicidade',f'{P02B} §3.2',a_ok and (ADD02B/'analysis'/'replication_17.csv').exists(),'adendo 02-B §2; '+hc('replication_17.csv','interval_methods.csv','dl_intervals_17.csv'))
    pk=ADD02B/'revisao_humana'/'REVISAO_CEGA_02B_CORRIGIDO.csv';filled=False
    if pk.exists():
        b=pd.read_csv(pk,encoding='utf-8-sig',dtype=str,keep_default_na=False);filled=bool(len(b)==555 and (b.semantica.str.strip()!='').all() and (b.formato_conforme.str.strip()!='').all())
    s2bh=status(BH);audited=s2bh.get('status')=='COMPUTACIONAL_COMPLETO'
    pv=ROOT/'decisions'/'02BH_procedencia.md';confirmed=pv.exists() and PROV_OK in pv.read_text(encoding='utf-8')
    cb=status(CLOSING_BH);closed=cb.get('c05')=='CUMPRIDO' and h(CLOSING_BH.relative_to(ROOT)/'ADENDO_ENCERRAMENTO_02BH.md')==cb.get('adendo_sha256')   # 1.1.0: closing addendum (47 checks) must pass
    confirmed=confirmed and closed
    st='CUMPRIDO' if (filled and audited and confirmed) else ('PENDÊNCIA ACEITA PELO RESPONSÁVEL' if d_acc else ('PARCIALMENTE CUMPRIDO' if (filled and audited) else 'PENDENTE HUMANO'))
    C('C05','02-B §3.3: auditoria humana independente e cega de F08/F01C/F10 e ND',f'{P02B} §3.3; {P02BM} §4',st=='CUMPRIDO',
      f'revisão: {pk.relative_to(ROOT).as_posix()} SHA-256 {M.sha(pk) if pk.exists() else "ND"}; completa = {filled}; auditada pelo 02-B.H = {audited} ({BH.relative_to(ROOT).as_posix()}); '
      f'declaração de revisão humana independente em decisions/02BH_procedencia.md ("{PROV_OK}", declaração do responsável, não verificada pelo software) e adendo de encerramento {CLOSING_BH.relative_to(ROOT).as_posix()} ({cb.get("checks","ND")} conferências, SHA-256 {cb.get("adendo_sha256","ND")}) = {confirmed}; aceitação da pendência em decisions/02B.md = {d_acc}',estado=st)
    if st=='PENDÊNCIA ACEITA PELO RESPONSÁVEL':rows[-1]['bloqueia_02C']=False
    C('C06','02-B §3.4: variância em três níveis, Pareto externo, sensibilidade sem F08, custo × desempenho por família',f'{P02B} §3.4',a_ok and (ADD02B/'analysis'/'variance_three_levels.csv').exists(),hc('variance_three_levels.csv','pareto_test.csv','pareto_dev_sem_F08.csv','family_treatment.csv'))
    tc=tests[tests.suite=='tests/test_closing.py'];t_ok=len(tc)==1 and int(tc.codigo.iloc[0])==0
    uses=(ROOT/'step02c.py').exists() and 'truncation_expected(' in (ROOT/'step02c.py').read_text(encoding='utf-8')
    C('C07','02-B §3.5: gate de EOS corrigido com teste unitário do caso EOS no teto; o gate do 02-C usa a mesma função',f'{P02B} §3.5',a_ok and t_ok and uses,f'analysis_core.truncation_expected (SHA-256 de analysis_core.py {h("analysis_core.py")[:16]}…); tests/test_closing.py; 0 divergências em 4620 registros. Requisito: o gate do 02-C deve usar esta função')
    cv=pd.read_csv(ADD02B/'analysis'/'code_versions.csv') if (ADD02B/'analysis'/'code_versions.csv').exists() else None
    C('C08','02-B §3.5: versões de código de geração, avaliação e análise separadas; manifesto histórico e atual',f'{P02B} §3.5',cv is not None,
      hc('code_versions.csv')+'; EXPORT_MANIFEST.json (histórico) + EXPORT_MANIFEST_ADENDO_02B.json. Ressalva: bytes do run.py congelado não preservados (D44 declarada, não verificável byte a byte); aceitação humana pendente')
    C('C09','Revisão adversarial (reviewer2) do pacote de encerramento, com cada achado tratado',f'{P02B} §3.5; CLAUDE.md global',r_ok,f'{OUTREL}/{REVIEW_FILE}: {r_msg}',estado=None if r_ok else 'PENDENTE')
    c_ok=s02bm.get('status')=='COMPUTACIONAL_COMPLETO'
    C('C10','Ajustes de encerramento do 02-B.M (F08, D46/D48, M08 OOF interno, M10, linguagem, rev1, manifesto)',f'{P02BM} §3',c_ok,f'{CLOSE.relative_to(ROOT).as_posix()}/ADENDO_ENCERRAMENTO_02BM.md; rev1 SHA-256 {s02bm.get("rev1_sha256")}')
    C('C11','Referencial v1.1 consolidado; v1.0 e extensão preservados',f'{P02BM} §6; pedido do responsável',(ROOT/'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md').exists() and all(h(k)==v for k,v in FIXED.items() if k.startswith('MORSM')),
      f'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md SHA-256 {h("MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md")}',bloqueia=False)
    dm=ROOT/DECISAO_02BM;dm_ok=dm.exists() and 'Aceite o resultado negativo de Mahalanobis' in dm.read_text(encoding='utf-8') and h('decisions/02BM.md')==FIXED['decisions/02BM.md']
    C('C12','Decisão humana do 02-B.M registrada separadamente; decisions/02BM.md mantido',f'{P02BM} §4, §7',dm_ok,f'{DECISAO_02BM} SHA-256 {h(DECISAO_02BM)}; decisions/02BM.md inalterado',bloqueia=False)
    C('C13','Autorização humana real do 02-C em decisions/02B.md (data, texto do responsável, hashes do relatório e dos pareceres, escopo)',f'{P02B} §6; {P02BM} §4; CLAUDE.md regra 1',d_ok,
      d_msg,estado=None if d_ok else 'PENDENTE HUMANO')
    import step02c as SC
    cc,cc_ok=SC.corpus_checks();g_,e_=SC.split_materials(jread(ROOT/'data'/'corpus_02C.json'));mat_ok=g_==jread(SC.GEN_FILE) and e_==jread(SC.EVAL_FILE) and 'confirmation' not in SC.GEN_FILE.read_text(encoding='utf-8')
    C('C14','Corpus do 02-C congelado e íntegro (hash), estrutura do plano original, oráculo independente, falha inicial reproduzida e materiais de geração/avaliação separados',f'{P02BM} §5; prompts/PASSO_02_02B_02C.md',corpus[0] and cc_ok and mat_ok and h('data/corpus_02C.json')==jread(ROOT/'protocol'/'FROZEN_02B.json')['source_hashes']['data/corpus_02C.json'],
      f'data/corpus_02C.json SHA-256 {h("data/corpus_02C.json")}; {corpus[1]}; oráculo = gabarito em {int(cc.oracle_ok.sum())}/12; código inicial reinterpretado reproduz o registrado em {int(cc.initial_reproduced.sum())}/12 e reprova ≥ 1 público em {int(cc.initial_fails_public.sum())}/12; '
      f'material de geração sem testes ocultos e derivado do corpus = {mat_ok} (geração {h("data/corpus_02C_generation.json")[:16]}…, avaliação {h("data/corpus_02C_evaluation.json")[:16]}…)')
    tl=tests[tests.suite=='tests_local.py']
    try:fz=SC.check_frozen();fz_ok=True;fz_msg=f'protocol/FROZEN_02C.json ({fz["protocol_version"]}, pytest {fz["pytest"]["summary"]}) confere com os arquivos atuais'
    except Exception as e:fz_ok=False;fz_msg=f'congelamento do 02-C: {e}'
    tc2=tests[tests.suite=='tests/test_step02c.py'];t2_ok=len(tc2)==1 and int(tc2.codigo.iloc[0])==0
    C('C15','Plano 02-C 144 tentativas / piloto 48, adaptador do tokenizer (lista, mapping, tensor; rejeita lote, vazio, bool, IDs inválidos) e protocolo 02-C congelado','CLAUDE.md regra 4; prompts/PASSO_02_02B_02C.md; PROTOCOL_02C.md',len(tl)==1 and int(tl.codigo.iloc[0])==0 and t2_ok and fz_ok,
      f'tests_local.py: {tl.resumo.iloc[0] if len(tl) else "ND"} (inclui test_plan[02C-144-48] e test_adapter*); tests/test_step02c.py: {tc2.resumo.iloc[0] if len(tc2) else "ND"}; {fz_msg}. O smoke real do tokenizer é a primeira tarefa do 02-C, depois deste gate')
    C('C16','GPU CUDA disponível; código de fallback automático para CPU presente (processo novo, perfil separado)','CLAUDE.md regra 3; pareceres §4.3/§5',bool(gpu.get('cuda')) and 'Restarting entire stage in CPU profile' in (ROOT/'run.py').read_text(encoding='utf-8'),
      f'sonda (só torch, sem modelo): {json.dumps(gpu,ensure_ascii=False)}; presença do reinício em CPU em run.py (`--device auto`) verificada por leitura do código, não exercitada aqui',bloqueia=False)
    bad=[s for s in CLOSING_SCRIPTS if re.search(r'import\s+transformers|from\s+transformers|Backend\(',(ROOT/s).read_text(encoding='utf-8'))]
    C('C17','Nenhum fator novo (kNN, Mahalanobis) acrescentado ao 02-C; nenhum script do encerramento carrega o modelo',f'{P02BM} §5',corpus[0] and not bad,
      f'corpus_02C com o hash congelado; leitura dos {len(CLOSING_SCRIPTS)} scripts do encerramento: nenhum importa transformers nem instancia Backend' if not bad else f'scripts suspeitos: {bad}',bloqueia=False)
    allt=bool((tests.codigo==0).all())
    C('C18','Testes automáticos do projeto','CLAUDE.md regra 3',allt,'; '.join(f'{r.suite}: {r.resumo} (código {r.codigo})' for r in tests.itertuples()))
    return pd.DataFrame(rows)

def report(ck,tests,gpu,w):
    blk=ck[ck.bloqueia_02C];L=[];A=L.append;s02bm=status(CLOSE)
    n_alt=len(re.findall(r'^## \d+\. (RELATORIO_FINAL|REPORT_FOR_REVIEW) — ',(CLOSE/'REGISTRO_DE_ALTERACOES_rev1.md').read_text(encoding='utf-8'),flags=re.M))   # entries only, not headings quoted inside the texts
    n_blind=len(pd.read_csv(ADD02B/'revisao_humana'/'REVISAO_CEGA_02B.csv',encoding='utf-8-sig'));pc=pd.read_csv(ADD02B/'analysis'/'pred_consistency.csv')
    j=pd.read_csv(CLOSE/'analysis'/'m10_flag_summary.csv');j=j[(j.variante!='primária')&j.jaccard_vs_primaria.notna()].jaccard_vs_primaria
    f2=lambda x:f'{x:.2f}'.replace('.',',')
    A('# MORSM-AI — Encerramento do Passo 02-B.M, correções do Passo 02-B e gate de entrada do Passo 02-C\n')
    A(f'Gerado em {M.utc()} por `gate_02c.py` (`{VERSION}`). Execução em CPU, sem nova inferência e sem carregar o modelo; nenhum resultado, rótulo, critério ou relatório anterior foi alterado (os originais estão preservados com hash). Este documento não é aprovação humana.\n')
    A('## 1. Decisões humanas\n')
    A(f'- **Registrada (16/12/2026):** "Aceite o resultado negativo de Mahalanobis como preditor pré-geração, preservando integralmente os resultados científicos." Texto do responsável nesta sessão; registro em `{DECISAO_02BM}`. O responsável também pediu: não executar novos experimentos de Mahalanobis ou kNN; preservar a fundamentação matemática para DOE, misturas, otimização robusta e monitoramento; consolidar o referencial v1.1; não avançar para RSM, misturas ou Passo 03.\n'
      '- **Não registrada:** autorização do 02-C. O responsável pediu que o gate fosse apresentado *para aprovação*; `decisions/02B.md` não foi criado.\n')
    A('## 2. Passo 02-B.M — encerramento\n')
    A(f'Resultado científico inalterado: a distância de Mahalanobis (D_LW) não acrescenta valor preditivo ao modelo C em nenhum esquema, não identifica famílias novas e, como abstenção, só reduz risco ao rejeitar famílias inteiras. Linha encerrada por decisão humana. Ajustes (adendo `{CLOSE.relative_to(ROOT).as_posix()}/ADENDO_ENCERRAMENTO_02BM.md`, revisão `02BM-closing-1.0.0`, run-id `02bm_v1` preservado):\n')
    A('- **F08:** não havia inconsistência nos dados. A coluna "sinalizadas_q95" do §6.6 era a proporção, rotulada como contagem; recontagem: 9 de 36 (25 %), todas em concise/plain.\n'
      '- **D46/D48:** aceitos tecnicamente pelo parecer; o bootstrap vazado agora está marcado como superado em todas as menções; as 2 verificações com ok fixo não entram em nenhum gate.\n'
      '- **M08:** os limiares de $1-\\hat p$ foram refeitos com OOF interno aninhado, como sensibilidade descritiva. Isso **refutou uma explicação do relatório original**: o "+0,0000" de $1-\\hat p$ no externo não era artefato do limiar in-sample, porque com limiar OOF o q90 continua aceitando as 960 gerações externas. Corrigido nos rev1; o estado do item (iv) não muda. Custos e falhas entre rejeitados, que o protocolo pedia, foram acrescentados.\n'
      f'- **M10:** matriz de concordância e Jaccard das sinalizações. A concordância global é inflada pelos negativos, e o Jaccard contra a referência primária vai de {f2(j.min())} a {f2(j.max())}; não se afirma estabilidade universal.\n'
      f'- **Redação:** {n_alt} alterações, cada uma com texto original e proposto completos (`REGISTRO_DE_ALTERACOES_rev1.md`). O tempo de 154 s não incluía o adendo D48.\n')
    A('## 3. Passo 02-B — correções obrigatórias do parecer §3\n')
    A(f'Adendo `{ADD02B.relative_to(ROOT).as_posix()}/ADENDO_CORRECOES_02B.md` (`02B-addendum-1.0.0`), em CPU e sem inferência:\n')
    A(f'- A G10 vazia era um erro de chave no gráfico (os dados estavam certos). Foi corrigida; as predições individuais foram gravadas e {int(pc.ok.sum())}/{len(pc)} linhas de métricas reproduzidas (desvio máximo {f"{pc.max_abs_dev.max():.1e}".replace(".",",")}). A AUC por família de C em GROUP é 0,4916, contra 0,7719 agrupada.\n'
      '- A alegação "17/17 replicados" foi conferida quanto ao sinal, mas 2 dos 17 são constantes de desenho (comprimento do prompt): são 15 efeitos estocásticos. A multiplicidade foi declarada (49 contrastes, cerca de 2,45 falsos esperados).\n'
      +(f'- Revisão cega: o pacote de {n_blind} itens foi revisado (`REVISAO_CEGA_02B_CORRIGIDO.csv`) e auditado no Passo 02-B.H ({ck.loc[ck.id=="C05","estado"].iloc[0]}; procedência não informada). Ali o avaliador primário e o oráculo concordam com a revisão em todos os desfechos de sucesso estrito e normalizado; a discordância do primário está na semântica de saídas não conformes, que ele deixa como ND por desenho. A errata estilo × contrato foi registrada.\n'
       if (ADD02B/'revisao_humana'/'REVISAO_CEGA_02B_CORRIGIDO.csv').exists() else f'- A revisão humana cega **não foi feita** (exige pessoa independente): há um pacote cego pronto com {n_blind} itens. A errata estilo × contrato foi registrada.\n')
      +'- Variância em três níveis: o "V_intra" é W + B_I; a parcela entre sementes é minoritária na variância total, mas a maior dentro do V_intra no agregado (menor que B_I no tratamento primário). No Pareto externo, concise/plain/T0,3 não é dominado, mas não é único.\n'
      '- Gate de EOS: a formulação foi corrigida, com teste unitário do caso de fronteira e 0 divergências nos 4620 registros. Versões de código separadas por papel; os bytes do `run.py` congelado não foram preservados (D44, não verificável byte a byte).\n')
    A('## 4. Referencial matemático v1.1\n')
    A(f'`MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` (SHA-256 `{h("MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md")}`): v1.0 integral, com 70 blocos classificados (identidade matemática, método testado, hipótese testada, proposta não testada), a extensão do 02-B.M como MAT-22, os usos futuros como MAT-23 (maximin × D/I-ótimo com o mesmo orçamento, misturas em $q-1$ coordenadas, região elipsoidal calibrada em ruídos reais, monitoramento com variáveis não tautológicas) e um quadro validado × hipótese. O v1.0 e a extensão estão preservados.\n')
    A('## 5. Gate de entrada do Passo 02-C\n')
    A(md(ck[['id','condicao','estado','bloqueia_02C','evidencia']])+'\n')
    verdict='BLOQUEADO' if len(blk) else 'APTO PARA DECISÃO HUMANA'
    A(f'**Estado do gate: {verdict}.** Condições que impedem o início: {", ".join(f"{r.id} ({r.estado})" for r in blk.itertuples()) or "nenhuma"}.\n')
    A('**Para aprovar, o responsável precisa:**\n\n'
      '1. **C05 — revisão cega.** A revisão (`REVISAO_CEGA_02B_CORRIGIDO.csv`) foi entregue e auditada no Passo 02-B.H (`runs/02BH_cpu/02bh_v1/`), mas a procedência não foi informada. Para cumprir C05, registrar em `decisions/02BH_procedencia.md` quem revisou, o método, se houve assistência de IA e a independência em relação ao autor dos avaliadores, com a frase exata "'+PROV_OK+'" se e somente se isso for verdade. '
      'Alternativa: aceitar a pendência com a frase exata "'+ACCEPT_C05+'" em `decisions/02B.md`, registrando a consequência: a revisão serve como referência de procedência não confirmada, e sua concordância com o oráculo não prova a independência entre os dois.\n'
      '2. **C09 — revisão adversarial.** Ler `'+OUTREL+'/'+REVIEW_FILE+'` (achados e tratamento de cada um). O gate só marca C09 como cumprido se o arquivo trouxer a tabela de tratamento cobrindo todos os achados; isso confere a cobertura, não a qualidade do tratamento.\n'
      '3. **Aceitação humana de D46, D48 e da ressalva do `run.py` (D44).** Até aqui só o parecer técnico os aceitou. Registrar em `decisions/02B.md` se aceita D46/D48 (mesmo run-id `02bm_v1`) e o fato de que os bytes do `run.py` congelado do 02-B não existem mais (a afirmação de que só a exportação mudou não é verificável).\n'
      f'4. **C13 — autorização.** Escrever `decisions/02B.md` com data (dd/mm/aaaa), o próprio texto de autorização, o escopo aprovado (§6 abaixo), as pendências aceitas e os hashes: relatório 02-B `{R02B_SHA}`, parecer 02-B `{P02B_SHA}`, parecer de encerramento `{h(P02BM)}`, adendo 02-B `{h(ADD02B.relative_to(ROOT)/"ADENDO_CORRECOES_02B.md")}`, relatório 02-B.M rev1 `{s02bm.get("rev1_sha256")}` e este relatório. O script confere só a presença de data, hashes, "autoriz" e "escopo"; o texto humano exige leitura humana.\n')
    A('Depois disso, o 02-C começa pelo smoke do tokenizer e pelo piloto de 48 tentativas, no mesmo código e perfil, e só passa à campanha depois do gate do piloto.\n')
    A('## 6. Escopo do 02-C a preservar (parecer de encerramento §5; não alterado)\n')
    A('- Auditoria retrospectiva sem inferência dos 780 registros (720 + 60); `dev_new`/`ext_test` em adendo, se viável; `cap` em tabela separada e pareada. Normalização versionada; equivalência por AST restrita, sem eval ou exec.\n'
      '- Reparo: 12 casos TRIM/SECOND/DESC/MIDRANGE × 3 defeitos. F0 sem diagnóstico; F1 com os testes públicos em JSON; F2 com contagem e primeiro contraexemplo em texto; F3 com os mesmos campos em JSON compacto. 3 sementes pareadas, 144 tentativas; piloto 48; T = 0,3, p = 1, k = 0, teto 128. 4 testes públicos e 6 ocultos disjuntos, e os ocultos nunca vão ao modelo. F0 é retentativa; o baseline sem retentativa é distinto. Inferência por caso, não por semente.\n'
      '- GPU CUDA FP16 com batch 1 é o perfil preferencial. Se a GPU estiver indisponível ou houver falha genuína de recurso, a campanha recomeça inteira em CPU FP32, com novo perfil/ID; perfis não se misturam, e falha de I/O não é falha de GPU. STOP antes do 03; kNN, Mahalanobis e outros fatores não entram.\n')
    A('## 7. Revisão adversarial\n')
    rv=ROOT/OUTREL/REVIEW_FILE;A(f'Ver `{OUTREL}/{REVIEW_FILE}`.\n' if rv.exists() else 'PENDENTE.\n')
    A('## 8. Testes e integridade\n');A(md(tests)+'\n')
    A(f'Sonda de GPU (só `torch`, sem carregar o modelo): `{json.dumps(gpu,ensure_ascii=False)}`.\n')
    A('## 9. Limitações e pendências\n')
    A('- Tudo continua retrospectivo e condicionado às famílias observadas; nada é confirmação externa.\n- A revisão humana cega (C05) e a autorização do 02-C (C13) dependem do responsável.\n- Várias verificações de integridade dos adendos são de consistência interna (rotuladas assim nos arquivos); só as marcadas como pré-condição ou comparadas a arquivos externos podem falhar por dado errado.\n- As tabelas dos adendos não seguem o estilo de três filetes nem têm "Tabela N"/"Nota:"; aceitável em relatório técnico, a adaptar se entrarem em manuscrito.\n- Bytes do `run.py` congelado no 02-B indisponíveis (D44); para o 02-C, o congelamento deve guardar cópia dos arquivos.\n- O kNN fica como hipótese exploratória, fora do 02-C.\n')
    (w/'MORSM_AI_ENCERRAMENTO_02B_02BM_E_GATE_02C.md').write_text('\n'.join(L),encoding='utf-8');return verdict

ZIP_INCLUDE=['addendum_02b.py','closing_02bm.py','closing_02bm_report.py','build_referencial_v1_1.py','gate_02c.py','analysis_core.py','tests/test_closing.py',
             P02B,P02BM,'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md','MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md','MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md',
             'decisions/02BM.md',DECISAO_02BM,'DECISIONS.md','CHANGELOG.md','LIMITATIONS.md','README.md']
def evidence_zip(w):
    z=w/'MORSM_AI_ENCERRAMENTO_02B_02BM_EVIDENCIAS.zip';items=[]
    for p in ZIP_INCLUDE:
        if (ROOT/p).exists():items.append((ROOT/p,'projeto/'+p))
    for base,tag in ((ADD02B,'adendo_02B'),(CLOSE,'encerramento_02BM')):
        for p in sorted(base.rglob('*')):
            if p.is_file() and p.suffix!='.zip':items.append((p,f'{tag}/{p.relative_to(base).as_posix()}'))
    for p in sorted(w.iterdir()):
        if p.is_file() and p.suffix!='.zip':items.append((p,'gate/'+p.name))
    for p in sorted((w/'logs').glob('*')) if (w/'logs').exists() else []:items.append((p,'gate/logs/'+p.name))
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for src,arc in items:f.write(src,arc)
    with zipfile.ZipFile(z) as f:
        bad=f.testzip();names=f.namelist()
    if bad or len(names)!=len(items):raise ValueError('ZIP inválido')
    return z,len(names)

REPORT_V11='MORSM_AI_GATE_ENTRADA_02C_v1_1.md'
def report_v11(ck,tests,gpu,w):
    """Gate 1.1.0 report: decisions now registered, checklist, verdict. The 1.0.0 consolidated report stays preserved in runs/encerramento_02B_02BM."""
    blk=ck[ck.bloqueia_02C];L=[];A=L.append;verdict='BLOQUEADO' if len(blk) else 'APTO: autorização registrada; inferências do 02-C liberadas'
    A('# MORSM-AI — Gate de entrada do Passo 02-C (versão 1.1.0)\n')
    A(f'Gerado em {M.utc()} por `gate_02c.py` (`{VERSION}`). Execução em CPU, sem inferência e sem carregar o modelo; a sonda de GPU importa só o `torch` num processo separado. Nenhum relatório ou resultado anterior foi alterado. O gate 1.0.0 e o relatório consolidado ficam preservados em `{OUTREL}/`.\n')
    A('## 1. Decisões humanas registradas\n')
    for p in ('decisions/02BM_encerramento.md','decisions/02BH_procedencia.md','decisions/02B.md'):A(f'- `{p}`: SHA-256 `{h(p) or "ausente"}`')
    A('\nA autorização do 02-C e a aceitação de D44, D46 e D48 vêm do texto do responsável, reproduzido em `decisions/02B.md`. A procedência da revisão cega (C05) é uma **declaração** do responsável, e não uma verificação do software. O script confere só a presença de data, hashes, "autoriz" e "escopo"; o texto humano exige leitura humana.\n')
    A('## 2. Checklist (18 condições)\n');A(md(ck[['id','condicao','estado','bloqueia_02C','evidencia']])+'\n')
    A(f'**Estado do gate: {verdict}.** Condições que impedem o início: {", ".join(f"{r.id} ({r.estado})" for r in blk.itertuples()) or "nenhuma"}.\n')
    A('Próximos passos dentro do escopo autorizado: smoke do tokenizer (não científico), piloto de 48, gate do piloto congelado (`PROTOCOL_02C.md` §9), campanha de 144, avaliação em processo separado, gate final e relatórios. STOP antes do Passo 03.\n')
    A('## 3. Testes\n');A(md(tests)+'\n');A(f'Sonda de GPU (só `torch`): `{json.dumps(gpu,ensure_ascii=False)}`.\n')
    A('## 4. Limitações\n\n- C05 repousa numa declaração de revisor único, sem identificador; a amostra revisada é enriquecida por divergências.\n- C08 (D44): os bytes do `run.py` congelado do 02-B não existem; a ressalva foi aceita pelo responsável. O 02-C arquiva os bytes exatos em `repro/`.\n- C16 confere a presença do fallback no código, sem exercitá-lo.\n')
    (w/REPORT_V11).write_text('\n'.join(L),encoding='utf-8');return verdict
def evidence_zip_v11(w):
    z=w/'MORSM_AI_GATE_ENTRADA_02C_v1_1_EVIDENCIAS.zip';items=[(p,'gate/'+p.relative_to(w).as_posix()) for p in sorted(w.rglob('*')) if p.is_file() and p.suffix!='.zip']
    for p in ['gate_02c.py','closing_02bh.py','step02c.py','step02c_retro.py','PROTOCOL_02C.md','protocol/FROZEN_02C.json','protocol/pytest_02C.log','decisions/02B.md','decisions/02BH_procedencia.md','decisions/02BM_encerramento.md',
              'data/corpus_02C.json','data/corpus_02C_generation.json','data/corpus_02C_evaluation.json']:
        if (ROOT/p).exists():items.append((ROOT/p,'projeto/'+p))
    for p in sorted(CLOSING_BH.rglob('*')):
        if p.is_file():items.append((p,'encerramento_02BH/'+p.relative_to(CLOSING_BH).as_posix()))
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for src,arc in items:f.write(src,arc)
    with zipfile.ZipFile(z) as f:
        if f.testzip() is not None or len(f.namelist())!=len(items):raise ValueError('ZIP inválido')
    return z,len(items)

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument('--workdir',required=True);ap.add_argument('--export',default=None);a=ap.parse_args(argv);sys.stdout.reconfigure(encoding='utf-8')
    w=Path(a.workdir);(w/'logs').mkdir(parents=True,exist_ok=True)
    tests=run_tests(w/'logs');gpu=gpu_probe();corpus=corpus_02c();ck=checklist(tests,gpu,corpus)
    M.write_csv(ck,w/'checklist_gate_02C.csv');M.write_csv(tests,w/'test_summary.csv')
    verdict=report_v11(ck,tests,gpu,w);z,n=evidence_zip_v11(w)
    print(ck[['id','estado','bloqueia_02C']].to_string());print(f'gate: {verdict}; ZIP {n} arquivos; testes: {tests.to_dict("records")}')
    if a.export:
        man=M.export(w,a.export,print);M.atomic_write(Path(a.export)/'EXPORT_MANIFEST_GATE_v1_1.json',json.dumps(dict(version=VERSION,files=man),indent=1))
    return 0 if bool((tests.codigo==0).all()) and not bool(ck.bloqueia_02C.any()) else 1
if __name__=='__main__':sys.exit(main())
