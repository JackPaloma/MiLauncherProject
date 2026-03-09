import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image, ImageDraw # <-- NUEVO: ImageDraw para redondear las imágenes
import os
import sys
import warnings

from sistema import GestorSistema
from datos import GestorDatos

warnings.filterwarnings('ignore', category=UserWarning, message='Image was not the expected size')
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MiLauncher(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)
        
        self.title("Lanzador de Aplicaciones")
        self.geometry("1100x700")
        
        self.datos = GestorDatos() 
        self.menu_actual = None 
        self.iconos_widgets = []
        self.tarjetas_widgets = []

        self.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        self.bind("<Button-1>", self.clic_general)

        # Registro para Drag & Drop
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.evento_arrastrar_soltar)
        # --- NUEVO: Eventos visuales para cuando el archivo entra y sale de la ventana ---
        self.dnd_bind('<<DragEnter>>', self.evento_drag_entrar)
        self.dnd_bind('<<DragLeave>>', self.evento_drag_salir)

        self.crear_barra_superior()
        self.crear_area_cuadricula()
        
        # Guardamos el color original del fondo para poder restaurarlo
        self.color_fondo_original = self.scroll_frame.cget("fg_color")
        
        self.actualizar_interfaz()

    def cerrar_aplicacion(self):
        self.quit()      
        self.destroy()   
        sys.exit(0)

    # --- NUEVAS FUNCIONES: Feedback visual de arrastrar y soltar ---
    def evento_drag_entrar(self, event):
        """Ilumina el fondo cuando pasas un archivo por encima"""
        self.scroll_frame.configure(fg_color="#2a3b4c") # Un azul oscuro muy elegante

    def evento_drag_salir(self, event):
        """Restaura el fondo si te arrepientes y sacas el archivo"""
        self.scroll_frame.configure(fg_color=self.color_fondo_original)

    def evento_arrastrar_soltar(self, event):
        """Procesa el archivo y restaura el color de fondo"""
        self.evento_drag_salir(event) # Apagamos la iluminación
        
        archivos_arrastrados = self.tk.splitlist(event.data)
        for ruta_archivo in archivos_arrastrados:
            if ruta_archivo.lower().endswith(('.exe', '.lnk')):
                nombre = os.path.basename(ruta_archivo).split('.')[0].capitalize()
                
                if ruta_archivo.lower().endswith('.lnk'):
                    ruta_ejecucion, ruta_icono = GestorSistema.procesar_acceso_directo(ruta_archivo, nombre)
                else:
                    ruta_ejecucion = ruta_archivo
                    ruta_icono = GestorSistema.extraer_icono(ruta_archivo, nombre)

                self.datos.agregar_app(nombre, ruta_ejecucion, ruta_icono)
                
        self.actualizar_interfaz()
    # ---------------------------------------------------------------

    def crear_barra_superior(self):
        self.top_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.top_frame.pack(pady=20, padx=20, fill="x")

        self.lbl_titulo = ctk.CTkLabel(self.top_frame, text="Mi Biblioteca", font=("Arial", 24, "bold"))
        self.lbl_titulo.pack(side="left", padx=(0, 15))

        self.entry_buscar = ctk.CTkEntry(self.top_frame, placeholder_text="🔍 Buscar app...", width=200)
        self.entry_buscar.pack(side="left", padx=15)
        self.entry_buscar.bind("<KeyRelease>", self.evento_filtrar_apps)

        self.slider_tamano = ctk.CTkSlider(self.top_frame, from_=50, to=250, width=150, command=self.evento_cambiar_tamano)
        self.slider_tamano.set(self.datos.tamano_icono)
        self.slider_tamano.pack(side="left", padx=15)

        self.btn_añadir = ctk.CTkButton(self.top_frame, text="+ Añadir Nueva App", command=self.evento_añadir_app)
        self.btn_añadir.pack(side="right")

    def crear_area_cuadricula(self):
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def clic_general(self, event=None):
        if self.menu_actual and self.menu_actual.winfo_exists():
            x, y = self.winfo_pointerx(), self.winfo_pointery()
            mx, my = self.menu_actual.winfo_rootx(), self.menu_actual.winfo_rooty()
            mw, mh = self.menu_actual.winfo_width(), self.menu_actual.winfo_height()
            if not (mx <= x <= mx + mw and my <= y <= my + mh):
                self.menu_actual.destroy()

    def evento_filtrar_apps(self, event=None):
        termino = self.entry_buscar.get().lower()
        self.actualizar_interfaz(filtro=termino)

    def evento_cambiar_tamano(self, valor):
        nuevo_tamano = int(valor)
        self.datos.guardar_configuracion(nuevo_tamano)
        self.evento_filtrar_apps() 

    def evento_añadir_app(self):
        ruta_archivo = filedialog.askopenfilename(
            title="Selecciona la aplicación o acceso directo", 
            filetypes=[("Aplicaciones y Accesos", "*.exe;*.lnk")]
        )
        if not ruta_archivo: return

        nombre = os.path.basename(ruta_archivo).split('.')[0].capitalize()
        
        if ruta_archivo.lower().endswith('.lnk'):
            ruta_ejecucion, ruta_icono = GestorSistema.procesar_acceso_directo(ruta_archivo, nombre)
        else:
            ruta_ejecucion = ruta_archivo
            ruta_icono = GestorSistema.extraer_icono(ruta_archivo, nombre)

        self.datos.agregar_app(nombre, ruta_ejecucion, ruta_icono)
        self.actualizar_interfaz()

    def evento_seleccionar_app(self, event, indice_widget):
        for frame_icono in self.iconos_widgets:
            color_fondo = frame_icono.master.cget("fg_color")
            frame_icono.configure(border_color=color_fondo)
        if 0 <= indice_widget < len(self.iconos_widgets):
            self.iconos_widgets[indice_widget].configure(border_color="#3a7ebf")

    def evento_doble_clic(self, event, ruta):
        GestorSistema.ejecutar_app(ruta)

    def mostrar_menu_contextual(self, event, indice_widget, indice_real, ruta):
        self.evento_seleccionar_app(event, indice_widget)

        if self.menu_actual and self.menu_actual.winfo_exists():
            self.menu_actual.destroy()

        self.menu_actual = ctk.CTkToplevel(self)
        self.menu_actual.overrideredirect(True)
        self.menu_actual.attributes("-topmost", True)
        self.menu_actual.geometry(f"+{self.winfo_pointerx()}+{self.winfo_pointery()}")

        frame_menu = ctk.CTkFrame(self.menu_actual, corner_radius=8, fg_color="#2b2b2b", border_width=1, border_color="#3b3b3b")
        frame_menu.pack(fill="both", expand=True)

        ctk.CTkButton(frame_menu, text="🛡️ Ejecutar como Admin", fg_color="transparent", hover_color="#3b3b3b", anchor="w", width=200,
                      command=lambda: [self.menu_actual.destroy(), GestorSistema.ejecutar_como_admin(ruta)]).pack(fill="x", padx=4, pady=(4, 2))

        ctk.CTkButton(frame_menu, text="🖼️ Cambiar Imagen", fg_color="transparent", hover_color="#3b3b3b", anchor="w", width=200,
                      command=lambda: [self.menu_actual.destroy(), self.cambiar_imagen_ui(indice_real)]).pack(fill="x", padx=4, pady=2)

        ctk.CTkButton(frame_menu, text="✏️ Renombrar", fg_color="transparent", hover_color="#3b3b3b", anchor="w", width=200,
                      command=lambda: [self.menu_actual.destroy(), self.renombrar_ui(indice_real)]).pack(fill="x", padx=4, pady=2)

        ctk.CTkButton(frame_menu, text="🗑️ Eliminar", fg_color="transparent", text_color="#e74c3c", hover_color="#3b3b3b", anchor="w", width=200,
                      command=lambda: [self.menu_actual.destroy(), self.datos.eliminar_app(indice_real), self.evento_filtrar_apps()]).pack(fill="x", padx=4, pady=(2, 4))
        
        self.menu_actual.focus_set()

    def renombrar_ui(self, indice_real):
        app_actual = self.datos.apps[indice_real]
        
        dialogo = ctk.CTkToplevel(self)
        dialogo.title("Renombrar App")
        dialogo.geometry("350x160")
        dialogo.attributes("-topmost", True) 
        dialogo.grab_set() 
        
        x = self.winfo_x() + (self.winfo_width() // 2) - (350 // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (160 // 2)
        dialogo.geometry(f"+{x}+{y}")

        ctk.CTkLabel(dialogo, text=f"Renombrar '{app_actual['nombre']}' a:", font=("Arial", 14)).pack(pady=(15, 5))
        
        entry = ctk.CTkEntry(dialogo, width=280)
        entry.pack(pady=5)
        
        entry.insert(0, app_actual['nombre']) 
        entry.select_range(0, tk.END)         
        entry.focus()                         
        
        def guardar_cambio(event=None):
            nuevo_nombre = entry.get()
            if nuevo_nombre and nuevo_nombre.strip():
                self.datos.renombrar_app(indice_real, nuevo_nombre)
                self.evento_filtrar_apps()
            dialogo.destroy()

        btn_guardar = ctk.CTkButton(dialogo, text="Guardar Cambios", command=guardar_cambio)
        btn_guardar.pack(pady=(10, 15))
        dialogo.bind("<Return>", guardar_cambio)

    def cambiar_imagen_ui(self, indice_real):
        ruta_img = filedialog.askopenfilename(title="Selecciona la nueva portada", filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.webp")])
        if ruta_img:
            self.datos.cambiar_imagen(indice_real, ruta_img)
            self.evento_filtrar_apps()

    # --- NUEVA FUNCIÓN: Genera bordes redondeados en la imagen ---
    def procesar_imagen_redondeada(self, ruta_imagen, tamano, radio=15):
        try:
            img = Image.open(ruta_imagen).convert("RGBA")
            img = img.resize((tamano, tamano), Image.LANCZOS)
            
            # Crear una máscara con bordes redondos
            mask = Image.new("L", (tamano, tamano), 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle((0, 0, tamano, tamano), radius=radio, fill=255)
            
            # Aplicar la máscara a la imagen
            img_redondeada = Image.new("RGBA", (tamano, tamano), (0, 0, 0, 0))
            img_redondeada.paste(img, (0, 0), mask)
            
            return img_redondeada
        except Exception as e:
            print(f"Error procesando imagen: {e}")
            return None

    def actualizar_interfaz(self, filtro=""):
        self.iconos_widgets.clear()
        self.tarjetas_widgets.clear()

        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        fila, columna = 0, 0
        tamano = self.datos.tamano_icono
        ancho_tarjeta = tamano + 70
        alto_tarjeta = tamano + 110
        columnas_maximas = max(1, 900 // (ancho_tarjeta + 30))
        
        indice_widget = 0 

        for indice_real, app in enumerate(self.datos.apps):
            if filtro and filtro not in app["nombre"].lower():
                continue 

            tarjeta = ctk.CTkFrame(self.scroll_frame, width=ancho_tarjeta, height=alto_tarjeta, corner_radius=10, border_width=0)
            tarjeta.grid(row=fila, column=columna, padx=15, pady=15)
            tarjeta.grid_propagate(False)
            self.tarjetas_widgets.append(tarjeta)

            color_fondo_tarjeta = tarjeta.cget("fg_color")
            frame_icono = ctk.CTkFrame(tarjeta, corner_radius=16, border_width=3, border_color=color_fondo_tarjeta, fg_color="transparent")
            frame_icono.pack(pady=(20, 5))
            self.iconos_widgets.append(frame_icono)

            if app.get("imagen") and os.path.exists(app["imagen"]):
                # --- MODIFICADO: Usamos la función de redondear ---
                img_procesada = self.procesar_imagen_redondeada(app["imagen"], tamano, radio=15)
                if img_procesada:
                    img = ctk.CTkImage(img_procesada, size=(tamano, tamano))
                    lbl_img = ctk.CTkLabel(frame_icono, image=img, text="")
                else:
                    lbl_img = ctk.CTkLabel(frame_icono, text="Error", width=tamano, height=tamano)
            else:
                lbl_img = ctk.CTkLabel(frame_icono, text="Sin Icono", width=tamano, height=tamano)
            
            lbl_img.pack(padx=4, pady=4)

            lbl_texto = ctk.CTkLabel(tarjeta, text=app["nombre"], font=("Arial", 12, "bold"))
            lbl_texto.pack(pady=(5, 0))
            
            for elemento in [tarjeta, frame_icono, lbl_img, lbl_texto]:
                elemento.bind("<Button-1>", lambda event, i=indice_widget: self.evento_seleccionar_app(event, i))
                elemento.bind("<Double-Button-1>", lambda event, r=app["ruta"]: self.evento_doble_clic(event, r))
                elemento.bind("<Button-3>", lambda event, iw=indice_widget, ir=indice_real, r=app["ruta"]: self.mostrar_menu_contextual(event, iw, ir, r))

            columna += 1
            indice_widget += 1
            if columna >= columnas_maximas:
                columna = 0
                fila += 1