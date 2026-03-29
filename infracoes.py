from report_generator import gerar_relatorio
from datetime import datetime

resultado = gerar_relatorio()

nome_arquivo = f"Relatorio_SmartCity_{datetime.now().strftime('%Y%m%d')}.txt"
with open(nome_arquivo, "w", encoding="utf-8") as f:
    f.write(resultado["relatorio"])

print(f"Relatorio salvo em '{nome_arquivo}'\n")
print(resultado["relatorio"])
