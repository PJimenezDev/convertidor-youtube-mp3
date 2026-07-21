import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import yt_dlp
import re
import os
import sys

class YouTubeToMP3App:
    def __init__(self, root):
        self.root = root
        self.root.title("Convertir youtube a mp3")
        self.root.geometry("450x250")
        self.root.resizable(False, False)

        # --- LÓGICA DEL ÍCONO ---
        # Detectar la ruta temporal si es un .exe
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
            
        try:
            # Reemplaza 'icono.ico' con el nombre de tu archivo
            self.root.iconbitmap(os.path.join(base_path, "icono.ico"))
        except:
            pass # Si no encuentra el ícono, simplemente usa el por defecto

        # Variables
        self.url_var = tk.StringVar()
        self.path_var = tk.StringVar()

        self.root.columnconfigure(1, weight=1)

        # --- Elementos de la UI ---
        tk.Label(root, text="Link de youtube:").grid(row=0, column=0, padx=15, pady=20, sticky="e")
        
        # Guardamos la referencia del Entry en self.entry_url para asignarle el menú
        self.entry_url = tk.Entry(root, textvariable=self.url_var, width=40)
        self.entry_url.grid(row=0, column=1, columnspan=2, padx=15, pady=20, sticky="w")

        # --- MENÚ CONTEXTUAL (CLIC DERECHO) ---
        self.menu_contextual = tk.Menu(self.root, tearoff=0)
        self.menu_contextual.add_command(label="Cortar", command=lambda: self.entry_url.event_generate("<<Cut>>"))
        self.menu_contextual.add_command(label="Copiar", command=lambda: self.entry_url.event_generate("<<Copy>>"))
        self.menu_contextual.add_command(label="Pegar", command=lambda: self.entry_url.event_generate("<<Paste>>"))
        
        # En Windows y Linux el clic derecho es <Button-3>
        self.entry_url.bind("<Button-3>", self.mostrar_menu)

        # Selector de descarga
        tk.Label(root, text="Seleccione donde descargar:").grid(row=1, column=0, padx=15, pady=5, sticky="e")
        self.entry_ruta = tk.Entry(root, textvariable=self.path_var, width=28, state='readonly')
        self.entry_ruta.grid(row=1, column=1, sticky="w")
        tk.Button(root, text="Examinar...", command=self.seleccionar_carpeta).grid(row=1, column=2, padx=15, pady=5, sticky="e")

        # (El resto del __init__ queda igual...)
        self.frame_progreso = tk.Frame(root)
        self.frame_progreso.grid(row=2, column=0, columnspan=3, pady=15)
        
        self.progreso_var = tk.DoubleVar()
        self.barra_progreso = ttk.Progressbar(self.frame_progreso, variable=self.progreso_var, maximum=100, length=350)
        self.barra_progreso.pack(side=tk.TOP)
        
        self.label_porcentaje = tk.Label(self.frame_progreso, text="0%")
        self.label_porcentaje.pack(side=tk.TOP)
        
        self.frame_progreso.grid_remove()

        self.btn_convertir = tk.Button(root, text="Convertir", width=15, command=self.iniciar_conversion)
        self.btn_convertir.grid(row=3, column=0, columnspan=3, pady=15)

    def mostrar_menu(self, event):
        # Despliega el menú en las coordenadas del mouse
        self.menu_contextual.tk_popup(event.x_root, event.y_root)

    def seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta de descarga")
        if carpeta:
            self.path_var.set(carpeta)

    def iniciar_conversion(self):
        url = self.url_var.get().strip()
        ruta = self.path_var.get().strip()

        if not url:
            messagebox.showwarning("Advertencia", "Por favor, ingresa un link de YouTube.")
            return
        if not ruta:
            messagebox.showwarning("Advertencia", "Por favor, selecciona una carpeta de descarga.")
            return

        # Modificar UI para el estado de carga
        self.btn_convertir.config(state=tk.DISABLED)
        self.frame_progreso.grid() # Mostrar barra
        self.progreso_var.set(0)
        self.label_porcentaje.config(text="0%")

        # Iniciar hilo de descarga para no congelar la UI
        hilo = threading.Thread(target=self.descargar_audio, args=(url, ruta))
        hilo.daemon = True
        hilo.start()

    def hook_progreso(self, d):
        if d['status'] == 'downloading':
            # yt-dlp envía el porcentaje con caracteres ANSI, usamos regex para limpiarlo
            porcentaje_str = d.get('_percent_str', '0.0%')
            porcentaje_limpio = re.sub(r'\x1b[^m]*m', '', porcentaje_str).replace('%', '').strip()
            
            try:
                porcentaje_float = float(porcentaje_limpio)
                # Actualizar UI desde el hilo principal de forma segura
                self.root.after(0, self.actualizar_barra, porcentaje_float)
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.root.after(0, self.actualizar_barra, 100.0)
            self.root.after(0, lambda: self.label_porcentaje.config(text="Procesando MP3 (esto puede tardar)..."))

    def actualizar_barra(self, valor):
        self.progreso_var.set(valor)
        if valor < 100:
            self.label_porcentaje.config(text=f"{valor:.1f}%")

    def descargar_audio(self, url, ruta):
        # Magia para detectar la carpeta temporal de PyInstaller
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            # Si es un .exe, usa la carpeta temporal _MEI
            ffmpeg_path = sys._MEIPASS
        else:
            # Si se ejecuta como script .py normal
            ffmpeg_path = os.path.dirname(os.path.abspath(__file__))

        # Configuraciones de yt-dlp
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(ruta, '%(title)s.%(ext)s'),
            'ffmpeg_location': ffmpeg_path,  # <--- ESTA ES LA LÍNEA CLAVE
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'progress_hooks': [self.hook_progreso],
            'quiet': True,
            'nocheckcertificate': True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self.root.after(0, self.finalizacion_exitosa)
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, self.finalizacion_error, error_msg)

    def finalizacion_exitosa(self):
        self.frame_progreso.grid_remove() # Ocultar barra
        self.btn_convertir.config(state=tk.NORMAL)
        self.url_var.set("") # Limpiar el link
        messagebox.showinfo("Éxito", "El archivo se ha descargado y convertido a MP3 exitosamente.")

    def finalizacion_error(self, error_msg):
        self.frame_progreso.grid_remove() # Ocultar barra
        self.btn_convertir.config(state=tk.NORMAL)
        
        # Simplificamos el error de FFmpeg para que sea entendible
        if "ffprobe" in error_msg.lower() or "ffmpeg" in error_msg.lower():
            mensaje = "Error: No se encontró FFmpeg. El programa necesita FFmpeg para convertir a MP3."
        else:
            mensaje = f"Ocurrió un error durante la descarga:\n{error_msg}"
            
        messagebox.showerror("Error", mensaje)

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeToMP3App(root)
    root.mainloop()