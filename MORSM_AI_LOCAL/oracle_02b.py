"""Passo 02-B — oráculos independentes (parecer do Passo 02, pré-condição 4).

Três caminhos que NÃO compartilham código com `evaluators.py`:
  1. `extract(task)`  : recupera os parâmetros da tarefa a partir do TEXTO renderizado do prompt (regex), nunca do `target` armazenado;
  2. `expected(kind,params)` : calcula a resposta correta com `fractions.Fraction`/`decimal` a partir dos parâmetros;
  3. `classify(kind,expected,response,eos)` : reimplementa a especificação de classificação (formato, semântica, normalização) por
     outro código. Divergências entre este classificador e `evaluators.evaluate` são listadas, nunca ocultadas.
Limitação declarada: mesmo autor do avaliador primário; a independência é de código e de caminho de cálculo, não de pessoa. A revisão
humana dos contratos e dos exemplos ND continua pendente. Nenhum código candidato é executado; sem eval/exec/subprocess; sem LLM."""
import json, math, re
from fractions import Fraction
from decimal import Decimal

NUMRE=re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
FENCE=re.compile(r'```(?:json|python|py|text|plaintext|markdown|math)?[ \t]*\n([^`]*?)\n?```',re.S|re.I)
LIST=re.compile(r'\[([^\]]*)\]')
INT=r'-?\d+';DEC=r'-?\d+(?:\.\d+)?'

KINDS={'F01C':'code','F10':'code','X03':'code','F04':'int_array','X02':'int_array','F12':'scalar','X04':'scalar','F07':'number','X01':'number','F08':'sqrt'}
def kind_of(task):return KINDS[task['family']]

def _ints(s):return [int(x) for x in re.findall(INT,s)]
def _fmt(fr):
    """Canonical decimal text of an exact rational whose denominator has only the factors 2 and 5."""
    if fr.denominator==1:return str(fr.numerator)
    d=fr.denominator
    for p in (2,5):
        while d%p==0:d//=p
    if d!=1:raise ValueError('non-terminating decimal')
    return str(Decimal(fr.numerator)/Decimal(fr.denominator))

# ------------------------------------------------------------------ 1. parameter extraction from the RENDERED prompt
PATTERNS={
 'F01C':{'concise':r'Existing SKU: (\S+?)\. New SKU: "(.*?)"\.','detailed':r'contains the SKU (\S+?)\. The proposed new SKU is "(.*?)"\.'},
 'F10':{'concise':r'Tests: (\d+) passed, (\d+) failed\.','detailed':r'with (\d+) passing tests and (\d+) failing tests\.'},
 'F12':{'concise':r'Sensor (\w+) measurement: (.*?)\. Use null','detailed':r'sensor (\w+) is (.*?)\. Represent'},
 'X01':{'concise':r'Count occurrences of "(.)" in "(\w+)"\.','detailed':r'Consider the word "(\w+)"\. Count how many times the letter "(.)" appears'},
 'X03':{'concise':rf'Reading: ({DEC})\. If reading >= ({DEC}),','detailed':rf'reported the reading ({DEC})\. The alert threshold is ({DEC})\.'},
 'X04':{'concise':r'Config: (\{.*?\})\. Value of key "(\w+)"','detailed':r'configuration object is (\{.*?\})\. Return the value stored under the key "(\w+)"'},
}
def extract(task):
    f=task['family'];k=kind_of(task);s=task['text'];st=task['style']
    if f in ('F04','F07','F08','X02'):
        m=LIST.search(s);
        if not m:raise ValueError('no list')
        return dict(xs=_ints(m.group(1)))
    m=re.search(PATTERNS[f][st],s)
    if not m:raise ValueError(f'no match for {f}/{st}')
    g=m.groups()
    if f=='F01C':return dict(existing=g[0],new=g[1])
    if f=='F10':return dict(passed=int(g[0]),failed=int(g[1]))
    if f=='F12':return dict(sensor=g[0],value=None if g[1]=='missing' else Fraction(g[1]))
    if f=='X01':return dict(letter=g[0],word=g[1]) if st=='concise' else dict(word=g[0],letter=g[1])
    if f=='X03':return dict(reading=Fraction(g[0]),threshold=Fraction(g[1]))
    if f=='X04':return dict(cfg=json.loads(g[0]),key=g[1])
    raise ValueError(f)

# ------------------------------------------------------------------ 2. expected answer from the parameters (exact arithmetic)
def expected(task,p):
    f=task['family']
    if f=='F01C':return ('DUPLICADO' if p['new'].strip().upper()==p['existing'] else 'NOVO')
    if f=='F10':return 'FAIL' if p['failed']>0 else 'PASS'
    if f=='F04':return json.dumps(sorted(p['xs']))
    if f=='X02':return json.dumps([x for x in p['xs'] if x%2==0])
    if f=='F07':return _fmt(Fraction(sum(p['xs']),len(p['xs'])))
    if f=='F08':
        xs=p['xs'];n=len(xs);m=Fraction(sum(xs),n);v=sum((Fraction(x)-m)**2 for x in xs)/(n-1);return 'sqrt('+_fmt(v)+')'
    if f=='F12':return 'null' if p['value'] is None else _fmt(p['value'])
    if f=='X01':return str(p['word'].count(p['letter']))
    if f=='X03':return 'ALERTA' if p['reading']>=p['threshold'] else 'NORMAL'
    if f=='X04':
        c=p['cfg'];return 'null' if p['key'] not in c else json.dumps(c[p['key']])
    raise ValueError(f)

def same_answer(a,b,kind):
    """Equality of two canonical answer strings under the family's comparison rule (used to compare declared vs recomputed targets)."""
    if kind=='number':return abs(Fraction(a)-Fraction(b))<=Fraction(1,10**6)
    if kind=='sqrt':return abs(Fraction(a[5:-1])-Fraction(b[5:-1]))<=Fraction(1,10**8)
    if kind=='scalar':return (a=='null')==(b=='null') and (a=='null' or Fraction(a)==Fraction(b))
    if kind=='int_array':return json.loads(a)==json.loads(b)
    return a==b

# ------------------------------------------------------------------ 3. independent classification (specification re-implemented)
def _unwrap(r):
    t=r.strip();m=FENCE.fullmatch(t)
    return (m.group(1).strip(),True) if m else (t,False)
def _bad_const(x):raise ValueError('constant '+x)
def _arith(expr):
    """Restricted arithmetic for F08 equivalent-but-nonconforming forms: + - * / ** (|exponent|<=6) and sqrt(), nothing else."""
    import ast
    if len(expr)>4096:raise ValueError('length')
    tree=ast.parse(expr.replace('^','**').replace('−','-'),mode='eval').body
    if sum(1 for _ in ast.walk(tree))>100:raise ValueError('size')
    def ev(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float) and abs(n.value)<=1e9:return float(n.value)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):return ev(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
        if isinstance(n,ast.BinOp):
            a,b=ev(n.left),ev(n.right)
            if isinstance(n.op,ast.Add):return a+b
            if isinstance(n.op,ast.Sub):return a-b
            if isinstance(n.op,ast.Mult):return a*b
            if isinstance(n.op,ast.Div):return a/b
            if isinstance(n.op,ast.Pow):
                if abs(b)>6 or abs(a)>1e5:raise ValueError('power')
                return a**b
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='sqrt' and len(n.args)==1 and not n.keywords:return math.sqrt(ev(n.args[0]))
        raise ValueError('unsupported')
    v=ev(tree)
    if not math.isfinite(v):raise ValueError('finite')
    return v

def classify(task,expected_answer,response,eos):
    """-> dict(fenced, fmt, sem, success, normalized, outcome). `sem` is None when not determinable (truncated or nonconforming and unparseable)."""
    k=kind_of(task);s,fenced=_unwrap(response);fmt=False;sem=None;exp=expected_answer
    try:
        if k=='code':
            if re.fullmatch(r'[A-Za-z_]+',s):fmt=s==s.upper();sem=s.upper()==exp
        elif k=='int_array':
            v=json.loads(s,parse_constant=_bad_const);fmt=isinstance(v,list) and all(type(i) is int for i in v);sem=bool(fmt and v==json.loads(exp))
        elif k=='scalar':
            v=json.loads(s,parse_constant=_bad_const);fmt=v is None or (type(v) in (int,float) and math.isfinite(v));
            e=json.loads(exp);sem=bool(fmt and v==e and (v is None)==(e is None))
        elif k=='number':
            fmt=NUMRE.fullmatch(s) is not None
            if fmt:sem=abs(Decimal(s)-Decimal(exp))<=Decimal('0.000001')
        elif k=='sqrt':
            m=re.fullmatch(r'sqrt\(\s*('+NUMRE.pattern+r')\s*\)',s);fmt=m is not None
            if fmt:sem=abs(Decimal(m.group(1))-Decimal(exp[5:-1]))<=Decimal('0.00000001')
            else:
                try:sem=abs(_arith(s)-math.sqrt(float(Fraction(exp[5:-1]))))<=1e-6
                except (ValueError,SyntaxError,ZeroDivisionError,OverflowError,RecursionError,TypeError):sem=None
    except (ValueError,TypeError,ArithmeticError,RecursionError,SyntaxError):pass   # JSONDecodeError and decimal.InvalidOperation are subclasses
    if not eos:sem=None
    eligible=task.get('scope') not in ('ambiguous_reference','acknowledgment_only')
    normalized=bool(eos and eligible and fmt and sem is True)
    success=bool(normalized and not fenced)
    if not eligible:out='nao_elegivel'
    elif success:out='sucesso_estrito'
    elif normalized:out='sucesso_apenas_normalizado'
    elif sem is True:out='semantica_correta_sem_sucesso'
    elif sem is False:out='semantica_incorreta'
    else:out='ND_truncamento' if not eos else 'ND_formato_nao_conforme'
    return dict(fenced=fenced,fmt=bool(fmt),sem=sem,success=success,normalized=normalized,outcome=out)
