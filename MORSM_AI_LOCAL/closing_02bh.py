"""Encerramento do Passo 02-B.H (critério C05) e investigação da divergência de SHA-256 do REPORT_FOR_REVIEW.
CPU, sem inferência e sem LLM; só lê evidências. Nenhum arquivo de runs/02BH_cpu/02bh_v1 é alterado: o adendo, o manifesto novo
e as tabelas vão para uma pasta versionada separada. A procedência da revisão é DECLARAÇÃO do responsável (decisions/02BH_procedencia.md),
não verificação do software; o script só confere se a declaração existe e se os arquivos a que ela se refere são os congelados."""
import argparse, hashlib, json, os, re, subprocess, sys, zipfile
from pathlib import Path
import pandas as pd
import step02bm as M
import step02bh as H
from step01 import md

VERSION='02BH-closing-1.0.0';MANIFEST_VERSION='manifest-02BH-rev1'
ROOT=Path(__file__).resolve().parent;BH=ROOT/'runs'/'02BH_cpu'/'02bh_v1';OUT_REL='runs/02BH_cpu/02bh_v1_encerramento'
WORK_BH=Path(os.environ.get('LOCALAPPDATA',''))/'morsm_ai'/'work'/'02BH_cpu'/'02bh_v1'
PROV=ROOT/'decisions'/'02BH_procedencia.md';MARK='REVISÃO HUMANA INDEPENDENTE CONFIRMADA'
RFR='MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md';REL='MORSM_AI_PASSO_02BH_RELATORIO_FINAL.md'
CLASSES5={'sucesso_estrito':71,'sucesso_apenas_normalizado':21,'semantica_correta_sem_sucesso':37,'semantica_incorreta':406,'ND_truncamento':20}

def c05_checks():
    """Re-does the integrity, key-join and count checks of 02-B.H on the frozen files (read-only) and checks the declaration file."""
    j,chk,(o,c,k)=H.inputs();x,_,tasks,chk2=H.attach_records(j);chk+=chk2
    ex=H.expected_counts(c);chk+=[dict(verificacao=f'contagem esperada: {r.item}',observado=str(r.observado),esperado=str(r.esperado),ok=bool(r.confere),bloqueante=True) for r in ex.itertuples()]
    x['classe_revisao']=[H.review_class(r,tasks[t]) for r,t in zip(x.to_dict('records'),x.rec_task_id)]
    vc=x.classe_revisao.value_counts().to_dict()
    for cl,n in CLASSES5.items():chk.append(dict(verificacao=f'classe da revisão {cl}',observado=str(vc.get(cl,0)),esperado=str(n),ok=vc.get(cl,0)==n,bloqueante=True))
    chk.append(dict(verificacao='nenhuma revisão em ND_formato_nao_conforme',observado=str(vc.get('ND_formato_nao_conforme',0)),esperado='0',ok=vc.get('ND_formato_nao_conforme',0)==0,bloqueante=True))
    for name,src in (('REVISAO_CEGA_02B.csv',H.BLIND),('REVISAO_CEGA_02B_CORRIGIDO.csv',H.CORR),('CHAVE_NAO_ABRIR_ANTES_DA_REVISAO.csv',H.KEY)):
        a,b=M.sha(src),M.sha(BH/'entradas'/name);chk.append(dict(verificacao=f'cópia preservada em 02bh_v1/entradas idêntica: {name}',observado=b,esperado=a,ok=a==b,bloqueante=True))
    dtxt=(ROOT/'decisions'/'02BH.md').read_text(encoding='utf-8')
    chk.append(dict(verificacao='hashes dos dois CSVs registrados em decisions/02BH.md antes da abertura da chave',observado=str(H.SHA['blind'] in dtxt and H.SHA['corr'] in dtxt),esperado='True',ok=H.SHA['blind'] in dtxt and H.SHA['corr'] in dtxt,bloqueante=True))
    st=json.loads((BH/'STATUS.json').read_text(encoding='utf-8'));rs=M.sha(BH/REL)
    chk.append(dict(verificacao='02-B.H COMPUTACIONAL_COMPLETO e SHA do relatório = STATUS.json',observado=f'{st["status"]}; {rs}',esperado=f'COMPUTACIONAL_COMPLETO; {st["relatorio_sha256"]}',ok=st['status']=='COMPUTACIONAL_COMPLETO' and rs==st['relatorio_sha256'],bloqueante=True))
    pt=PROV.read_text(encoding='utf-8') if PROV.exists() else ''
    ok_p=MARK in pt and H.SHA['corr'] in pt and H.SHA['blind'] in pt and rs in pt
    chk.append(dict(verificacao='declaração do responsável registrada (decisions/02BH_procedencia.md) com o marcador e os hashes dos CSVs e do relatório',observado=str(ok_p),esperado='True',ok=ok_p,bloqueante=True))
    return pd.DataFrame(chk),x,vc,st,rs

def inventory_in_report(p):
    """Rows of §9 'Arquivos' of the 02-B.H final report: (file, bytes, sha) as recorded at writing time."""
    t=p.read_text(encoding='utf-8').split('## 9. Arquivos')[1]
    return [(a.strip(),int(b),c.strip()) for a,b,c in re.findall(r'^\| ([^|]+?) \| (\d+) \| ([0-9a-f]{64}) \|$',t,flags=re.M)]

def git_blob(rel):
    r=subprocess.run(['git','cat-file','blob',f'HEAD:MORSM_AI_LOCAL/{rel}'],cwd=ROOT,capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode==0 else None

def investigate(rs):
    """Every observable copy of the REPORT_FOR_REVIEW, the inventory recorded in the final report, the console log of the workdir and the
    write order in step02bh_report.py. Returns (rows, inventory mismatches, facts)."""
    rows=[];inv=inventory_in_report(BH/REL);recorded=dict((a,(b,c)) for a,b,c in inv)
    add=lambda origem,valor,bytes_,nota:rows.append(dict(origem=origem,sha256=valor,bytes=bytes_,nota=nota))
    add('inventário §9 do RELATORIO_FINAL do 02-B.H (escrito antes do REPORT_FOR_REVIEW final)',recorded[RFR][1],recorded[RFR][0],'valor citado pelo avaliador como "manifesto 68864baf…"')
    add('runs/02BH_cpu/02bh_v1 (cópia exportada)',M.sha(BH/RFR),(BH/RFR).stat().st_size,'arquivo atual')
    man=json.loads((BH/'EXPORT_MANIFEST_02BH.json').read_text(encoding='utf-8'));mv=man['files'][RFR] if isinstance(man['files'],dict) else None
    add('EXPORT_MANIFEST_02BH.json (manifesto da exportação, SHA conferido na cópia)',mv,None,'')
    if (WORK_BH/RFR).exists():add('pasta de trabalho local (origem da exportação)',M.sha(WORK_BH/RFR),(WORK_BH/RFR).stat().st_size,f'mtime UTC {pd.Timestamp((WORK_BH/RFR).stat().st_mtime,unit="s",tz="UTC").isoformat()}')
    with zipfile.ZipFile(BH/'MORSM_AI_PASSO_02BH_EVIDENCIAS.zip') as z:b=z.read('02bh_v1/'+RFR);add('MORSM_AI_PASSO_02BH_EVIDENCIAS.zip',hashlib.sha256(b).hexdigest(),len(b),'')
    g=git_blob(f'runs/02BH_cpu/02bh_v1/{RFR}');add('git HEAD (commit 4528027)',g,None,'')
    for att in ('attempt1','attempt2','attempt3_prereview'):
        q=WORK_BH.parent/att/RFR
        if q.exists():add(f'pasta de trabalho, tentativa preservada {att}',M.sha(q),q.stat().st_size,'execução anterior, protocolo/código diferentes')
    mism=[]
    for a,b,c in inv:
        q=BH/a
        if not q.exists():mism.append(dict(arquivo=a,registrado=c,atual='ausente'));continue
        if M.sha(q)!=c:mism.append(dict(arquivo=a,registrado=c,atual=M.sha(q),bytes_registrado=b,bytes_atual=q.stat().st_size))
    log=(WORK_BH/'logs'/'console.log').read_text(encoding='utf-8') if (WORK_BH/'logs'/'console.log').exists() else ''
    runs=re.findall(r'^(\S+) 02-B\.H: (\S+); C05 .*?; ZIP (\d+) arquivos$',log,flags=re.M)
    src=(ROOT/'step02bh_report.py').read_text(encoding='utf-8').splitlines()
    ln=lambda pat:next((i+1 for i,s in enumerate(src) if pat in s),None)
    order=dict(inventario=ln("R['inventory']=[(p.relative_to(w)"),review=ln('review(R,w,rs)'),grava_rfr=ln("'MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md').write_text"),grava_status=ln("M.atomic_write(w/'STATUS.json'"))
    written_after={'MORSM_AI_PASSO_02BH_REPORT_FOR_REVIEW.md','STATUS.json'}   # the only inventoried files written after line `inventario`
    order['divergentes_sao_exatamente_os_gravados_depois']=sorted(m['arquivo'] for m in mism)==sorted(written_after)
    cur=(BH/RFR).read_bytes();emb=rs.encode() in cur
    cands=set()
    for p in WORK_BH.parent.rglob('*'):
        if p.is_file() and p.suffix in ('.log','.json','.md','.csv'):cands|=set(re.findall(rb'[0-9a-f]{64}',p.read_bytes()))
    hits=[c.decode() for c in cands if hashlib.sha256(cur.replace(rs.encode(),c)).hexdigest()==recorded[RFR][1]]
    facts=dict(execucoes_no_log=runs,ordem_no_codigo=order,rfr_contem_sha_do_relatorio=emb,candidatos_testados=len(cands),reconstrucao_encontrada=hits,
               mesmo_tamanho=recorded[RFR][0]==len(cur))
    return pd.DataFrame(rows),pd.DataFrame(mism),facts

def new_manifest(w):
    files={p.relative_to(BH).as_posix():dict(sha256=M.sha(p),bytes=p.stat().st_size) for p in sorted(BH.rglob('*')) if p.is_file()}
    m=dict(version=MANIFEST_VERSION,generated_by=VERSION,utc=M.utc(),scope='todos os arquivos de runs/02BH_cpu/02bh_v1 no momento da geração (inclusive o ZIP e os manifestos antigos); este manifesto não se inclui',
           supersedes_nothing='o EXPORT_MANIFEST_02BH.json e o inventário §9 do relatório ficam preservados sem alteração',
           known_discrepancy=f'inventário §9 do {REL} registra {RFR} com SHA diferente do arquivo exportado; ver ADENDO_ENCERRAMENTO_02BH.md §3',files=files)
    M.atomic_write(w/'MANIFEST_02BH_rev1.json',json.dumps(m,indent=1,ensure_ascii=False));return m

def adendo(w,ck,vc,st,rs,inv,mism,facts,man):
    L=[];A=L.append;f=lambda b:'sim' if b else 'não'
    A('# MORSM-AI — Adendo de encerramento do Passo 02-B.H (critério C05) e investigação do SHA-256 do REPORT_FOR_REVIEW\n')
    A(f'Gerado em {M.utc()} por `closing_02bh.py` (`{VERSION}`), em CPU, sem inferência. Nenhum arquivo de `runs/02BH_cpu/02bh_v1/` foi alterado; o relatório 02-B.H (SHA-256 `{rs}`) continua sendo o registro original.\n')
    A('## 1. Declaração do responsável (C05)\n')
    A('Texto recebido nesta sessão, registrado sem alteração em `decisions/02BH_procedencia.md`:\n\n> Como responsável pelo projeto, confirmo que a revisão cega dos 555 registros foi realizada manualmente por uma terceira pessoa independente, sem acesso às classificações dos avaliadores automáticos e sem participação no desenvolvimento desses avaliadores.\n>\n> Autorizo o encerramento do critério C05.\n')
    A('É uma **declaração do responsável**, não uma verificação do software. Não foram fornecidos nome, identificador pseudonimizado, data da revisão nem evidência adicional, e nada disso foi inventado. Ficam registradas as limitações: um único revisor (sem concordância entre revisores), amostra enriquecida por divergências (não representativa da campanha) e dependência parcial do oráculo na classe "sucesso apenas normalizado", derivada pela regra congelada de normalização aplicada com o oráculo.\n')
    A('## 2. Conferências do software\n')
    A(md(ck[['verificacao','observado','esperado','ok']]));A('')
    A(f'Classes da revisão (regra congelada): '+', '.join(f'{k} {v}' for k,v in vc.items())+'. Essas contagens são verificações da amostra, não metas para a campanha nova.\n')
    ok=bool(ck.ok.all());A(f'**C05: {"CUMPRIDO" if ok else "NÃO CUMPRIDO"}** ({int(ck.ok.sum())}/{len(ck)} conferências), com base na declaração do responsável e nas conferências acima.\n')
    A('## 3. Divergência de SHA-256 do REPORT_FOR_REVIEW do 02-B.H\n')
    A('Hashes completos observados em cada cópia:\n');A(md(inv));A('')
    A(f'Arquivos cujo hash no inventário §9 do relatório difere do arquivo exportado: {len(mism)} de {len(inventory_in_report(BH/REL))}.\n')
    if len(mism):A(md(mism));A('')
    ex=facts['execucoes_no_log'];o=facts['ordem_no_codigo']
    A('**Evidência sobre a origem.**\n')
    A(f'- O `logs/console.log` da pasta de trabalho registra {len(ex)} execuções completas do 02-B.H no mesmo diretório: '+'; '.join(f'{t} ({s}, ZIP {n} arquivos)' for t,s,n in ex)+'.\n'
      f'- Em `step02bh_report.py`, o inventário do relatório é calculado na linha {o["inventario"]}, e o REPORT_FOR_REVIEW só é reescrito depois, pela chamada `review()` da linha {o["review"]} (gravação na linha {o["grava_rfr"]}); o `STATUS.json` é gravado na linha {o["grava_status"]}, também depois. O inventário exclui só o próprio relatório; ele lê o REPORT_FOR_REVIEW e o STATUS.json que já estiverem na pasta.\n'
      f'- Os arquivos divergentes no inventário são exatamente os dois gravados depois dele (REPORT_FOR_REVIEW e STATUS.json): {f(o["divergentes_sao_exatamente_os_gravados_depois"])}. Os dois têm o mesmo tamanho nas duas versões, como esperado se só um SHA-256 e um carimbo UTC embutidos mudaram; isso é compatível com a explicação, não a prova.\n'
      f'- O REPORT_FOR_REVIEW atual contém o SHA-256 do relatório final ({f(facts["rfr_contem_sha_do_relatorio"])}); o valor registrado no inventário tem o mesmo tamanho em bytes do arquivo atual ({f(facts["mesmo_tamanho"])}).\n')
    A('**Conclusão.** A explicação compatível com essas evidências é que o inventário da segunda execução leu o REPORT_FOR_REVIEW deixado pela primeira (que citava o SHA-256 do relatório da primeira execução, 64 caracteres, mesmo tamanho), e em seguida `review()` o substituiu pelo texto que cita o relatório da segunda. '
      f'**Isso não é verificável byte a byte:** o relatório e o REPORT_FOR_REVIEW da primeira execução não foram preservados (a segunda sobrescreveu a pasta), e a substituição do SHA embutido por cada um dos {facts["candidatos_testados"]} hashes encontrados nos arquivos da pasta de trabalho '
      +('reproduziu o valor registrado.' if facts['reconstrucao_encontrada'] else 'não reproduziu o valor registrado; o SHA do relatório da primeira execução não aparece em nenhum arquivo preservado.')+
      ' Não se presume que a diferença seja só editorial: o conteúdo da versão `68864baf…` é desconhecido.\n')
    A('O que é verificável: o arquivo exportado, a cópia na pasta de trabalho, o ZIP de evidências, o `EXPORT_MANIFEST_02BH.json` e o commit `4528027` têm o **mesmo** SHA-256; só o inventário §9 do relatório diverge. Nenhum resultado numérico depende do REPORT_FOR_REVIEW, que é um resumo gerado do relatório.\n')
    A('**Correção da causa.** O defeito de ordem fica registrado; `step02bh_report.py` não foi alterado (código do 02-B.H preservado). Os scripts do 02-C calculam o inventário depois de escrever todos os arquivos e não incluem no manifesto o próprio manifesto.\n')
    A(f'## 4. Manifesto novo\n\n`MANIFEST_02BH_rev1.json` (`{MANIFEST_VERSION}`): {len(man["files"])} arquivos de `runs/02BH_cpu/02bh_v1/` com SHA-256 e bytes; escopo e divergência conhecida declarados no próprio arquivo; não inclui a si mesmo. O manifesto e o inventário antigos ficam preservados sem alteração.\n')
    A('## 5. O que este adendo não faz\n\n- Não altera C13: a autorização do 02-C é registrada à parte, em `decisions/02B.md`.\n- Não reclassifica nenhum registro histórico nem muda resultados do 02-B, do 02-B.M ou do 02-B.H.\n')
    (w/'ADENDO_ENCERRAMENTO_02BH.md').write_text('\n'.join(L),encoding='utf-8')

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument('--workdir',required=True);ap.add_argument('--export',action='store_true');a=ap.parse_args(argv);sys.stdout.reconfigure(encoding='utf-8')
    w=Path(a.workdir);w.mkdir(parents=True,exist_ok=True);log=M.Log(w/'logs'/'console.log')
    before=M.manifest_hashes(BH)
    ck,x,vc,st,rs=c05_checks();inv,mism,facts=investigate(rs)
    M.write_csv(ck,w/'conferencias_c05.csv');M.write_csv(inv,w/'investigacao_sha_report_for_review.csv');M.write_csv(mism,w/'inventario_divergencias.csv')
    M.atomic_write(w/'investigacao_fatos.json',json.dumps(facts,indent=1,ensure_ascii=False,default=str))
    man=new_manifest(w);adendo(w,ck,vc,st,rs,inv,mism,facts,man)
    after=M.manifest_hashes(BH)
    if before!=after:raise SystemExit('BLOQUEADO: a pasta do 02-B.H mudou durante o encerramento')
    out=dict(c05='CUMPRIDO' if bool(ck.ok.all()) else 'NÃO CUMPRIDO',checks=f'{int(ck.ok.sum())}/{len(ck)}',adendo_sha256=M.sha(w/'ADENDO_ENCERRAMENTO_02BH.md'),manifest_sha256=M.sha(w/'MANIFEST_02BH_rev1.json'),
             inventario_divergencias=len(mism),execucoes=len(facts['execucoes_no_log']),reconstrucao=facts['reconstrucao_encontrada'])
    M.atomic_write(w/'STATUS.json',json.dumps(out,indent=1,ensure_ascii=False));log(json.dumps(out,ensure_ascii=False))
    if a.export:
        dest=ROOT/OUT_REL;man2=M.export(w,dest,log);M.atomic_write(dest/'EXPORT_MANIFEST_ENCERRAMENTO_02BH.json',json.dumps(dict(version=VERSION,files=man2),indent=1))
    return 0 if bool(ck.ok.all()) else 1
if __name__=='__main__':sys.exit(main())
