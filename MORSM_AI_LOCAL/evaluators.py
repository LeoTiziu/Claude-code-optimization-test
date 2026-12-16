"""Conservative independent evaluator. Never executes candidate code."""
import ast, math, operator, re, json
from decimal import Decimal, DecimalException
NUM=r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?'
def unwrap(s):
    s=s.strip(); m=re.fullmatch(r'```(?:json|python|py|text|plaintext|markdown|math)?[ \t]*\n([^`]*?)\n?```',s,re.S|re.I)
    return (m.group(1).strip(),True) if m else (s,False)
def numeric(x):
    if type(x) not in (int,float) or abs(x)>1e9 or not math.isfinite(x):raise ValueError('numeric bound')
    return x
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}
FUN={'sum':sum,'len':len,'min':min,'max':max,'sorted':sorted,'abs':abs,'sqrt':math.sqrt}
PATTERNS={ast.dump(ast.parse(e,mode='eval').body):kind for e,kind in [('sorted(xs,key=lambda x:(x,xs.count(x)))','value'),('sorted(xs,key=lambda x:xs.count(x))','count')]}
def walk(n,x=None,extended=False,math_mode=False):
    if isinstance(n,ast.Constant):return numeric(n.value)
    if isinstance(n,ast.Name) and n.id=='xs' and not math_mode:return list(x)
    if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):return numeric((1 if isinstance(n.op,ast.UAdd) else -1)*numeric(walk(n.operand,x,extended,math_mode)))
    if isinstance(n,ast.BinOp):
        a=numeric(walk(n.left,x,extended,math_mode)); b=numeric(walk(n.right,x,extended,math_mode))
        if math_mode and isinstance(n.op,ast.Pow):
            if abs(b)>6 or abs(a)>1e5:raise ValueError('power bound')
            return numeric(a**b)
        if type(n.op) not in OPS:raise NotImplementedError('operator')
        return numeric(OPS[type(n.op)](a,b))
    if extended and not math_mode and ast.dump(n) in PATTERNS:
        return sorted(x,key=(lambda a:(a,x.count(a))) if PATTERNS[ast.dump(n)]=='value' else (lambda a:x.count(a)))
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and len(n.args)==1:
        f=n.func.id
        if f not in FUN or (math_mode and f!='sqrt'):raise NotImplementedError('call')
        a=walk(n.args[0],x,extended,math_mode)
        if n.keywords:
            if not extended or f!='sorted' or len(n.keywords)!=1 or n.keywords[0].arg!='reverse' or not isinstance(n.keywords[0].value,ast.Constant) or type(n.keywords[0].value.value)!=bool:raise NotImplementedError('keyword')
            if type(a)!=list:raise ValueError('list required')
            return sorted(a,reverse=n.keywords[0].value.value)
        if f in ('abs','sqrt'):return numeric(FUN[f](numeric(a)))
        if type(a)!=list:raise ValueError('list required')
        v=FUN[f](a);return v if type(v)==list else numeric(v)
    if extended and not math_mode and isinstance(n,ast.Subscript):
        a=walk(n.value,x,extended)
        if type(a)!=list:raise ValueError('list required')
        def idx(v):
            if v is None:return None
            z=walk(v,x,extended)
            if type(z)!=int or abs(z)>64:raise ValueError('index')
            return z
        if isinstance(n.slice,ast.Slice):return a[slice(idx(n.slice.lower),idx(n.slice.upper),idx(n.slice.step))]
        return a[idx(n.slice)]
    raise NotImplementedError(type(n).__name__)
def supported(n,extended=False,math_mode=False):
    if extended and not math_mode and ast.dump(n) in PATTERNS:return True
    if isinstance(n,ast.Constant):return type(n.value) in (int,float) and abs(n.value)<=1e9
    if isinstance(n,ast.Name):return n.id=='xs' and not math_mode
    if isinstance(n,ast.UnaryOp):return type(n.op) in (ast.UAdd,ast.USub) and supported(n.operand,extended,math_mode)
    if isinstance(n,ast.BinOp):return (type(n.op) in OPS or math_mode and isinstance(n.op,ast.Pow)) and supported(n.left,extended,math_mode) and supported(n.right,extended,math_mode)
    if isinstance(n,ast.Call):
        return isinstance(n.func,ast.Name) and n.func.id in FUN and (not math_mode or n.func.id=='sqrt') and len(n.args)==1 and supported(n.args[0],extended,math_mode) and (not n.keywords or extended and n.func.id=='sorted' and len(n.keywords)==1 and n.keywords[0].arg=='reverse' and isinstance(n.keywords[0].value,ast.Constant) and type(n.keywords[0].value.value)==bool)
    if extended and not math_mode and isinstance(n,ast.Subscript):return supported(n.value,extended) and (all(a is None or supported(a,extended) for a in [n.slice.lower,n.slice.upper,n.slice.step]) if isinstance(n.slice,ast.Slice) else supported(n.slice,extended))
    return False
def math_value(s):
    if len(s)>4096:raise ValueError('length')
    n=ast.parse(s.replace('^','**').replace('−','-'),mode='eval').body
    if len(list(ast.walk(n)))>100 or not supported(n,math_mode=True):raise NotImplementedError('expression')
    return walk(n,math_mode=True)
def eq(v,e):
    if type(e)==list:return type(v)==list and all(type(i)==int for i in v) and v==e
    return type(v) in (int,float) and type(e) in (int,float) and math.isclose(v,e,rel_tol=0,abs_tol=1e-9)
def code_eval(s,tests,extended=False):
    d=dict(syntax_ok=False,structure_ok=False,supported=False,semantic_ok=None,tests_passed=None,tests_total=len(tests),details=[],diagnostic='')
    try:
        if len(s)>8192:raise ValueError('length')
        tr=ast.parse(s);compile(tr,'<candidate>','exec') # compile only
        d['syntax_ok']=True
        if len(list(ast.walk(tr)))>100 or len(tr.body)!=1 or type(tr.body[0])!=ast.FunctionDef:raise ValueError('structure')
        f=tr.body[0];a=f.args
        if f.name!='solve' or f.decorator_list or f.returns or getattr(f,'type_params',[]) or a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or a.defaults or len(a.args)!=1 or a.args[0].arg!='xs' or a.args[0].annotation or len(f.body)!=1 or type(f.body[0])!=ast.Return:raise ValueError('structure')
        d['structure_ok']=True;n=f.body[0].value
        if not supported(n,extended):raise NotImplementedError('unsupported expression')
        d['supported']=True
    except (SyntaxError,ValueError,NotImplementedError,TypeError,RecursionError,OverflowError) as exc:d['diagnostic']=str(exc);return d
    for t in tests:
        r={'input':t['input'],'expected':t['expected']}
        try:
            v=walk(n,t['input'],extended);r.update(actual=v,passed=eq(v,t['expected']))
        except (ArithmeticError,ValueError,TypeError,IndexError,NotImplementedError,RecursionError) as exc:r.update(error=type(exc).__name__,passed=False)
        d['details'].append(r)
    d['tests_passed']=sum(r['passed'] for r in d['details']);d['semantic_ok']=d['tests_passed']==len(tests);return d

def answer(t,s,extended=False):
    f=t.get('evaluator_family') or t['family']; target=t['target'];fmt=False;sem=None
    try:
        if f in ('F04','F06','F12'):
            v=json.loads(s,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)));e=json.loads(target)
            if f=='F04':fmt=type(v)==list and all(type(a)==int for a in v)
            elif f=='F06':fmt=type(v)==dict and set(v)=={'id'} and type(v['id'])==int
            else:fmt=v is None or type(v) in (int,float) and math.isfinite(v)
            sem=bool(fmt and v==e)
        elif f in ('F07','F09'):
            fmt=bool(re.fullmatch(NUM,s));
            if fmt:
                ref=Decimal(target);v=Decimal(s);tol=Decimal('0.000001');sem=ref-tol<=v<=ref+tol
        elif f=='F08':
            fmt=bool(re.fullmatch(r'sqrt\(\s*'+NUM+r'\s*\)',s))
            if fmt:sem=abs(float(s[5:-1])-float(target[5:-1]))<=1e-8
            elif extended or re.fullmatch(NUM,s):sem=math.isclose(math_value(s),math_value(target),rel_tol=0,abs_tol=1e-6)
        elif re.fullmatch(r'[A-Za-z_]+',s):fmt=s.isupper();sem=s.upper()==target
    except (ValueError,TypeError,ArithmeticError,DecimalException,SyntaxError,NotImplementedError,RecursionError):pass
    return fmt,sem

def evaluate(t,response,eos,tests=None,extended=False):
    s,fenced=unwrap(response);eligible=t.get('scope') not in ('ambiguous_reference','acknowledgment_only')
    if tests is not None:
        d=code_eval(s,tests,extended);fmt=d['structure_ok'];sem=d['semantic_ok']
    else:
        fmt,sem=answer(t,s,extended);d={}
    if not eos or t.get('scope')=='ambiguous_reference':sem=None
    normal=bool(eos and eligible and fmt and sem is True)
    return dict(d,semantic_ok=sem,eligible=eligible,format_ok=bool(fmt and not fenced),success=bool(normal and not fenced),normalized_success=normal,removed_fence=fenced,normalized_response=s,review_pending=sem is None)
