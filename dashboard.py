import streamlit as st
import os
import pandas as pd
from datetime import datetime
from collections import Counter
from config import PASTA_INFRACOES
from report_generator import gerar_relatorio

st.set_page_config(page_title="Smart City - Terceira Ponte", layout="wide")

st.title("Monitoramento de Mobilidade Urbana")
st.subheader("Auditoria da Linha Verde — Terceira Ponte (ES)")

st.sidebar.header("Configurações do Sistema")
st.sidebar.success("Sistema Online")
st.sidebar.date_input("Data da Análise", datetime.now())

# --- Dados ---
arquivos = []
if os.path.exists(PASTA_INFRACOES):
    arquivos = sorted([f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")], reverse=True)

qtd_invasoes = len(arquivos)

# Extrai câmera do nome do arquivo: INFRACAO_{camera}_{timestamp}.jpg
def extrair_camera(nome):
    partes = nome.replace("INFRACAO_", "").rsplit("_", 2)
    return partes[0] if partes else "Desconhecida"

contagem_por_camera = Counter(extrair_camera(f) for f in arquivos)

# --- Métricas ---
col1, col2 = st.columns(2)
col1.metric("Invasões Detectadas Hoje", qtd_invasoes)
col2.metric("Câmeras Monitoradas", len(contagem_por_camera) or 2)

st.divider()

# --- Gráfico + Relatório ---
c1, c2 = st.columns([1, 1])

with c1:
    st.write("### Invasões por Câmera")
    if contagem_por_camera:
        dados = pd.DataFrame(contagem_por_camera.items(), columns=["Câmera", "Invasões"])
        st.bar_chart(dados.set_index("Câmera"))
    else:
        st.info("Execute o auditor para coletar dados reais.")

with c2:
    st.write("### Relatório Executivo (Gemini)")
    if st.button("Gerar Relatório com IA"):
        with st.spinner("Consultando IA Generativa..."):
            try:
                resultado = gerar_relatorio()
                st.success(f"{resultado['invasoes']} invasões detectadas em {resultado['data']}")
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
