import cv2
import os

def capturar_foto(carnet):
    """
    Abre la cámara web y permite capturar una foto al presionar 'Espacio'.
    Guarda la imagen como 'fotos/carnet_XXX.jpg' y devuelve la ruta.
    """
    ruta_base = os.path.join(os.path.dirname(__file__), '..', 'fotos')
    if not os.path.exists(ruta_base):
        os.makedirs(ruta_base)

    cap = cv2.VideoCapture(0)  # 0 = webcam integrada
    if not cap.isOpened():
        print("Error: No se pudo acceder a la cámara")
        return None

    print("Presiona ESPACIO para capturar la foto, ESC para cancelar")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow('Captura de Rostro - Presiona ESPACIO', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == 32:  # Espacio
            ruta_guardar = os.path.join(ruta_base, f"carnet_{carnet}.jpg")
            cv2.imwrite(ruta_guardar, frame)
            print(f"Foto guardada en {ruta_guardar}")
            cap.release()
            cv2.destroyAllWindows()
            return ruta_guardar
        elif key == 27:  # ESC
            break

    cap.release()
    cv2.destroyAllWindows()
    return None