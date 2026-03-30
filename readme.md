# Smart City Analytics — Auditoria da Linha Verde, Terceira Ponte (ES)

> Sistema de **Visão Computacional ponta a ponta** que monitora a faixa exclusiva de ônibus na Terceira Ponte em tempo real, diferencia veículos autorizados de infrações e gera relatórios executivos com IA Generativa.

**Por [Vinícius Krebs](https://www.linkedin.com/in/vini-krebs/)**

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![YOLOv8](https://img.shields.io/badge/YOLOv8-00FFAA?style=for-the-badge&logo=ultralytics&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![WebSocket](https://img.shields.io/badge/WebSocket-010101?style=for-the-badge&logo=socketdotio&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=googlegemini&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-27338e?style=for-the-badge&logo=OpenCV&logoColor=white)

---

## O Problema

A faixa exclusiva de ônibus (Linha Verde) na Terceira Ponte é constantemente invadida por veículos de passeio, prejudicando a fluidez do transporte público que conecta Vitória e Vila Velha (ES). A fiscalização manual é limitada e não gera dados para tomada de decisão.

## A Solução

Um sistema autônomo que:
1. **Captura** frames das câmeras oficiais da CETURB em tempo real via Playwright
2. **Detecta** invasores com YOLOv8 usando ROI configurável por câmera
3. **Audita** cada suspeito com um modelo customizado — táxis e veículos de emergência são isentados automaticamente
4. **Reporta** os dados em um dashboard real-time e gera análises executivas com o Gemini

## Arquitetura do Pipeline

```
Câmeras CETURB (API protegida)
        │
        ▼
  Playwright ──── renovação automática de token Bearer
        │
        ▼
  Estágio 1: YOLOv8 (Vigia)
  └── detecta carros/caminhões dentro do polígono ROI
        │
        ▼
  Estágio 2: Modelo Customizado (Auditor)
  └── analisa o recorte do veículo suspeito
  └── luminoso de táxi ou giroflex? → AUTORIZADO
  └── nenhum? → salva como infração
        │
        ▼
  FastAPI + WebSocket
  ├── Dashboard HTML (atualiza a cada 5s sem reload)
  ├── Gráfico por câmera (Chart.js)
  ├── Galeria das últimas detecções
  └── Relatório executivo on-demand via Gemini API
```

## Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.10 |
| Visão Computacional | OpenCV + Ultralytics YOLOv8 |
| Modelo Customizado | Treinado no Roboflow + Google Colab (GPU) |
| Web Scraping | Playwright (bypass de autenticação + token automático) |
| IA Generativa | Google Gemini 2.5 Flash |
| Backend | FastAPI + Uvicorn |
| Real-time | WebSocket nativo |
| Frontend | HTML + Chart.js (zero dependência de framework) |

## Funcionalidades

- [x] Captura autônoma com renovação automática de token Bearer
- [x] Pipeline de 2 estágios com modelo customizado para reduzir falsos positivos
- [x] Suporte a múltiplas câmeras com ROI configurável por câmera
- [x] Dashboard real-time via WebSocket — atualiza a cada 5s sem recarregar a página
- [x] Gráfico de invasões por câmera com dados reais
- [x] Galeria das últimas detecções com imagem isolada da ROI
- [x] Relatório executivo gerado por IA Generativa sob demanda

## Como Executar

**1. Clone e instale**
```bash
git clone https://github.com/vini-krebs/terceira-ponte-auditoria
cd terceira-ponte-auditoria
pip install -r requirements.txt
playwright install chromium
```

**2. Configure a API Key**

Crie `.env` na raiz:
```env
GEMINI_API_KEY=sua_chave_aqui
```
Obtenha sua chave gratuitamente em [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

**3. Rode o auditor** (abre as câmeras ao vivo)
```bash
python auditor_final.py
```

**4. Suba o dashboard**
```bash
uvicorn main:app --reload
```
Acesse **http://localhost:8000**

## Estrutura

```
terceira-ponte-auditoria/
├── .env                    # API keys (gitignored)
├── config.py               # configurações centralizadas
├── auditor_final.py        # pipeline principal
├── report_generator.py     # módulo Gemini (usado pela API e CLI)
├── main.py                 # FastAPI + WebSocket
├── index.html              # dashboard real-time
├── coletor_dataset.py      # coleta do dataset de treinamento
└── detector.py             # teste com imagem estática
```

---

*Projeto desenvolvido para demonstrar aplicação prática de Computer Vision, Deep Learning e IA Generativa em problemas reais de mobilidade urbana.*
