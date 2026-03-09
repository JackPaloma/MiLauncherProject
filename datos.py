import os
import json
import shutil
from configuracion import ARCHIVO_DATOS, ARCHIVO_CONFIG, CARPETA_ICONOS

class GestorDatos:
    def __init__(self):
        self.apps = self.cargar_apps()
        self.tamano_icono = self.cargar_configuracion()

    def cargar_configuracion(self):
        if os.path.exists(ARCHIVO_CONFIG):
            try:
                with open(ARCHIVO_CONFIG, "r", encoding="utf-8") as f:
                    return json.load(f).get("tamano_icono", 80)
            except:
                pass
        return 80

    def guardar_configuracion(self, nuevo_tamano):
        self.tamano_icono = nuevo_tamano
        try:
            with open(ARCHIVO_CONFIG, "w", encoding="utf-8") as f:
                json.dump({"tamano_icono": self.tamano_icono}, f)
        except Exception as e:
            print(f"Error al guardar config: {e}")

    def cargar_apps(self):
        if os.path.exists(ARCHIVO_DATOS):
            with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def guardar_apps(self):
        with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
            json.dump(self.apps, f, indent=4)

    def agregar_app(self, nombre, ruta, imagen):
        self.apps.append({"nombre": nombre, "ruta": ruta, "imagen": imagen})
        self.guardar_apps()

    def eliminar_app(self, indice):
        if 0 <= indice < len(self.apps):
            del self.apps[indice]
            self.guardar_apps()

    def renombrar_app(self, indice, nuevo_nombre):
        if 0 <= indice < len(self.apps) and nuevo_nombre.strip():
            self.apps[indice]["nombre"] = nuevo_nombre.strip()
            self.guardar_apps()

    def cambiar_imagen(self, indice, ruta_img):
        if 0 <= indice < len(self.apps) and ruta_img:
            nombre_app = self.apps[indice]["nombre"]
            extension = os.path.splitext(ruta_img)[1]
            destino = os.path.join(CARPETA_ICONOS, f"custom_{nombre_app}{extension}")
            shutil.copy(ruta_img, destino)
            
            self.apps[indice]["imagen"] = destino
            self.guardar_apps()