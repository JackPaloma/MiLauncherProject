import os

# Constantes del proyecto
ARCHIVO_DATOS = "mis_apps.json"
ARCHIVO_CONFIG = "config.json"
CARPETA_ICONOS = "iconos_extraidos"

# Crear carpeta de iconos si no existe al abrir el programa
if not os.path.exists(CARPETA_ICONOS):
    os.makedirs(CARPETA_ICONOS)