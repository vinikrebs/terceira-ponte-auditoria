import streamlit as st
import os
import pandas as pd
from datetime import datetime
from config import PASTA_INFRACOES, FLUXO_ESTIMADO
from report_generator import gerar_relatorio

st.set_page_config(page_title="Smart City - Terceira Ponte", layout="wide")

st.title("Monitoramento de Mobilidade Urbana")
st.subheader("Análise de Fluidez e Integridade da Linha Verde — Terceira Ponte (ES)")

# --- Sidebar ---
st.sidebar.header("Configurações do Sistema")
st.sidebar.success("Sistema Online")
st.sidebar.date_input("Data da Análise", datetime.now())

# --- Dados ---
arquivos = []
if os.path.exists(PASTA_INFRACOES):
    arquivos = sorted([f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")], reverse=True)

qtd_invasoes = len(arquivos)
taxa_integridade = ((FLUXO_ESTIMADO - qtd_invasoes) / FLUXO_ESTIMADO) * 100

# --- Métricas ---
col1, col2, col3 = st.columns(3)
col1.metric("Invasões Detectadas", qtd_invasoes, delta="-5% vs ontem", delta_color="inverse")
col2.metric("Taxa de Integridade", f"{taxa_integridade:.1f}%")
col3.metric("Fluxo Total Estimado", f"{FLUXO_ESTIMADO:,}")

st.divider()

# --- Gráfico + Relatório ---
c1, c2 = st.columns([1, 1])

with c1:
    st.write("### Composição do Fluxo")
    dados = pd.DataFrame({
        "Categoria": ["Uso Correto", "Invasões Detectadas"],
        "Quantidade": [FLUXO_ESTIMADO - qtd_invasoes, qtd_invasoes],
    })
    st.bar_chart(dados.set_index("Categoria"))

with c2:
    st.write("### Relatório Executivo (Gemini)")
    if st.button("Gerar Relatório com IA"):
        with st.spinner("Consultando IA Generativa..."):
            try:
                resultado = gerar_relatorio()
                st.success(f"Taxa de Integridade: {resultado['taxa_integridade']}% | Invasões: {resultado['invasoes']}")
                st.write(resultado["relatorio"])
            except Exception as e:
                st.error(f"Erro ao chamar o Gemini: {e}")

st.divider()

# --- Galeria das últimas detecções ---
st.write("### Últimas Detecções de Auditoria")
if arquivos:
    cols = st.columns(4)
    for idx, img_nome in enumerate(arquivos[:8]):
        caminho = os.path.join(PASTA_INFRACOES, img_nome)
        cols[idx % 4].image(caminho, caption=img_nome, use_container_width=True)
else:
    st.info("Nenhuma detecção registrada. Execute o auditor para coletar dados.")
