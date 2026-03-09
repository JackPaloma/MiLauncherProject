import os
import win32com.client
from icoextract import IconExtractor
import shutil
import ctypes
from configuracion import CARPETA_ICONOS

class GestorSistema:
    @staticmethod
    def ejecutar_app(ruta):
        try:
            os.startfile(ruta) 
        except Exception as e:
            print(f"Error al abrir: {e}")

    @staticmethod
    def ejecutar_como_admin(ruta):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", ruta, None, None, 1)
        except Exception as e:
            print(f"Cancelado o error de administrador: {e}")

    @staticmethod
    def extraer_icono(ruta_exe, nombre_app):
        ruta_icono = os.path.join(CARPETA_ICONOS, f"{nombre_app}.ico")
        try:
            extractor = IconExtractor(ruta_exe)
            extractor.export_icon(ruta_icono)
            return ruta_icono
        except:
            return None

    @staticmethod
    def procesar_acceso_directo(ruta_lnk, nombre_app):
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(ruta_lnk)
        ruta_icono_final = None
        ruta_icono_lnk = shortcut.IconLocation

        if ruta_icono_lnk:
            ruta_archivo_icono = ruta_icono_lnk.split(',')[0].strip()
            if os.path.exists(ruta_archivo_icono):
                if ruta_archivo_icono.lower().endswith('.ico'):
                    destino = os.path.join(CARPETA_ICONOS, f"{nombre_app}.ico")
                    shutil.copy(ruta_archivo_icono, destino)
                    ruta_icono_final = destino
                elif ruta_archivo_icono.lower().endswith('.exe'):
                    ruta_icono_final = GestorSistema.extraer_icono(ruta_archivo_icono, nombre_app)

        if not ruta_icono_final:
            ruta_exe = shortcut.Targetpath
            if ruta_exe and os.path.exists(ruta_exe):
                ruta_icono_final = GestorSistema.extraer_icono(ruta_exe, nombre_app)
        
        return ruta_lnk, ruta_icono_final