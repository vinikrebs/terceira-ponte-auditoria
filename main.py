from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from collections import Counter
import asyncio
import os
from datetime import datetime
from config import PASTA_INFRACOES
from report_generator import gerar_relatorio

app = FastAPI(title="Smart City - Terceira Ponte")

os.makedirs(PASTA_INFRACOES, exist_ok=True)
app.mount("/imagens", StaticFiles(directory=PASTA_INFRACOES), name="imagens")


@app.get("/", response_class=HTMLResponse)
async def home():
    with open("index.html", encoding="utf-8") as f:
        return f.read()


@app.get("/relatorio")
def relatorio():
    try:
        return gerar_relatorio()
    except Exception as e:
        return {"erro": str(e)}


def get_stats():
    arquivos = []
    if os.path.exists(PASTA_INFRACOES):
        arquivos = sorted(
            [f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")],
            reverse=True,
        )

    def extrair_camera(nome):
        partes = nome.replace("INFRACAO_", "").rsplit("_", 2)
        return partes[0] if partes else "Desconhecida"

    return {
        "total": len(arquivos),
        "por_camera": dict(Counter(extrair_camera(f) for f in arquivos)),
        "ultimas": arquivos[:8],
        "timestamp": datetime.now().strftime("%H:%M:%S"),
    }


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json(get_stats())
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        pass
