"""
Sistema de asistencia automatizada con reconocimiento facial
Proyecto que usa DeepFace para reconocer rostros y registrar asistencia en un CSV.

Uso:
    python attendance.py --image ruta/a/foto.jpg
    python attendance.py --captures            (procesa todas las imagenes en captures/)
    python attendance.py --webcam               (toma una foto con la camara y la procesa)
"""

import os
import argparse
from datetime import datetime

import pandas as pd
from deepface import DeepFace

KNOWN_FACES_DIR = "known_faces"
CAPTURES_DIR = "captures"
ATTENDANCE_FILE = "attendance.csv"


def _ensure_attendance_file():
    if not os.path.exists(ATTENDANCE_FILE):
        df = pd.DataFrame(columns=["nombre", "fecha", "hora"])
        df.to_csv(ATTENDANCE_FILE, index=False)


def _ya_tiene_asistencia_hoy(nombre, fecha):
    df = pd.read_csv(ATTENDANCE_FILE)
    return ((df["nombre"] == nombre) & (df["fecha"] == fecha)).any()


def registrar_asistencia(nombre):
    """Agrega una fila al CSV de asistencia si la persona no ha sido registrada hoy."""
    _ensure_attendance_file()
    ahora = datetime.now()
    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    if _ya_tiene_asistencia_hoy(nombre, fecha):
        print(f"[INFO] {nombre} ya tiene asistencia registrada hoy ({fecha}).")
        return

    df = pd.read_csv(ATTENDANCE_FILE)
    nueva_fila = pd.DataFrame([{"nombre": nombre, "fecha": fecha, "hora": hora}])
    df = pd.concat([df, nueva_fila], ignore_index=True)
    df.to_csv(ATTENDANCE_FILE, index=False)
    print(f"[OK] Asistencia registrada: {nombre} - {fecha} {hora}")


def reconocer_rostro(imagen_path):
    """
    Usa DeepFace.find para comparar la imagen recibida contra la base de datos
    de rostros conocidos (known_faces/<nombre>/*.jpg) y regresa el nombre
    de la persona reconocida, o None si no hubo coincidencia.
    """
    try:
        resultados = DeepFace.find(
            img_path=imagen_path,
            db_path=KNOWN_FACES_DIR,
            enforce_detection=False,
            silent=True,
        )
    except Exception as e:
        print(f"[ERROR] No se pudo procesar la imagen {imagen_path}: {e}")
        return None

    # DeepFace.find regresa una lista de DataFrames (uno por rostro detectado)
    if not resultados or resultados[0].empty:
        print(f"[INFO] No se reconocio ningun rostro conocido en {imagen_path}")
        return None

    mejor_match = resultados[0].iloc[0]
    ruta_identidad = mejor_match["identity"]

    # known_faces/<nombre>/foto1.jpg -> extraemos <nombre>
    nombre = os.path.basename(os.path.dirname(ruta_identidad))
    return nombre


def procesar_imagen(imagen_path):
    print(f"\n[INFO] Procesando: {imagen_path}")
    nombre = reconocer_rostro(imagen_path)
    if nombre:
        registrar_asistencia(nombre)
    else:
        print("[INFO] Persona no reconocida, no se registra asistencia.")


def procesar_carpeta_captures():
    if not os.path.isdir(CAPTURES_DIR) or not os.listdir(CAPTURES_DIR):
        print(f"[AVISO] La carpeta '{CAPTURES_DIR}' esta vacia. Agrega imagenes de prueba ahi.")
        return
    for archivo in os.listdir(CAPTURES_DIR):
        if archivo.lower().endswith((".jpg", ".jpeg", ".png")):
            procesar_imagen(os.path.join(CAPTURES_DIR, archivo))


def tomar_foto_webcam():
    import cv2

    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    cam.release()

    if not ret:
        print("[ERROR] No se pudo acceder a la camara.")
        return None

    os.makedirs(CAPTURES_DIR, exist_ok=True)
    ruta = os.path.join(CAPTURES_DIR, f"captura_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
    cv2.imwrite(ruta, frame)
    print(f"[INFO] Foto capturada: {ruta}")
    return ruta


def main():
    parser = argparse.ArgumentParser(description="Sistema de asistencia con reconocimiento facial")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--image", help="Ruta a una imagen individual a procesar")
    grupo.add_argument("--captures", action="store_true", help="Procesa todas las imagenes en captures/")
    grupo.add_argument("--webcam", action="store_true", help="Toma una foto con la camara y la procesa")
    args = parser.parse_args()

    _ensure_attendance_file()

    if args.image:
        procesar_imagen(args.image)
    elif args.captures:
        procesar_carpeta_captures()
    elif args.webcam:
        ruta = tomar_foto_webcam()
        if ruta:
            procesar_imagen(ruta)


if __name__ == "__main__":
    main()
