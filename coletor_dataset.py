import cv2
import numpy as np
import requests
from datetime import datetime
import os
from ultralytics import YOLO
from playwright.sync_api import sync_playwright 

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
pasta_dataset = "dataset_taxis_recortados"
os.makedirs(pasta_dataset, exist_ok=True)

TOKEN_API = pegar_novo_token()
if not TOKEN_API: exit()

headers_api = {
    "Authorization": f"Bearer {TOKEN_API}",
    "Accept": "*/*",
    "User-Agent": "Mozilla/5.0"
}

print("Carregando o modelo YOLOv8...")
modelo = YOLO('yolov8n.pt')

# ==========================================
# 3. DICIONÁRIO MULTI-CÂMERA E MULTI-FAIXA
# ==========================================
# Agora a chave é "rois" (uma lista com 2 polígonos para cada câmera)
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

print("Iniciando a Coleta Matadora (4 Faixas simultâneas)! (Aperte 'q' nas janelas para fechar)")

# ==========================================
# 4. O LOOP PRINCIPAL
# ==========================================
while True:
    try:
        for cam in lista_cameras:
            resposta = requests.get(cam["url"], headers=headers_api, timeout=10)
            
            if resposta.status_code == 401:
                print(f"Token expirou na {cam['nome']}!")
                TOKEN_API = pegar_novo_token()
                if TOKEN_API: 
                    headers_api["Authorization"] = f"Bearer {TOKEN_API}"
                    break 
                    
            elif resposta.status_code == 200:
                image_array = np.asarray(bytearray(resposta.content), dtype=np.uint8)
                imagem = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                
                imagem_tela = imagem.copy()
                rois_atuais = cam["rois"]
                
                # Junta as duas faixas da câmera atual para criar o quadrado de recorte
                pontos_combinados = np.concatenate(rois_atuais)
                x, y, w, h = cv2.boundingRect(pontos_combinados)
                
                # Desenha os DOIS polígonos azuis na tela desta câmera
                for roi in rois_atuais:
                    cv2.polylines(imagem_tela, [roi], isClosed=True, color=(255, 0, 0), thickness=3)
                
                resultados = modelo(imagem, verbose=False)
                tem_carro_na_faixa = False
                
                for box in resultados[0].boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    classe_id = int(box.cls[0])
                    
                    if classe_id in [2, 5, 7]: # Carro, Ônibus e Caminhão (Sem motos)
                        centro_x = int((x1 + x2) / 2)
                        centro_y = int((y1 + y2) / 2)
                        
                        # Verifica se o carro está na direita OU na esquerda desta câmera
                        dentro_de_alguma_faixa = False
                        for roi in rois_atuais:
                            if cv2.pointPolygonTest(roi, (centro_x, centro_y), False) >= 0:
                                dentro_de_alguma_faixa = True
                                break # Achou em uma, não precisa checar a outra
                        
                        if dentro_de_alguma_faixa:
                            tem_carro_na_faixa = True
                            cv2.rectangle(imagem_tela, (x1, y1), (x2, y2), (0, 0, 255), 3) # Alvo (Vermelho)
                            cv2.circle(imagem_tela, (centro_x, centro_y), 5, (0, 0, 255), -1)
                        else:
                            cv2.rectangle(imagem_tela, (x1, y1), (x2, y2), (0, 255, 0), 2) # Limpo (Verde)
                            cv2.circle(imagem_tela, (centro_x, centro_y), 5, (0, 255, 0), -1)
                
                # Mostra a janela com o nome da câmera
                cv2.imshow(f"Monitor - {cam['nome']}", cv2.resize(imagem_tela, (960, 540)))
                
                # ==========================================
                # SALVA OU DESCARTA (MÁSCARA DUPLA)
                # ==========================================
                if tem_carro_na_faixa:
                    mascara = np.zeros(imagem.shape[:2], dtype=np.uint8)
                    
                    # Pinta as duas faixas de branco na máscara
                    for roi in rois_atuais:
                        cv2.fillPoly(mascara, [roi], 255)
                        
                    imagem_isolada = cv2.bitwise_and(imagem, imagem, mask=mascara)
                    imagem_final_recortada = imagem_isolada[y:y+h, x:x+w]
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    nome_arquivo = f"{pasta_dataset}/{cam['nome']}_{timestamp}.jpg"
                    cv2.imwrite(nome_arquivo, imagem_final_recortada)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🚗 ALVO na {cam['nome']}! Foto salva.")
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Pistas vazias na {cam['nome']}.")

    except Exception as e:
        print(f"Erro no loop principal: {e}")
        
    tecla = cv2.waitKey(30000) & 0xFF
    if tecla == ord('q'):
        print("🛑 Encerrando o sistema...")
        cv2.destroyAllWindows()
        break