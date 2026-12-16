"""Passo 02-B — gera, de forma determinística, os blocos ADITIVOS pedidos pelo parecer do Passo 02 (pré-condições 3, 6 e 7).
Preserva `plan_02B.json` e `corpus_02B.json` (nunca os lê para escrever). Saídas (congeladas pelo hash do protocolo):
  data/corpus_02B_x.json : 36 instâncias novas das 6 famílias de desenvolvimento + 24 instâncias de 4 famílias EXTERNAS (teste), 4 textos cada;
  data/plan_02B_x.json   : execuções dos blocos `ext` (dev novo), `test` (famílias externas) e `cap` (teto 48 e 192 pareados por semente).
O alvo de cada tarefa é recalculado pelo oráculo independente a partir do TEXTO renderizado (`oracle_02b.extract` → `expected`).
Uso: python build_02b_x.py   (idempotente; recusa sobrescrever arquivos diferentes dos congelados)."""
import hashlib, json, sys
from pathlib import Path
import oracle_02b as O
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'data'
SEED_TAG='02Bx'
def seed(s):return int(hashlib.sha256(s.encode()).hexdigest()[:8],16)
def L(xs):return '['+', '.join(map(str,xs))+']'
FMT={'F01C':'one uppercase status code','F04':'a JSON array of integers','F07':'one numeric value','F08':'one expression of the form sqrt(number), with the sample variance inside',
     'F10':'one uppercase status code','F12':'one JSON scalar (number or null), not an object','X01':'one numeric value','X02':'a JSON array of integers',
     'X03':'one uppercase status code','X04':'one JSON scalar (number or null), not an object'}
def tail(fam,contract):
    f=FMT[fam]
    return f'\nReturn only {f}. No Markdown fences. No explanation.' if contract=='plain' else f'\nOUTPUT CONTRACT:\nFormat: {f}.\nMarkdown fences: none.\nExplanation: none.'
# (concise body, detailed body) per family, from the instance parameters (wording follows corpus_02B.json)
def bodies(fam,p):
    if fam=='F01C':
        e,n=p
        return (f'Existing SKU: {e}. New SKU: "{n}". Trim and uppercase the new SKU. If equal to existing SKU, return DUPLICADO; otherwise NOVO.',
                f'The registry contains the SKU {e}. The proposed new SKU is "{n}". Remove whitespace from both ends and convert the proposed SKU to uppercase. Compare the normalized value with the existing SKU. Return DUPLICADO if they match; return NOVO if they do not.')
    if fam=='F04':return (f'Sort {L(p)} in ascending order. Preserve duplicates.',f'Consider the integer array {L(p)}. Arrange all its elements from smallest to largest, preserving duplicate elements.')
    if fam=='F07':return (f'Compute the arithmetic mean of {L(p)}.',f'Consider the observations {L(p)}. Calculate their arithmetic mean, using all observations.')
    if fam=='F08':return (f'Compute sample standard deviation of {L(p)} using denominator n-1.',f'Consider the sample consisting of observations {L(p)}. Calculate the sample standard deviation using denominator n-1.')
    if fam=='F10':
        a,b=p
        return (f'Tests: {a} passed, {b} failed. Return FAIL if any failed; otherwise PASS.',f'A test execution finished with {a} passing tests and {b} failing tests. Determine the status: use FAIL if at least one test failed, and PASS otherwise.')
    if fam=='F12':
        s,v=p;m='missing' if v is None else v
        return (f'Sensor {s} measurement: {m}. Use null if missing, otherwise its measured value.',f'The measurement reported by sensor {s} is {m}. Represent missing measurements by null and available measurements by their measured numeric value.')
    if fam=='X01':
        c,w=p;return (f'Count occurrences of "{c}" in "{w}".',f'Consider the word "{w}". Count how many times the letter "{c}" appears in it, including every occurrence.')
    if fam=='X02':return (f'Keep the even numbers of {L(p)}, in the original order.',f'Consider the integer array {L(p)}. Return only the elements that are even, preserving their original order and duplicates.')
    if fam=='X03':
        x,t=p;return (f'Reading: {x}. If reading >= {t}, return ALERTA; otherwise NORMAL.',f'A sensor reported the reading {x}. The alert threshold is {t}. Return ALERTA if the reading is greater than or equal to the threshold; return NORMAL otherwise.')
    if fam=='X04':
        c,k=p;j=json.dumps(c);return (f'Config: {j}. Value of key "{k}"? Use null if absent.',f'The configuration object is {j}. Return the value stored under the key "{k}", or null if the key does not exist.')
    raise ValueError(fam)

# Hand-chosen parameters (edge cases on purpose: ties at the threshold, zero as a value, empty result, duplicates, negatives, inner spaces).
DEV={'F01C':[('B12',' b12 '),('Q9X',' q9y'),('M40','  M40'),('T3A','t3 a'),('K77',' k78 '),('D05',' D05 ')],
     'F04':[[7,-3,7,0],[12,4,9,4,1],[-5,-9,-1],[3,3,3,2],[10,0,-10,5],[6,2,8,2,6,1]],
     'F07':[[4,8,12,16],[1,2,3,4],[5,7,9,11,13],[2,3],[-6,0,6,12],[1,1,1,5]],
     'F08':[[2,6],[1,2,3,4,5],[4,4,10],[1,7,4],[3,5],[1,3,5,7,9]],
     'F10':[(12,0),(3,1),(0,5),(9,0),(2,2),(20,1)],
     'F12':[('S4',None),('S5','12'),('S6','3.5'),('S7','0'),('S8',None),('S9','-4')]}
EXT={'X01':[('a','banana'),('s','mississippi'),('e','level'),('t','attention'),('z','coding'),('o','bookkeeper')],
     'X02':[[3,8,5,10,2],[7,9,11],[0,-4,5,6,-3],[2,2,3,4],[15,22,8,1],[-2,-1,0,1,2]],
     'X03':[('38.5','38.0'),('37.2','38.0'),('38.0','38.0'),('99.9','100'),('-3.5','-3.0'),('12.0','11.5')],
     'X04':[({'a':3,'b':9},'b'),({'x':1,'y':2},'z'),({'rate':2.5,'n':4},'rate'),({'p':0,'q':8},'p'),({'id':17},'name'),({'u':-1,'v':6,'w':9},'w')]}

EVAL_FAMILY={'X01':'F07','X02':'F04','X03':'F01C','X04':'F12'}   # external families reuse the frozen evaluator of the output type; the TASK CONTENT is new
def jsonable(p):
    from fractions import Fraction
    if isinstance(p,Fraction):return str(p)
    if isinstance(p,dict):return {k:jsonable(v) for k,v in p.items()}
    if isinstance(p,(list,tuple)):return [jsonable(v) for v in p]
    return p
def build_corpus():
    out=[]
    for groups,phase,origin,start in ((DEV,'ext','extension_dev',4),(EXT,'test','external_test',1)):
        for fam,items in groups.items():
            for j,p in enumerate(items):
                inst=f'{fam}_{start+j}'
                for style in ('concise','detailed'):
                    body=bodies(fam,p)[0 if style=='concise' else 1]
                    for contract in ('plain','structured'):
                        t=dict(id=f'{inst}_{style}_{contract}',family=fam,evaluator_family=EVAL_FAMILY.get(fam,fam),instance=inst,phase=phase,style=style,contract=contract,target='',format=FMT[fam],text=body+tail(fam,contract),origin=origin,split='dev' if phase=='ext' else 'test')
                        pr=O.extract(t);t['target']=O.expected(t,pr);t['params']=jsonable(pr);out.append(t)
    return out
def build_plan(corpus):
    pres=json.loads((DATA/'plan_02B.json').read_text(encoding='utf-8'));rows=[];first={}
    for t in corpus:first.setdefault(t['family'],t['instance'])
    for t in corpus:
        for T in (0.3,0.9):
            for rep in range(5):
                rid=f"{t['id']}_T{T}_R{rep}"
                rows.append(dict(run_id=rid,task_id=t['id'],family=t['family'],style=t['style'],phase=t['phase'],rep=rep,seed=seed(SEED_TAG+rid),cap=96,pilot=bool(t['instance']==first[t['family']] and rep==0),instance=t['instance'],contract=t['contract'],temperature=T,top_p=1.0,top_k=0,block='dev_new' if t['phase']=='ext' else 'ext_test'))
    # cap block: same task, T, rep and SEED as the preserved main run; only max_new_tokens differs (48 and 192; 96 is the preserved main run)
    firstorig={}
    for r in pres:
        if r['phase']=='main':firstorig.setdefault(r['family'],r['instance'])
    for r in pres:
        if r['phase']!='main':continue
        for cap in (48,192):
            rows.append(dict(run_id=f"{r['run_id']}_cap{cap}",task_id=r['task_id'],family=r['family'],style=r['style'],phase='cap',rep=r['rep'],seed=r['seed'],cap=cap,pilot=bool(r['instance']==firstorig[r['family']] and r['rep']==0 and r['temperature']==0.9),instance=r['instance'],contract=r['contract'],temperature=r['temperature'],top_p=1.0,top_k=0,block='cap',cap_ref_run_id=r['run_id']))
    return rows
def main():
    corpus=build_corpus();plan=build_plan(corpus)
    for name,obj in (('corpus_02B_x',corpus),('plan_02B_x',plan)):
        p=DATA/(name+'.json');txt=json.dumps(obj,ensure_ascii=False,indent=1)
        if p.exists() and p.read_text(encoding='utf-8')!=txt:sys.exit(f'{p} exists and differs: frozen data must not change (new protocol version required)')
        p.write_text(txt,encoding='utf-8');print(p.name,len(obj),hashlib.sha256(txt.encode()).hexdigest()[:16])
if __name__=='__main__':main()
