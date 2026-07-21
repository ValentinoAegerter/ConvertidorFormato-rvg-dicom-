import os
import sys
import pydicom
import numpy as np
from PIL import Image

print("==================================================")
print("      CONVERTIDOR DE RADIOGRAFÍAS RVG A JPG       ")
print("==================================================\n")

# Solicitar rutas dinámicamente al usuario
print("Por favor, ingresá las rutas de las carpetas.")
print("(Podés arrastrar la carpeta directamente desde el explorador de archivos a esta ventana)\n")

carpeta_origen = input("1. Arrastrá o pegá la carpeta de ORIGEN (donde están los .rvg):\n> ").strip('"').strip("'")
carpeta_destino = input("\n2. Arrastrá o pegá la carpeta de DESTINO (donde querés guardar los .jpg):\n> ").strip('"').strip("'")

# Validar que la carpeta de origen exista
if not os.path.exists(carpeta_origen):
    print(f"\n❌ Error: La carpeta de origen '{carpeta_origen}' no existe o no se encuentra.")
    input("\nPresioná Enter para salir...")
    sys.exit()

# Crear carpeta de destino si no existe
os.makedirs(carpeta_destino, exist_ok=True)
archivos_procesados = 0
archivos_omitidos = 0

print("\nIniciando conversión de archivos RVG...\n")

try:
    lista_archivos = os.listdir(carpeta_origen)
except Exception as e:
    print(f"❌ Error al acceder a la carpeta de origen: {e}")
    input("\nPresioná Enter para salir...")
    sys.exit()

for archivo in lista_archivos:
    # Procesar solo archivos con extensión .rvg (insensible a mayúsculas/minúsculas)
    if archivo.lower().endswith(".rvg"):
        ruta_completa = os.path.join(carpeta_origen, archivo)
        
        if os.path.isfile(ruta_completa):
            try:
                # Leer el archivo médico forzando la lectura de la cabecera
                dicom_data = pydicom.dcmread(ruta_completa, force=True)
                
                # Extraer los píxeles (usa pylibjpeg internamente)
                pixeles = dicom_data.pixel_array
                
                # Normalizar los valores de la imagen a un rango de 8 bits (0-255)
                imagen_normalizada = (np.maximum(pixeles, 0) / pixeles.max()) * 255.0
                imagen_uint8 = np.uint8(imagen_normalizada)
                
                # Crear y guardar la imagen en formato JPG
                img = Image.fromarray(imagen_uint8)
                nombre_sin_ext = os.path.splitext(archivo)[0]
                ruta_guardado = os.path.join(carpeta_destino, f"{nombre_sin_ext}.jpg")
                img.save(ruta_guardado, quality=95)
                
                print(f"✅ Convertido con éxito: {archivo}")
                archivos_procesados += 1
                
            except Exception as e:
                print(f"❌ Omitido: {archivo}. Detalle: {e}")
                archivos_omitidos += 1

print("\n==================================================")
print("¡Proceso finalizado!")
print(f"Radiografías convertidas con éxito: {archivos_procesados}")
if archivos_omitidos > 0:
    print(f"Archivos omitidos o con error: {archivos_omitidos}")
print("==================================================")

# Evita que la ventana de la consola se cierre inmediatamente al terminar en el .exe
input("\nPresioná Enter para salir...")