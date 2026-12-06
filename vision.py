"""Aplicación CLI OpenCV. Ejemplo: python vision.py data/imagenes/legible/doc_000.png."""
import argparse
import json
from pathlib import Path
import cv2

def process(path, output):
    path=Path(path)
    if not path.is_file() or path.stat().st_size>5*1024*1024:
        raise ValueError("Imagen inexistente o de más de 5 MB.")
    image=cv2.imread(str(path))
    if image is None:
        raise ValueError("Formato de imagen no admitido.")
    if image.shape[0]*image.shape[1]>25_000_000:
        raise ValueError("Resolución excesiva para esta demostración.")
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    sharp=float(cv2.Laplacian(gray,cv2.CV_64F).var())
    binary=cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY,31,11)
    if not cv2.imwrite(str(output),binary):
        raise ValueError("No se pudo escribir la imagen de salida.")
    return {"varianza_laplaciano":sharp,"umbral_demo":80,
            "advertencia":"revisar_captura" if sharp<80 else "nitidez_aparente",
            "limite":"No hace OCR ni verifica autenticidad o requisitos."}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("imagen")
    parser.add_argument("--salida",default="documento_procesado.png")
    args=parser.parse_args()
    print(json.dumps(process(args.imagen,args.salida),indent=2))
