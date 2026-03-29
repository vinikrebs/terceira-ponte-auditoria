from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PASTA_INFRACOES = "infracoes_linha_verde"
FLUXO_ESTIMADO = 5000
