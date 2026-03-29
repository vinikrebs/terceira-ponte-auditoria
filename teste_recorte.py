import cv2
import numpy as np
import requests

# 1. Configurações da API
URL_CAMERA = "https://terceiraponte.ceturb.es.gov.br/api/imagem/Descida_VilaVelha" 
TOKEN_API = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJodHRwOi8vc2NoZW1hcy54bWxzb2FwLm9yZy93cy8yMDA1LzA1L2lkZW50aXR5L2NsYWltcy9uYW1lIjoiUHVibGljQWNjZXNzIiwiaHR0cDovL3NjaGVtYXMubWljcm9zb2Z0LmNvbS93cy8yMDA4LzA2L2lkZW50aXR5L2NsYWltcy9yb2xlIjoiUHVibGljIiwiZXhwIjoxNzcyNDkxODI2LCJpc3MiOiJ0ZXJjZWlyYXBvbnRlLmNldHVyYi5lcy5nb3YuYnIifQ.bglrnku1DsYjSLDAxdG1Wo4sZvCaQg5oWt0twR6OwDs"

headers_api = {
    "Authorization": f"Bearer {TOKEN_API}",
    "Accept": "*/*",
    "User-Agent": "Mozilla/5.0"
}

# 2. As suas coordenadas originais
roi_pontos = np.array([
    [1250, 450],  # Canto superior esquerdo (linha pontilhada da faixa direita)
    [1400, 450],  # Canto superior direito (mureta da direita lá no fundo)
    [1850, 1000],  # Canto inferior direito (mureta da direita mais perto)
    [1600, 1000]   # Canto inferior esquerdo (linha pontilhada mais perto)
], np.int32)

print("Baixando foto e aplicando Máscara de Bits...")
resposta = requests.get(URL_CAMERA, headers=headers_api, timeout=10)

if resposta.status_code == 200:
    image_array = np.asarray(bytearray(resposta.content), dtype=np.uint8)
    imagem = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    
    # ==========================================
    # A MÁGICA DA MÁSCARA (Nível Pleno)
    # ==========================================
    # 1. Cria uma tela totalmente preta do exato tamanho da foto
    mascara = np.zeros(imagem.shape[:2], dtype=np.uint8)
    
    # 2. Pinta de BRANCO apenas a área de dentro do seu polígono azul
    cv2.fillPoly(mascara, [roi_pontos], 255)
    
    # 3. Funde a foto real com a máscara. O que é branco na máscara aparece, o que é preto some!
    imagem_isolada = cv2.bitwise_and(imagem, imagem, mask=mascara)
    
    # 4. Agora sim, fazemos o recorte retangular na imagem que já está com o fundo apagado
    x, y, w, h = cv2.boundingRect(roi_pontos)
    imagem_final_recortada = imagem_isolada[y:y+h, x:x+w]
    
    # Mostra a imagem inteira com o fundo apagado (para você entender o processo)
    cv2.imshow("1. Imagem com a Mascara", cv2.resize(imagem_isolada, (960, 540)))
    
    # Mostra exatamente o que será salvo no seu dataset!
    cv2.imshow("2. O Recorte Perfeito que sera Salvo", imagem_final_recortada)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print(f"Erro no site. Status Code: {resposta.status_code}")