import cv2
import numpy as np
from ultralytics import YOLO

# 1. Carrega o modelo YOLOv8 (ele vai baixar um arquivo 'yolov8n.pt' sozinho na primeira vez)
modelo = YOLO('yolov8n.pt')

# 2. Carrega a foto da Terceira Ponte (garanta que essa foto está na mesma pasta!)
imagem = cv2.imread('teste_ponte.jpg')

# Verificação de segurança: checa se a imagem foi carregada
if imagem is None:
    print("ERRO: Não consegui achar o arquivo 'teste_ponte.jpg'. Ele está na pasta certa?")
    exit()

# 3. Define o Polígono da Faixa Exclusiva (ROI)
# Você precisará alterar esses números depois para encaixar exatamente na faixa da SUA foto.
# O formato é [X, Y] de cada ponta do polígono.
# Coordenadas ajustadas para a extrema direita da pista
roi_pontos = np.array([
    [1250, 450],  # Canto superior esquerdo (linha pontilhada da faixa direita)
    [1400, 450],  # Canto superior direito (mureta da direita lá no fundo)
    [1850, 1000],  # Canto inferior direito (mureta da direita mais perto)
    [1600, 1000]   # Canto inferior esquerdo (linha pontilhada mais perto)
], np.int32)


# 4. Roda a inteligência artificial na foto
resultados = modelo(imagem)

infracoes = 0

for box in resultados[0].boxes:
    # Coordenadas do veículo detectado
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    classe_id = int(box.cls[0])
    
    # Classes no YOLO: 2 = carro, 7 = caminhão
    # Ignoramos motos (3) e ônibus (5) porque eles têm permissão para usar a faixa!
    if classe_id in [2, 7]:
        
        # Calcula o meio geométrico do veículo
        centro_x = int((x1 + x2) / 2)
        centro_y = int((y1 + y2) / 2)
        
        # A lógica de negócio: O meio do veículo está dentro do polígono desenhado?
        dentro_da_faixa = cv2.pointPolygonTest(roi_pontos, (centro_x, centro_y), False)
        
        if dentro_da_faixa >= 0:
            infracoes += 1
            # Caixa VERMELHA para invasores
            cv2.rectangle(imagem, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(imagem, "INFRACAO", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        else:
            # Caixa VERDE para quem está na faixa certa
            cv2.rectangle(imagem, (x1, y1), (x2, y2), (0, 255, 0), 2)

# Desenha a linha azul da nossa área de fiscalização para visualizarmos
cv2.polylines(imagem, [roi_pontos], isClosed=True, color=(255, 0, 0), thickness=3)

# Exibe a imagem final na tela
print(f"Total de infrações detectadas nesta foto: {infracoes}")
cv2.imshow("Auditoria Terceira Ponte", imagem)

# O programa espera você apertar qualquer tecla para fechar a janela
cv2.waitKey(0)
cv2.destroyAllWindows()