import google.generativeai as genai
import os
from datetime import datetime
from config import GEMINI_API_KEY, PASTA_INFRACOES, FLUXO_ESTIMADO

genai.configure(api_key=GEMINI_API_KEY)


def contar_infracoes() -> int:
    if not os.path.exists(PASTA_INFRACOES):
        return 0
    return len([f for f in os.listdir(PASTA_INFRACOES) if f.endswith(".jpg")])


def gerar_relatorio() -> dict:
    qtd = contar_infracoes()
    integridade = ((FLUXO_ESTIMADO - qtd) / FLUXO_ESTIMADO) * 100
    data_hoje = datetime.now().strftime("%d/%m/%Y")

    prompt = f"""
Você é um Especialista em Mobilidade Urbana e Engenheiro de Dados focado em Smart Cities.
Escreva um relatório executivo formal sobre a "Linha Verde" da Terceira Ponte, Espírito Santo, referente ao dia {data_hoje}.

Dados extraídos pelo modelo de Deep Learning (YOLOv8 + Classificador Customizado):
- Invasões detectadas na faixa exclusiva: {qtd} veículos de passeio.
- Fluxo total analisado: {FLUXO_ESTIMADO} veículos.
- Taxa de Integridade da Via: {integridade:.1f}%.

Diretrizes:
1. Crie um título profissional focado em Smart Cities.
2. Apresente os números com bullet points.
3. Explique como a IA ajuda a Prefeitura e a CETURB a tomarem decisões data-driven.
4. Tom técnico e construtivo. Não use "multa" ou "punição". Foco em otimização de fluxo.
"""

    modelo = genai.GenerativeModel("gemini-2.5-flash")
    resposta = modelo.generate_content(prompt)

    return {
        "data": data_hoje,
        "invasoes": qtd,
        "taxa_integridade": round(integridade, 1),
        "relatorio": resposta.text,
    }


if __name__ == "__main__":
    resultado = gerar_relatorio()
    nome_arquivo = f"Relatorio_SmartCity_{datetime.now().strftime('%Y%m%d')}.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        f.write(resultado["relatorio"])
    print(f"Relatório salvo em '{nome_arquivo}'\n")
    print(resultado["relatorio"])
