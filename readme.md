# 🏙️ Smart City Analytics: Monitoramento de Mobilidade na Terceira Ponte (ES)

Por **Vinícius Krebs**

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![YOLOv8](https://img.shields.io/badge/YOLOv8-00FFAA?style=for-the-badge&logo=ultralytics&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=googlegemini&logoColor=white)

## 📋 Sobre o Projeto
Este projeto implementa um sistema de **Visão Computacional de ponta a ponta** para monitorar e auditar a fluidez da faixa exclusiva (Linha Verde) na Terceira Ponte, conectando Vitória e Vila Velha. 

A solução não apenas detecta invasões, mas atua como uma camada de inteligência de tráfego, diferenciando veículos autorizados de infrações em tempo real, gerando relatórios executivos automatizados via IA Generativa e apresentando os dados em um dashboard analítico.

## 🛠️ Arquitetura da Solução
O sistema foi construído em uma arquitetura de 4 pilares:

1.  **Ingestão Automática:** Web scraping em tempo real das câmeras da CETURB utilizando Playwright para bypass de autenticação e coleta de frames.
2.  **Visão Computacional (Deep Learning):** * **Estágio 1:** Detecção baseada em YOLOv8 para identificação de veículos em Regiões de Interesse (ROI) configuráveis.
    * **Estágio 2 (Auditoria):** Modelo customizado treinado para classificar "Luminosos de Táxi" e "Giroflex", reduzindo falsos positivos em veículos autorizados.
3.  **IA Generativa (LLM):** Integração com a API do Google Gemini para transformar dados brutos de invasões em relatórios analíticos sobre "Taxa de Integridade da Via" e sugestões de engenharia de tráfego.
4.  **Interface e API:** Backend em FastAPI e Frontend em Streamlit para visualização de métricas e galeria de auditoria.

## 🚀 Tecnologias Utilizadas
* **Linguagem:** Python 3.12
* **Visão Computacional:** OpenCV, Ultralytics YOLOv8
* **Deep Learning Training:** Roboflow & Google Colab (GPU)
* **IA Generativa:** Google Gemini API (Model 1.5 Flash)
* **Web Automation:** Playwright
* **Backend:** FastAPI & Uvicorn
* **Dashboard:** Streamlit & Pandas

## 📊 Principais Funcionalidades
* [x] Captura autônoma de imagens com renovação de token.
* [x] Filtro de auditoria para Táxis e Veículos de Emergência.
* [x] Cálculo automático de Taxa de Integridade da via.
* [x] Geração de relatórios executivos em linguagem natural.
* [x] Painel visual com galeria das últimas detecções.

## ⚙️ Como Executar
1. Instale as dependências: `pip install -r requirements.txt`
2. Configure sua `CHAVE_API` do Google Cloud no arquivo de configuração.
3. Execute o monitor: `python auditor_final.py`
4. Inicie o Dashboard: `streamlit run app_visual.py`

---
*Este projeto foi desenvolvido com foco em demonstrar competências de Engenharia de Dados, Computer Vision e Inteligência Artificial aplicadas a problemas reais de Mobilidade Urbana.*