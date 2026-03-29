from google import genai
import os
from datetime import datetime
from config import GEMINI_API_KEY, PASTA_INFRACOES

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options={"api_version": "v1alpha"},
)


def contar_infracoes() -> int:
    if not os.path.exists(PASTA_INFRACOES):
        return 0
    return len([f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")])


def gerar_relatorio() -> dict:
    qtd = contar_infracoes()
    data_hoje = datetime.now().strftime("%d/%m/%Y")

    prompt = f"""
Você é um analista de mobilidade urbana e Smart Cities.
Com base nos dados abaixo, escreva um resumo executivo curto (máximo 5 bullet points).

Dados do sistema de Visão Computacional (YOLOv8) — Linha Verde, Terceira Ponte (ES) — {data_hoje}:
- {qtd} invasões de veículos de passeio detectadas na faixa exclusiva de ônibus.

Foque no impacto no transporte público e como IA ajuda a CETURB a decidir com dados.
Não use "multa" ou "punição". Tom técnico e construtivo. Resposta em português.
"""

    resposta = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    return {
        "data": data_hoje,
        "invasoes": qtd,
        "relatorio": resposta.text,
    }


if __name__ == "__main__":
    resultado = gerar_relatorio()
    nome_arquivo = f"Relatorio_SmartCity_{datetime.now().strftime('%Y%m%d')}.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        f.write(resultado["relatorio"])
    print(f"Relatório salvo em '{nome_arquivo}'\n")
    print(resultado["relatorio"])
