from fastapi import FastAPI
import os
from datetime import datetime
from config import PASTA_INFRACOES
from report_generator import gerar_relatorio

app = FastAPI(
    title="Smart City - Terceira Ponte",
    description="API de auditoria da Linha Verde via Visao Computacional + IA Generativa",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "status": "Online",
        "sistema": "Auditoria de Mobilidade Urbana - Terceira Ponte (ES)",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/status")
def status_trafego():
    arquivos = []
    if os.path.exists(PASTA_INFRACOES):
        arquivos = [f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")]
    return {
        "invasoes_detectadas": len(arquivos),
        "pasta": PASTA_INFRACOES,
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/relatorio")
def relatorio_executivo():
    try:
        return gerar_relatorio()
    except Exception as e:
        return {"erro": str(e)}
