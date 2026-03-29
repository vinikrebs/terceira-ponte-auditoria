# Smart City Analytics: Monitoramento de Mobilidade na Terceira Ponte (ES)

Por **Vinícius Krebs**

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![YOLOv8](https://img.shields.io/badge/YOLOv8-00FFAA?style=for-the-badge&logo=ultralytics&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![WebSocket](https://img.shields.io/badge/WebSocket-010101?style=for-the-badge&logo=socketdotio&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=googlegemini&logoColor=white)

## Sobre o Projeto

Sistema de **Visão Computacional ponta a ponta** para monitorar e auditar a faixa exclusiva de ônibus (Linha Verde) na Terceira Ponte, conectando Vitória e Vila Velha (ES).

O sistema não apenas detecta invasões — ele diferencia veículos autorizados (táxis, emergência) de infrações reais usando um pipeline de 2 estágios, gera relatórios executivos via IA Generativa e exibe tudo em um dashboard real-time.

## Arquitetura

```
Câmeras CETURB
      │
      ▼
Playwright (token automático)
      │
      ▼
Estágio 1 — YOLOv8 (Vigia)
  Detecta veículos dentro do ROI da faixa exclusiva
      │
      ▼
Estágio 2 — Modelo Customizado (Auditor)
  Classifica luminoso de táxi / giroflex → isenta falsos positivos
      │
      ▼
┌─────────────────────────────────┐
│  FastAPI + WebSocket            │
│  • Dashboard real-time (HTML)   │
│  • Relatório via Gemini API     │
│  • Galeria de detecções         │
└─────────────────────────────────┘
```

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.10 |
| Visão Computacional | OpenCV, Ultralytics YOLOv8 |
| Treinamento | Roboflow + Google Colab (GPU) |
| Web Scraping | Playwright (renovação automática de token) |
| IA Generativa | Google Gemini API (gemini-2.5-flash) |
| Backend / API | FastAPI + Uvicorn |
| Real-time | WebSocket nativo |
| Frontend | HTML + Chart.js (sem framework) |

## Funcionalidades

* [x] Captura autônoma das câmeras com renovação automática de token
* [x] Pipeline de 2 estágios: detecção + auditoria de veículos autorizados
* [x] Suporte a múltiplas câmeras com ROI configurável por câmera
* [x] Dashboard real-time via WebSocket (atualiza a cada 5s sem recarregar)
* [x] Gráfico de invasões por câmera com dados reais
* [x] Relatório executivo gerado por IA Generativa (Gemini)
* [x] Galeria das últimas detecções com imagens isoladas da ROI

## Como Executar

**1. Clone e instale as dependências**
```bash
git clone <repo>
cd terceira-ponte-auditoria
pip install -r requirements.txt
playwright install chromium
```

**2. Configure a API Key**

Crie um arquivo `.env` na raiz do projeto:
```
GEMINI_API_KEY=sua_chave_aqui
```
Gere sua chave em: https://aistudio.google.com/apikey

**3. Execute o pipeline de auditoria**
```bash
python auditor_final.py
```
Abre duas janelas com as câmeras ao vivo. Pressione `q` para encerrar.

**4. Suba o dashboard real-time**
```bash
uvicorn main:app --reload
```
Acesse **http://localhost:8000** — o dashboard atualiza automaticamente.

**5. (Opcional) Gere apenas o relatório**
```bash
python report_generator.py
```

## Estrutura do Projeto

```
terceira-ponte-auditoria/
├── .env                    ← API keys (não vai pro git)
├── .gitignore
├── requirements.txt
├── config.py               ← configurações centralizadas
├── auditor_final.py        ← pipeline principal (Playwright + YOLOv8 2 estágios)
├── coletor_dataset.py      ← coleta de dataset para treinamento
├── detector.py             ← teste com foto estática
├── report_generator.py     ← módulo Gemini (reutilizável pela API)
├── main.py                 ← FastAPI + WebSocket + serve o dashboard
└── index.html              ← dashboard real-time (HTML + Chart.js)
```

---

*Projeto desenvolvido para demonstrar competências em Engenharia de Dados, Computer Vision e IA Generativa aplicadas a problemas reais de Mobilidade Urbana.*
