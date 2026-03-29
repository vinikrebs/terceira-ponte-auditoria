import cv2
import numpy as np
import requests
from datetime import datetime
import os
from ultralytics import YOLO
from playwright.sync_api import sync_playwright
from config import PASTA_INFRACOES

# ==========================================
# 1. FUNÇÃO DE AUTOMAÇÃO (TOKEN)
# ==========================================
def pegar_novo_token():
    print("🤖 Buscando novo token de acesso...")
    novo_token = None
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        def escutar_rede(request):
            nonlocal novo_token
            if "api/imagem" in request.url:
                auth = request.headers.get("authorization")
                if auth: novo_token = auth.replace("Bearer ", "")
        pagina.on("request", escutar_rede)
        pagina.goto("https://terceiraponte.ceturb.es.gov.br/")
        pagina.wait_for_timeout(5000)
        navegador.close()
    return novo_token

# ==========================================
# 2. CONFIGURAÇÕES INICIAIS
# ==========================================
pasta_multas = PASTA_INFRACOES
os.makedirs(pasta_multas, exist_ok=True)

TOKEN_API = pegar_novo_token()
if not TOKEN_API: exit()

headers_api = {
    "Authorization": f"Bearer {TOKEN_API}",
    "Accept": "*/*",
    "User-Agent": "Mozilla/5.0"
}

print("Carregando o Vigia (YOLOv8 base)...")
modelo_vigia = YOLO('yolov8n.pt')

print("Carregando o Auditor (Seu modelo treinado)...")
modelo_auditor = YOLO('modelo_taxis_es.pt')

# ==========================================
# 3. DICIONÁRIO MULTI-CÂMERA
# ==========================================
lista_cameras = [
    {
        "nome": "Descida_VilaVelha",
        "url": "https://terceiraponte.ceturb.es.gov.br/api/imagem/Descida_VilaVelha",
        "rois": [
            # Faixa da Direita (Sua calibração original)
            np.array([[1200, 350], [1450, 350], [2100, 1100], [1700, 1100]], np.int32),
            
            # Faixa da Esquerda (⚠️ AJUSTE ESTES NÚMEROS OLHANDO A TELA!)
            np.array([[500, 350], [750, 350], [200, 1100], [0, 1100]], np.int32)
        ]
    },
    {
        "nome": "Subida_VilaVelha",
        "url": "https://terceiraponte.ceturb.es.gov.br/api/imagem/Subida_VilaVelha",
        "rois": [
            # Faixa da Direita (Sua calibração original)
            np.array([[1200, 350], [1450, 350], [2050, 1100], [1650, 1100]], np.int32),
            # Faixa da Esquerda (⚠️ AJUSTE ESTES NÚMEROS OLHANDO A TELA!)
            np.array([[500, 350], [750, 350], [220, 1100], [0, 1100]], np.int32)
        ]
    }
]

print("Iniciando a Auditoria Oficial! (Aperte 'q' nas janelas para fechar)")

# ==========================================
# 4. O LOOP PRINCIPAL
# ==========================================
while True:
    try:
        for cam in lista_cameras:
            resposta = requests.get(cam["url"], headers=headers_api, timeout=10)
            
            if resposta.status_code == 401:
                TOKEN_API = pegar_novo_token()
                if TOKEN_API: headers_api["Authorization"] = f"Bearer {TOKEN_API}"
                break 
                    
            elif resposta.status_code == 200:
                image_array = np.asarray(bytearray(resposta.content), dtype=np.uint8)
                imagem = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                
                imagem_tela = imagem.copy()
                rois_atuais = cam["rois"]
                
                pontos_combinados = np.concatenate(rois_atuais)
                x, y, w, h = cv2.boundingRect(pontos_combinados)
                x, y = max(0, x), max(0, y) # A Trava de Segurança!
                
                for roi in rois_atuais:
                    cv2.polylines(imagem_tela, [roi], isClosed=True, color=(255, 0, 0), thickness=3)
                
                # ESTÁGIO 1: O VIGIA OLHA A PISTA
                resultados_vigia = modelo_vigia(imagem, verbose=False)
                infracao_detectada = False
                
                for box in resultados_vigia[0].boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    classe_id = int(box.cls[0])
                    
                    if classe_id in [2, 5, 7]: # Carro, Ônibus, Caminhão
                        centro_x = int((x1 + x2) / 2)
                        centro_y = int((y1 + y2) / 2)
                        
                        dentro_da_faixa = any(cv2.pointPolygonTest(roi, (centro_x, centro_y), False) >= 0 for roi in rois_atuais)
                        
                        if dentro_da_faixa:
                            # Se for Ônibus (ID 5), isenta na hora
                            if classe_id == 5:
                                cv2.rectangle(imagem_tela, (x1, y1), (x2, y2), (255, 255, 0), 2) # Ciano para Ônibus Permitido
                                cv2.putText(imagem_tela, "ONIBUS OK", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                                continue

                            # Recorta o carro suspeito para análise
                            veiculo_suspeito = imagem[y1:y2, x1:x2]
                            
                            # ESTÁGIO 2: O AUDITOR ANALISA O RECORTE
                            resultados_auditor = modelo_auditor(veiculo_suspeito, verbose=False)
                            
                            # Se o auditor achou alguma coisa (Taxi ou Giroflex), o len(boxes) será maior que 0
                            if len(resultados_auditor[0].boxes) > 0:
                                cv2.rectangle(imagem_tela, (x1, y1), (x2, y2), (255, 165, 0), 2) # Laranja para Autorizados
                                cv2.putText(imagem_tela, "AUTORIZADO", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 2)
                            else:
                                # Não é ônibus, não tem letreiro e não tem sirene? MULTA!
                                infracao_detectada = True
                                cv2.rectangle(imagem_tela, (x1, y1), (x2, y2), (0, 0, 255), 3) # Vermelho (Infrator)
                                cv2.putText(imagem_tela, "INFRATOR!", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

                cv2.imshow(f"Monitor - {cam['nome']}", cv2.resize(imagem_tela, (960, 540)))
                
                # Só salva a foto se for um infrator real
                if infracao_detectada:
                    mascara = np.zeros(imagem.shape[:2], dtype=np.uint8)
                    for roi in rois_atuais:
                        cv2.fillPoly(mascara, [roi], 255)
                        
                    imagem_isolada = cv2.bitwise_and(imagem, imagem, mask=mascara)
                    imagem_final = imagem_isolada[y:y+h, x:x+w]
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    cv2.imwrite(f"{pasta_multas}/INFRACAO_{cam['nome']}_{timestamp}.jpg", imagem_final)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🚨 INFRATOR DETECTADO na {cam['nome']}! Multa salva.")

    except Exception as e:
        print(f"Erro no loop principal: {e}")
        
    tecla = cv2.waitKey(30000) & 0xFF
    if tecla == ord('q'):
        cv2.destroyAllWindows()
        break