"""Testes do Passo 02-B.H (fixtures sintéticas; nenhuma entra nas tabelas científicas)."""
import sys, math
from pathlib import Path
import numpy as np, pandas as pd, pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import step02bh as H

F08={'family':'F08','style':'concise','contract':'plain','phase':'main','text':'Compute the sample standard deviation of [3, 5, 7] with denominator n-1. Return only sqrt(V).','target':'sqrt(4)'}
CODE={'family':'F01C','style':'concise','contract':'plain','phase':'main','text':'Existing SKU: AB1. New SKU: "ab1".','target':'DUPLICADO'}
def row(sem,fmt,eos='True',out='x'):return dict(semantica=sem,formato_conforme=fmt,terminou_com_EOS=eos,saida_original=out)

def test_review_class_mapping():
    assert H.review_class(row('ND','ND','False'),F08)=='ND_truncamento'
    assert H.review_class(row('ND','ND','True'),F08)=='ND_formato_nao_conforme'
    assert H.review_class(row('incorreta','sim'),F08)=='semantica_incorreta'
    assert H.review_class(row('correta','sim','True','sqrt(4)'),F08)=='sucesso_estrito'
    assert H.review_class(row('correta','não','True','```\nsqrt(4)\n```'),F08)=='sucesso_apenas_normalizado'   # integral fence: frozen rule
    assert H.review_class(row('correta','não','True','sqrt(8/2)'),F08)=='semantica_correta_sem_sucesso'      # equivalent expression: NOT promoted
    assert H.review_class(row('correta','não','True','```\nduplicado\n```'),CODE)=='semantica_correta_sem_sucesso'

def test_metrics_against_sklearn():
    from sklearn.metrics import cohen_kappa_score,f1_score,precision_score,recall_score
    rng=np.random.default_rng(3);a=rng.integers(0,3,200);b=np.where(rng.random(200)<.7,a,rng.integers(0,3,200))
    assert abs(H.kappa(a,b,[0,1,2])-cohen_kappa_score(a,b,labels=[0,1,2]))<1e-12
    r,p=a==1,b==1;m=H.binm(r,p)
    assert abs(m['precisao']-precision_score(r,p))<1e-12 and abs(m['recall']-recall_score(r,p))<1e-12 and abs(m['F1']-f1_score(r,p))<1e-12
    assert m['TP']+m['FP']+m['FN']+m['TN']==200 and math.isnan(H.binm([False],[False])['precisao'])

def test_mcnemar_counts():
    cls=['sucesso_estrito','semantica_incorreta','semantica_incorreta','sucesso_estrito']
    x=pd.DataFrame(dict(classe_revisao=cls,avaliador_primario=['sucesso_estrito','sucesso_estrito','semantica_incorreta','semantica_incorreta'],oraculo=cls))
    r={d['analise']:d for d in H.mcnemar(x)}['sucesso_estrito']
    assert r['primario_certo_oraculo_errado']==0 and r['primario_errado_oraculo_certo']==2 and r['aplicavel'] and abs(r['p_exato']-0.5)<1e-12

@pytest.mark.parametrize('out,cat',[
    ('sqrt(4)','correta e conforme'),
    ('sqrt(8/2)','expressão matematicamente equivalente'),
    ('sqrt((3-5)^2 + (5-5)^2 + (7-5)^2) / 2','denominador fora da raiz'),
    ('sqrt((3-5)^2 + (5-5)^2 + (7-5)^2 / 2)','erro de precedência (divisão só do último termo)'),
    ('sqrt(((3-4)^2 + (5-4)^2 + (7-4)^2) / 2)','erro de cálculo da média'),
    ('sqrt(((3-5)^2 + (3-7)^2 + (5-7)^2) / 2)','desvios incorretos (termos ausentes ou entre pares)'),
    ('sqrt(((3-5)^2 + (5-5)^2 + (7-5)^2) / 3)','erro de cálculo da variância (divisor)'),
    ('sqrt(2.6667)','erro de cálculo da variância (aritmético)'),
    ('\\(\\sqrt{4}\\)','representação em LaTeX (fora do subconjunto analisável)'),
    ('log(4) + 1','expressão fora do subconjunto analisável (texto, funções, domínio inválido)'),
])
def test_f08_categories(out,cat):
    assert H.f08_analyse(F08,out,True)['categoria']==cat
def test_f08_truncation_and_population_divisor():
    assert H.f08_analyse(F08,'sqrt(4)',False)['categoria']=='truncamento'
    a=H.f08_analyse(F08,'sqrt(2.6666666666666665)',True);assert a['N_tipo']=='populacional (SS/n)' and a['categoria']=='erro de cálculo da variância (divisor)'
F08_N2={'family':'F08','style':'concise','contract':'plain','phase':'main','text':'Compute the sample standard deviation of [2, 8] with denominator n-1. Return only sqrt(V).','target':'sqrt(18)'}
@pytest.mark.parametrize('out',['sqrt((8-2)^2 / 2)','sqrt((2-5)^2 + (8-5)^2)','sqrt(36/2)'])
def test_f08_valid_alternative_forms_n2_not_flagged(out):
    a=H.f08_analyse(F08_N2,out,True)
    assert a['valor_correto'] and not a['erro_estrutural'] and a['valor_vs_procedimento']=='' and a['categoria']=='expressão matematicamente equivalente'
def test_f08_raw_squares_and_wrong_precomputed():
    assert H.f08_analyse(F08_N2,'sqrt((2^2 + 8^2) / (2 - 1))',True)['categoria']=='desvios incorretos (termos ausentes ou entre pares)'
    assert H.f08_analyse(F08_N2,'sqrt(24/3)',True)['categoria']=='erro de cálculo da variância (divisor)'          # visible divisor 3 ≠ n − 1 = 1
    assert H.f08_analyse(F08_N2,'sqrt(20/1)',True)['categoria']=='erro de cálculo da variância (soma já calculada errada, divisor correto)'
    a=H.f08_analyse(F08,'sqrt((3-5)^2 + (5-5)^2 + (7-5)^2) / 2 - 1',True);assert a['denominador_fora'] and a['termo_extra_fora'] and a['categoria']=='denominador fora da raiz'
def test_independent_evaluator_agrees():
    import ast
    for e in ['sqrt(16/2)','sqrt((3-5)**2 + (7-5)**2)/2','2*sqrt(3)','-(1+2)**2/4']:
        t=ast.parse(e,mode='eval').body;assert abs(H.value_exact(t)-H.O._arith(e))<1e-12
    assert H.value_exact(ast.parse('__import__("os")',mode='eval').body) is None
def test_needed_rule_labels():
    T={'family':'F04','style':'concise','contract':'plain','phase':'main','text':'Sort [3, 1, 2]. Return only a JSON array.','target':'[1, 2, 3]'}
    assert H.needed_rule(T,'```javascript\n[1,2,3]\n```',True).startswith('regra nova: cerca')
    assert H.needed_rule(T,'`[1,2,3]`',True)=='regra nova: crase inline'
    assert H.needed_rule(T,'Returned: [1,2,3]',True)=='regra nova: texto extra / explicação'
    assert H.needed_rule(T,'```json\n[1,2,3]\n```',True).startswith('recuperável')
def test_f08_never_evaluates_names():
    a=H.f08_analyse(F08,'__import__("os").system("echo x")',True)
    assert a['valor'] is None and not a['valor_correto']
