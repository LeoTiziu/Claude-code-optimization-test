"""Monta `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md` (versão consolidada) a partir do v1.0 e da extensão 02-B.M, sem alterá-los.
O texto do v1.0 entra integral; depois de cada bloco MAT é inserida uma linha de estado (classe + evidência). A extensão vira MAT-22;
os usos futuros pedidos pelo parecer de encerramento §6 viram MAT-23. Cada bloco do v1.0 precisa ter estado: o script falha se faltar algum."""
import hashlib, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
V10=ROOT/'MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md';EXT=ROOT/'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md';OUT=ROOT/'MORSM_AI_REFERENCIAL_MATEMATICO_v1_1.md'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ID='IDENTIDADE MATEMÁTICA';MT='MÉTODO TESTADO';HT='HIPÓTESE TESTADA';PNT='PROPOSTA NÃO TESTADA'
R02B='relatório 02-B SHA-256 9d6a8eda… e adendo `02B-addendum-1.0.0`';R02BM='relatório 02-B.M rev1 e adendo `02BM-closing-1.0.0`'
FUT=f'{PNT} (as derivações deste bloco não foram conferidas na v1.1; o uso exige conferência, protocolo e gate próprios)'
STATE={
 '## MAT-00':f'{ID} (notação e convenções de medida); aplicada em todos os passos executados.',
 '### 01.1.':f'{ID} (definições) + {MT}: contagem pelo prompt renderizado, identidade do tokenizer (151936; 271 não mapeados; EOS 151645/151643) verificada em todos os perfis (Passos 01–02-B).',
 '### 01.2.':f'{ID} (definições de Δ e R) + {MT} no Passo 01/01-B; razões entre tokenizers não são transferíveis.',
 '### 02.1.':f'{ID} + {MT} (Passo 01).',
 '### 02.2.':f'{ID} (identidades de H e I) + {MT} (Passos 01/01-B); a interpretação em amostra curta é limitada, como o texto declara.',
 '### 02.3.':f'{ID} + {MT}: $H_{{raw,1}}$, $p_{{max}}$ e margem medidos nos Passos 02/02-B; invariância exata ao sorteio para prefixo fixo verificada em 3120 gerações (amplitude 0; 02-B.M).',
 '### 02.4.':f'{ID} + {MT} (teacher forcing no Passo 01). KL/JS [OPCIONAL]: {PNT}.',
 '### 03.1.':f'{MT} (Passo 01-B: viés e RMSE em processos sintéticos); nenhum estimador eleito como universal.',
 '### 03.2.':f'{ID} (verdades analíticas) + {MT} (campanha sintética do 01-B).',
 '### 03.3.':f'{ID} (MSE = viés² + variância com divisor R) + {MT} (01-B).',
 '### 03.4.':f'{MT} (permutações do Passo 01); Bonferroni/Holm são regras de procedimento.',
 '### 04.1.':f'{ID} ($dH/d\\tau$ derivada e conferida numericamente no Passo 02) + {MT}.',
 '### 04.2.':f'{MT}: filtros conferidos contra os scores reais da biblioteca (tolerância 2e−4; Passos 02/02-B).',
 '### 04.3.':f'{MT} (regra de medida sob a política de parada EOS/cap, não identidade; Passos 02/02-B). **Formulação corrigida (v1.1):** sob parada só por EOS ou teto, truncado ⇔ (sem EOS) ∧ ($T_{{out}}$ = cap); EOS no último token permitido não é truncamento (`analysis_core.truncation_expected`; 0 divergências nos 4620 registros do 02-B).',
 '### 05.1.':f'{ID} (contraste balanceado) + {MT} (contrastes por instância com bootstrap por instância, Passos 02/02-B). Resultados substantivos no quadro "Validado × hipótese".',
 '### 05.2.':f'{PNT}.',
 '### 06.1.':f'{ID} (contabilidade $T_{{tot}}=T_{{in}}+T_{{out}}$) + {MT}: verificada em todos os registros dos Passos 01–02-B.',
 '### 06.2.':f'{MT} com ressalva: avaliador primário e oráculo independente do 02-B concordam em 92,41 % (346 divergências, todas em F08); a revisão humana cega está PENDENTE (pacote no adendo 02-B), então a validade do oráculo não está estabelecida.',
 '### 06.3.':f'{ID} + {MT} (CPS e $E_{{1000}}$, Passos 02/02-B).',
 '### 06.4.':f'{ID} (lei da variância total) + {MT}. **Extensão v1.1:** decomposição em três níveis $W+B_I+B_F$ (sementes, instâncias, famílias), identidade conferida com erro ≤ 5,7e−13 no adendo 02-B; o "V_intra" de família = $W+B_I$, não variância estocástica pura.',
 '### 06.5.':f'{MT} (descritivo por célula, Passos 02/02-B).',
 '### 07.1.':f'{MT} (PCA e Spearman sobre prompts distintos, 02-B; exploratória, não preditiva).',
 '### 07.2.':f'{MT} (logística regularizada, escala e C escolhidos só no treino; 02-B e 02-B.M).',
 '### 07.3.':f'{MT} (LOFO, CV agrupada por instância, teste externo, Brier, log loss, AUC agrupada e por família, calibração; 02-B e 02-B.M). Utilidade dos atributos pré-geração: {HT} — NÃO DEMONSTRADA. A observação [OPCIONAL] de Mahalanobis foi testada no 02-B.M (MAT-22): NÃO DEMONSTRADA como preditor.',
 '## MAT-08':f'{PNT} quanto ao efeito do feedback (protocolo do 02-C definido, campanha local não executada); as definições de $d$, $R_{{count}}$ e custo incremental são identidades de medida.',
 '### 09.1.':FUT,'### 09.2.':FUT,'### 09.3.':FUT,'### 09.4.':FUT,'### 09.5.':FUT,
 '### 10.1.':FUT,'### 10.2.':FUT,'### 10.3.':FUT,'### 10.4.':FUT,'## MAT-11':FUT,
 '## MAT-12':f'{MT} (hashes, congelamento, ledger $N_{{plan}}=N_{{valid}}+N_{{failed}}+N_{{pending}}+N_{{invalid}}$ e gates usados desde o Passo 01). Lição do 02-B (v1.1): o congelamento deve guardar cópia dos arquivos, não só os hashes.',
 '### 13.1.':FUT,'### 13.2.':FUT,'### 13.3.':FUT,'### 13.4.':FUT,'### 13.5.':FUT,
 '### 14.1.':FUT,'### 14.2.':FUT,'### 14.3.':FUT,'### 14.4.':FUT,'### 14.5.':FUT,
 '### 15.1.':FUT,'### 15.2.':FUT,'### 15.3.':FUT,'### 15.4.':FUT,
 '### 16.1.':FUT,'### 16.2.':FUT,'### 16.3.':FUT,'### 16.4.':FUT,'### 16.5.':FUT,'### 16.6.':FUT,
 '### 17.1.':FUT,'### 17.2.':FUT,'### 17.3.':FUT,'### 17.4.':FUT,'### 18.1.':FUT,'### 18.2.':FUT,'### 18.3.':FUT,'## MAT-19':FUT,
 '### 20.1.':FUT,'### 20.2.':FUT,'### 20.3.':FUT,
 '### 21.1.':f'{MT} como prática (checklist usado nos relatórios dos passos executados).','### 21.2.':f'{MT} como prática.','### 21.3.':f'{MT} como prática (este documento segue o modelo de registro).',
}
SKIP_SECTIONS={'## MAT-01','## MAT-02','## MAT-03','## MAT-04','## MAT-05','## MAT-06','## MAT-07','## MAT-09','## MAT-10','## MAT-13','## MAT-14','## MAT-15','## MAT-16','## MAT-17','## MAT-18','## MAT-20','## MAT-21'}  # tagged at subsection level

HEADER='''# MORSM-AI — Referencial matemático e estatístico do projeto completo

**Versão:** 1.1 (consolidada) — 16/12/2026
**Base:** `MORSM_AI_REFERENCIAL_MATEMATICO_v1_0.md` (SHA-256 `{v10}`) e `MORSM_AI_REFERENCIAL_MATEMATICO_v1_1_EXTENSAO_02BM.md` (SHA-256 `{ext}`), ambos preservados sem alteração.
**Gerado por:** `build_referencial_v1_1.py`; o corpo do v1.0 (da seção 0 até as referências) entra integral e cada bloco MAT recebe uma linha **Estado v1.1**; o cabeçalho do v1.0 (versão, natureza, projeto, ambiente e o parágrafo sobre identidades) é substituído por este e permanece no arquivo v1.0.
**Natureza:** documento vivo; uma revisão futura cria a versão 1.2 sem apagar esta.

> **O que muda na v1.1.** (1) Cada bloco é classificado como **{ID}** (vale por construção, sob os pressupostos declarados), **{MT}** (implementado, testado e aplicado a dados reais num passo executado), **{HT}** (afirmação empírica já confrontada com dados, com o resultado) ou **{PNT}** (planejamento; nenhum resultado). (2) A extensão do 02-B.M foi incorporada como MAT-22. (3) Os usos futuros da geometria de Mahalanobis (DOE, misturas, otimização robusta, monitoramento) estão em MAT-23, todos como propostas não autorizadas. (4) Correções: formulação do truncamento (04.3), variância em três níveis (06.4), cópia dos arquivos congelados (MAT-12). Nenhuma equação do v1.0 foi alterada.

## Controle de versões

| Versão | Data | Conteúdo | SHA-256 |
|---|---|---|---|
| 1.0 | 15/12/2026 | Referencial completo, MAT-00 a MAT-21 | `{v10}` |
| 1.1-ext-02BM | 16/12/2026 | Extensão Mahalanobis (MAT-M01 a M07), Passo 02-B.M | `{ext}` |
| 1.1 | 16/12/2026 | Consolidação: v1.0 integral + estados + MAT-22 + MAT-23 + quadro validado × hipótese | este arquivo |

## Validado × hipótese × proposta (estado em 16/12/2026)

Só entram resultados conferidos nos relatórios locais e adendos citados; os Passos 01, 01-B e 02 estão nos respectivos relatórios e pareceres e não são resumidos aqui.

| Afirmação | Classe | Resultado | Evidência |
|---|---|---|---|
| $T_{{tot}}=T_{{in}}+T_{{out}}$, EOS incluído, truncado ⇔ sem EOS ∧ $T_{{out}}$ = cap | regra de medida, conferida (não é identidade) | 4620/4620 registros do 02-B; 160 truncados; 0 com EOS no teto | {r02b} |
| $H_{{raw,1}}$, $p_{{max}}$, margem e $T_{{in}}$ dependem só do prefixo | {MT} | amplitude 0 nas 10 gerações de cada uma das 312 variantes | {r02bm} |
| Atributos pré-geração úteis como preditor operacional (modelo C) | {HT} | NÃO DEMONSTRADA: critério atendido em 3/3 respostas na CV por instância, 1/3 no LOFO e 0/3 no externo; no externo a prevalência (Brier 0,2502) supera C (0,3000) | {r02b} |
| A discriminação agrupada de C vem de diferenças entre famílias | {HT} | compatível, não demonstrada: C em GROUP, AUC agrupada 0,7719 × média por família 0,4916 (0,5833 sem F08); não se afirma ausência de sinal dentro das famílias | {r02b}; {r02bm} |
| Mahalanobis (D_LW) acrescenta valor preditivo a C | {HT} | NÃO DEMONSTRADA; Brier D_LW × C: GROUP 0,1949 × 0,1942; LOFO 0,2424 × 0,2307; EXT 0,2957 × 0,3000; sem vantagem sobre a euclidiana. **Linha encerrada** por decisão do responsável (16/12/2026) | {r02bm} |
| Distância ao centro identifica famílias novas | {HT} | NÃO DEMONSTRADA: AUC de origem 0,511 [0,457; 0,564]; externas, exceto X01, no centro da nuvem | {r02bm} |
| kNN sinaliza novidade | {HT} — exploratória, não validada | AUC de origem 0,732 [0,682; 0,779], IC sem ajuste de multiplicidade; origem externa é proxy | {r02bm} |
| Distância como regra de abstenção | {HT} | só diagnóstico: reduz risco ao rejeitar famílias novas inteiras; as curvas de D²_LW e de $1-\\hat p$ se cruzam, sem superioridade de nenhuma | {r02bm} |
| Temperatura 0,9 × 0,3 reduz o sucesso normalizado | {HT} | replicado em sinal no domínio: −7,22 p.p. [−12,22; −2,41] (desenvolvimento) e −10,83 p.p. [−17,08; −4,38] (externas); intervalo de predição para família nova [−20,67; +6,23] inclui zero; não é regra universal | {r02b} |
| Estilo detalhado × conciso altera o sucesso | {HT} | NÃO DEMONSTRADA: −4,63 p.p. [−10,93; +2,04] no desenvolvimento, +3,75 p.p. [−3,75; +11,25] nas externas | {r02b} |
| Contrato estruturado aumenta tokens e truncamento | {HT} | tokens +12,92 (dev) e +6,025 (ext); truncamento +8,80 p.p. no dev, concentrado em F08 (92/97) | {r02b} |
| concise/plain/T0,3 é o tratamento a usar | {HT} | não dominado no desenvolvimento e nas externas, mas não único: baseline, não ótimo robusto | {r02b} |
| O "V_intra" do Pareto é ruído de amostragem | {HT} | NÃO como variância estocástica pura: V_intra = $W+B_I$. A parcela entre sementes é minoritária na variância total (21,1 % dev; 18,1 % ext), maioria dentro de V_intra no agregado (71 % dev; 77 % ext) e menor que B_I no tratamento primário concise/plain/T0,3 (W 10,87; B_I 23,85) | {r02b} |
| Efeito do feedback F0–F3 no reparo | {PNT} | campanha 02-C não executada | — |
| RSM, misturas, robustez, otimização, Static/Adaptive | {PNT} | — | MAT-09 a MAT-21, MAT-23 |

'''
MAT22_INTRO='''## MAT-22 — Geometria de Mahalanobis, atipicidade e risco preditivo (consolidação da extensão 02-B.M)

> **Estado v1.1:** MAT-22.1 a 22.3 (padronização, $D_E^2$, $D_M^2$, Ledoit–Wolf, PCA, kNN) — {ID} nas identidades e {MT} na implementação (`step02bm.py`, 30 testes). MAT-22.4 (limiares e abstenção) — {MT} como procedimento; como hipótese preditiva, NÃO DEMONSTRADA (02-B.M). MAT-22.5 e 22.7 — {PNT}. MAT-22.6 — derivação {ID}; uso {PNT}. A linha "Mahalanobis como preditor pré-geração" está encerrada neste desenho (decisão do responsável, 16/12/2026); a fundamentação fica preservada para os usos de MAT-23. Na sensibilidade do encerramento, com limiar de $\\hat p$ por OOF interno, a regra $1-\\hat p$ tem a mesma ordenação por construção e curvas risco–cobertura próximas das de limiar in-sample (muda só o ponto de corte); o q90 continua aceitando todas as gerações externas (constatação para esse ponto e essa regra) e a cobertura realizada não se aproximou da nominal.

'''
MAT23='''## MAT-23 — Usos futuros da geometria de Mahalanobis [PROPOSTA; nenhuma autorizada para execução]

> **Estado v1.1:** {PNT} em todos os itens. Cada uso exige experimento próprio, protocolo congelado e gate humano; nada aqui é promovido ao MORSM-AI Static ou Adaptive sem esse experimento (parecer de encerramento do 02-B.M, §6).

### 23.1. Seleção de candidatos (Passos 03–04)

Distância maximin de Mahalanobis (MAT-22.5) como critério de espalhamento, sempre comparada, com o mesmo orçamento $m$, a seleção aleatória, maximin euclidiano e delineamentos D- e I-ótimos. Critérios de prioridade em DOE: posto completo de $\\mathbf X$, $\\det(\\mathbf X^{{\\mathsf T}}\\mathbf X)$ e variância de predição $\\sigma^2 f(x)^{{\\mathsf T}}(\\mathbf X^{{\\mathsf T}}\\mathbf X)^{{-1}}f(x)$ na região de interesse. Maximin não garante estimabilidade de uma superfície.

### 23.2. Misturas (Passo 04)

Como $\\sum_j m_j=1$, a covariância das $q$ proporções é singular. Usar $q-1$ coordenadas independentes (contrastes ortonormais); a transformação ilr só com composições estritamente positivas e com tratamento de zeros justificado. Nunca inverter a matriz de todas as proporções.

### 23.3. Robustez elipsoidal (Passos 05–06)

Região $\\mathcal U_\\rho=\\{{z:(z-\\mu_z)^{{\\mathsf T}}\\Sigma_z^{{-1}}(z-\\mu_z)\\le\\rho^2\\}}$ para ruídos **contínuos e correlacionados**, com $\\mu_z$, $\\Sigma_z$ e $\\rho$ calibrados em ruídos operacionais medidos, **não** na covariância dos quatro atributos pré-geração. Para média condicional linear nos ruídos, $E[Y\\mid x,z]=f(x)+a(x)^{{\\mathsf T}}(z-\\mu_z)$, os extremos sobre $\\mathcal U_\\rho$ são

$$ f(x)\\pm\\rho\\sqrt{{a(x)^{{\\mathsf T}}\\Sigma_z\\,a(x)}}, $$

(derivação por Cauchy–Schwarz em MAT-22.6). Valem para a média condicional, não para o erro residual, que é ilimitado; com restrições adicionais são limites, não necessariamente atingíveis. Ruídos categóricos (família, tipo de tarefa) entram por cenários explícitos, não por elipsoide.

### 23.4. Monitoramento pós-geração (Passos 08–09)

Exige variáveis não tautológicas (uma distância que contém o sucesso não prediz o sucesso), referência congelada com hash, distinção entre distância individual e carta $T^2$ de Hotelling (fases I/II) e validação prospectiva. A versão Adaptive só atualiza média e covariância com lotes verificados, controle de drift e rollback.

'''
def main():
    v10=V10.read_text(encoding='utf-8');ext=EXT.read_text(encoding='utf-8');lines=v10.splitlines();out=[];used=set();i=0
    # drop v1.0 title block (first lines until '## 0.'), replaced by the v1.1 header; keep everything from '## 0.' on
    start=next(k for k,l in enumerate(lines) if l.startswith('## 0.'))
    body=lines[start:];refs_at=next(k for k,l in enumerate(body) if l.startswith('## Referências de apoio'))
    for l in body[:refs_at]:
        out.append(l);key=next((k for k in STATE if l.startswith(k)),None)
        if key:out+=['',f'> **Estado v1.1:** {STATE[key]}'];used.add(key)
    heads=[l for l in body[:refs_at] if re.match(r'^(## MAT-\d+|### \d\d\.\d+\.)',l)]
    missing=[h for h in heads if not any(h.startswith(k) for k in STATE) and not any(h.startswith(s) for s in SKIP_SECTIONS)]
    if missing or set(STATE)-used:raise SystemExit(f'blocos sem estado: {missing}; estados sem bloco: {sorted(set(STATE)-used)}')
    # MAT-22 from the extension body (MAT-M01..M07 + implementation), headings demoted and renumbered
    e=ext.splitlines();a=next(k for k,l in enumerate(e) if l.startswith('## MAT-M01'));b=next(k for k,l in enumerate(e) if l.startswith('## Referências citadas'))
    m22=[]
    for l in e[a:b]:
        mm=re.match(r'^## MAT-M0(\d) — (.*)$',l)
        if mm:l=f'### 22.{mm.group(1)}. {mm.group(2)} (era MAT-M0{mm.group(1)})'
        elif l.startswith('## Implementação e testes'):l='### 22.8. Implementação e testes de referência (02-B.M)'
        m22.append(l)
    fmt=dict(ID=ID,MT=MT,HT=HT,PNT=PNT,r02b=R02B,r02bm=R02BM,v10=sha(V10),ext=sha(EXT))
    doc=HEADER.format(**fmt)+'\n'.join(out)+'\n\n'+MAT22_INTRO.format(**fmt)+'\n'.join(m22)+'\n\n'+MAT23.format(**fmt)+'\n'+'\n'.join(body[refs_at:])
    doc+='\n\n### Referências da extensão 02-B.M (metadados não conferidos em fonte primária)\n\n'+'\n'.join(e[b+2:]).strip()+'\n'
    OUT.write_text(doc,encoding='utf-8');print(f'{OUT.name}: {len(doc.splitlines())} linhas; {len(used)} blocos com estado; SHA-256 {sha(OUT)}')
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8');main()
