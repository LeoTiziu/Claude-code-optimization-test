"""Dashboard MORSM-AI (seção 40). Uso: .venv\\Scripts\\streamlit run dashboard/app.py

Mostra só o que existe nos arquivos do laboratório. Sem dados reais, cada página declara "Dados pendentes".
Dados simulados (fixtures) só aparecem se o usuário marcar a opção, sempre rotulados.
"""
import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dashboard import data  # noqa: E402

st.set_page_config(page_title="MORSM-AI", layout="wide")
page = st.sidebar.radio("Página", data.PAGES)
sim = st.sidebar.checkbox("Incluir dados simulados (fixture)", value=False)
runs = data.load_runs(include_simulated=sim)
state = data.page_state(page, runs)
st.title(page)
st.info(f"Estado: **{state}**" + (" — inclui dados SIMULADOS (não são resultados)" if sim else ""))
rows = data.flat(runs)

if page == "Experimental Design":
    d = data.design()
    if "diagnostics" in d:
        dg = d["diagnostics"]
        st.write(f"Critério escolhido: **{dg['chosen_criterion']}** · regra: {dg.get('selection_rule', '—')}")
        st.dataframe([{"criterion": k, **v} for k, v in dg["criteria_comparison"].items()])
    if "matrix" in d:
        st.plotly_chart(px.scatter(d["matrix"], x="x1_coded", y="x2_coded", color="block_project", symbol="c_natural",
                                   labels={"x1_coded": "X1 (coded)", "x2_coded": "X2 (coded)"}), use_container_width=True)
        st.dataframe(d["matrix"])
    if "pilot" in d:
        st.subheader("Plano do piloto (não executado)")
        st.dataframe(d["pilot"])
    st.subheader("Validação dos benchmarks")
    st.dataframe([{"project": k, **{kk: v[kk] for kk in ("group", "n_acceptance", "critical_total", "reference_Q", "starter_Q", "pass")}}
                  for k, v in data.validation().items()])
elif state == "Dados pendentes":
    st.warning("Nenhum ensaio da fase exigida por esta página. Nada é exibido como resultado.")
else:
    if page in ("Overview", "Token Analysis"):
        st.dataframe(rows)
        num = [r for r in rows if r["tokens_total"] != ""]
        if num:
            st.plotly_chart(px.box(num, x="project_id", y="tokens_total", color="method", points="all",
                                   labels={"tokens_total": "Tokens (total, end-to-end)"}), use_container_width=True)
    elif page == "Context Compaction":
        st.dataframe([{k: r[k] for k in ("run_id", "c1_assigned", "compaction_occurred", "compaction_count")} for r in rows])
    else:
        st.write("Análise central ainda não executada (requer campanha de modelagem e analisador estatístico).")
