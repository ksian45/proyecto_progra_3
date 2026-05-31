import cv2
import os
import numpy as np

def entrenar_modelo_lbph():
    """
    Lee todas las fotos de la carpeta 'fotos/' y entrena un modelo LBPH.
    El nombre del archivo debe ser 'carnet_XXXXX.jpg'.
    Devuelve el modelo entrenado y un diccionario {etiqueta: carnet}.
    """
    ruta_fotos = os.path.join(os.path.dirname(__file__), '..', 'fotos')
    if not os.path.exists(ruta_fotos):
        print("No hay fotos para entrenar")
        return None, None

    reconocedor = cv2.face.LBPHFaceRecognizer_create()
    rostros = []
    etiquetas = []
    etiqueta_a_carnet = {}
    carnet_a_etiqueta = {}
    etiqueta_actual = 0

    for archivo in os.listdir(ruta_fotos):
        if archivo.endswith('.jpg') and archivo.startswith('carnet_'):
            carnet = archivo.replace('carnet_', '').replace('.jpg', '')
            ruta = os.path.join(ruta_fotos, archivo)
            imagen = cv2.imread(ruta, cv2.IMREAD_GRAYSCALE)
            if imagen is not None:
                # Detectar rostro en la foto (para entrenar solo con la cara)
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                caras = face_cascade.detectMultiScale(imagen, 1.1, 5)
                if len(caras) == 1:
                    (x, y, w, h) = caras[0]
                    rostro = imagen[y:y+h, x:x+w]
                    rostro = cv2.resize(rostro, (200, 200))
                    rostros.append(rostro)
                    if carnet not in carnet_a_etiqueta:
                        carnet_a_etiqueta[carnet] = etiqueta_actual
                        etiqueta_a_carnet[etiqueta_actual] = carnet
                        etiqueta_actual += 1
                    etiquetas.append(carnet_a_etiqueta[carnet])
                else:
                    # Si no detecta cara, usar imagen completa
                    rostros.append(cv2.resize(imagen, (200, 200)))
                    if carnet not in carnet_a_etiqueta:
                        carnet_a_etiqueta[carnet] = etiqueta_actual
                        etiqueta_a_carnet[etiqueta_actual] = carnet
                        etiqueta_actual += 1
                    etiquetas.append(carnet_a_etiqueta[carnet])

    if rostros:
        reconocedor.train(rostros, np.array(etiquetas))
        return reconocedor, etiqueta_a_carnet
    else:
        return None, None

def reconocer_rostro(frame, modelo, etiqueta_a_carnet):
    """
    Devuelve una lista de diccionarios con información de cada rostro detectado:
    [
        {
            'carnet': '20250001' o None si no reconocido,
            'nombre': 'Juan Pérez' o None,
            'rect': (x, y, w, h),
            'restringido': bool (True si está en lista negra, solo si carnet no es None)
        },
        ...
    ]
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    caras = face_cascade.detectMultiScale(gray, 1.1, 5)

    resultados = []
    for (x, y, w, h) in caras:
        rostro = gray[y:y+h, x:x+w]
        rostro = cv2.resize(rostro, (200, 200))
        etiqueta, confianza = modelo.predict(rostro)
        if confianza < 60:  # umbral de confianza
            carnet = etiqueta_a_carnet.get(etiqueta)
            if carnet:
                # El nombre se obtendrá desde el árbol en el script que lo usa
                resultados.append({'carnet': carnet, 'nombre': None, 'rect': (x, y, w, h), 'restringido': False})
            else:
                resultados.append({'carnet': None, 'nombre': None, 'rect': (x, y, w, h)})
        else:
            resultados.append({'carnet': None, 'nombre': None, 'rect': (x, y, w, h)})
    return resultados