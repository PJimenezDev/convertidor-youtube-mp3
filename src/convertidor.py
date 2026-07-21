import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import yt_dlp
import re
import os
import sys
import json
from openai import OpenAI
import keyring
import mutagen
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3NoHeaderError

# Configuración global del tema visual
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class YouTubeAIConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Convertidor MP3 con Inteligencia Artificial")
        self.root.geometry("550x550")
        self.root.resizable(False, False)

        # Detectar ruta temporal para FFmpeg y el ícono
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            self.base_path = sys._MEIPASS
        else:
            self.base_path = os.path.dirname(os.path.abspath(__file__))
            
        try:
            self.root.iconbitmap(os.path.join(self.base_path, "icono.ico"))
        except:
            pass

        # Variables
        self.url_var = ctk.StringVar()
        self.path_var = ctk.StringVar()
        self.api_key_var = ctk.StringVar()

        # Intentar recuperar la clave guardada de forma segura
        clave_guardada = keyring.get_password("YouTubeMP3App", "openai_api_key")
        if clave_guardada:
            self.api_key_var.set(clave_guardada)

        self.usar_ia_metadatos = ctk.BooleanVar(value=False)
        self.usar_ia_resumen = ctk.BooleanVar(value=False)

        self.root.grid_columnconfigure(1, weight=1)

        self.construir_ui()

    def construir_ui(self):
        # --- SECCIÓN 1: DATOS BÁSICOS ---
        frame_basico = ctk.CTkFrame(self.root)
        frame_basico.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(frame_basico, text="1. Enlace y Destino", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=3, pady=10, sticky="w", padx=10)

        ctk.CTkLabel(frame_basico, text="Link YouTube:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.entry_url = ctk.CTkEntry(frame_basico, textvariable=self.url_var, width=280)
        self.entry_url.grid(row=1, column=1, columnspan=2, padx=10, pady=5, sticky="we")

        ctk.CTkLabel(frame_basico, text="Guardar en:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.entry_ruta = ctk.CTkEntry(frame_basico, textvariable=self.path_var, state="disabled", width=200)
        self.entry_ruta.grid(row=2, column=1, padx=10, pady=5, sticky="we")
        ctk.CTkButton(frame_basico, text="Examinar", width=80, command=self.seleccionar_carpeta).grid(row=2, column=2, padx=10, pady=5)

        # --- SECCIÓN 2: INTELIGENCIA ARTIFICIAL ---
        frame_ia = ctk.CTkFrame(self.root)
        frame_ia.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(frame_ia, text="2. Funciones de Inteligencia Artificial", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=10, sticky="w", padx=10)

        ctk.CTkLabel(frame_ia, text="OpenAI API Key:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.entry_api = ctk.CTkEntry(frame_ia, textvariable=self.api_key_var, show="*", width=280, placeholder_text="sk-...")
        self.entry_api.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        ctk.CTkSwitch(frame_ia, text="Limpiar título e inyectar metadatos (ID3)", variable=self.usar_ia_metadatos).grid(row=2, column=0, columnspan=2, pady=10, padx=20, sticky="w")
        ctk.CTkSwitch(frame_ia, text="Transcribir y generar resumen (.txt)", variable=self.usar_ia_resumen).grid(row=3, column=0, columnspan=2, pady=(0, 10), padx=20, sticky="w")

        # --- SECCIÓN 3: PROGRESO Y ACCIÓN ---
        self.frame_progreso = ctk.CTkFrame(self.root, fg_color="transparent")
        self.frame_progreso.pack(pady=10, fill="x")
        
        self.barra_progreso = ctk.CTkProgressBar(self.frame_progreso, width=400)
        self.barra_progreso.pack(pady=5)
        self.barra_progreso.set(0)
        
        self.label_estado = ctk.CTkLabel(self.frame_progreso, text="0%", font=("Segoe UI", 12))
        self.label_estado.pack()
        self.frame_progreso.pack_forget()

        self.btn_convertir = ctk.CTkButton(self.root, text="Iniciar Proceso Mágico", height=45, font=("Segoe UI", 14, "bold"), command=self.iniciar_proceso)
        self.btn_convertir.pack(pady=20)

    def seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta de descarga")
        if carpeta:
            self.entry_ruta.configure(state="normal")
            self.path_var.set(carpeta)
            self.entry_ruta.configure(state="disabled")

    def iniciar_proceso(self):
        url = self.url_var.get().strip()
        ruta = self.path_var.get().strip()
        api_key = self.api_key_var.get().strip()

        if not url or not ruta:
            messagebox.showwarning("Faltan datos", "Por favor ingresa el enlace y la ruta de descarga.")
            return
            
        if (self.usar_ia_metadatos.get() or self.usar_ia_resumen.get()) and not api_key:
            messagebox.showwarning("API Key requerida", "Para usar funciones de IA necesitas ingresar tu clave de OpenAI.")
            return

        # Guardar la clave en el Administrador de Credenciales de Windows de forma segura
        if api_key:
            try:
                keyring.set_password("YouTubeMP3App", "openai_api_key", api_key)
            except Exception as e:
                print(f"No se pudo guardar la clave en keyring: {e}")

        self.btn_convertir.configure(state="disabled")
        self.frame_progreso.pack(pady=10, fill="x")
        self.barra_progreso.set(0)
        self.label_estado.configure(text="Descargando audio...")

        # Iniciar hilo secundario
        hilo = threading.Thread(target=self.flujo_principal_descarga, args=(url, ruta, api_key))
        hilo.daemon = True
        hilo.start()

    def hook_progreso(self, d):
        if d['status'] == 'downloading':
            porcentaje_str = d.get('_percent_str', '0.0%')
            porcentaje_limpio = re.sub(r'\x1b[^m]*m', '', porcentaje_str).replace('%', '').strip()
            try:
                self.root.after(0, self.actualizar_barra, float(porcentaje_limpio), "Descargando...")
            except ValueError:
                pass

    def actualizar_barra(self, valor, texto):
        self.barra_progreso.set(valor / 100.0)
        if valor < 100:
            self.label_estado.configure(text=f"{texto} {valor:.1f}%")
        else:
            self.label_estado.configure(text=texto)

    # --- LÓGICA PRINCIPAL (CONTROLADOR) ---
    def flujo_principal_descarga(self, url, ruta, api_key):
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(ruta, '%(title)s.%(ext)s'),
            'ffmpeg_location': self.base_path,
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
            'progress_hooks': [self.hook_progreso],
            'quiet': True,
            'nocheckcertificate': True
        }

        try:
            # 1. Descargar video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=True)
                titulo_original = info_dict.get('title', 'Audio Desconocido')
                archivo_mp3 = os.path.join(ruta, f"{titulo_original}.mp3")

            # 2. IA Metadatos
            if self.usar_ia_metadatos.get():
                self.root.after(0, self.actualizar_barra, 100, "IA: Limpiando metadatos...")
                self.procesar_metadatos_ia(archivo_mp3, titulo_original, api_key, ruta)

            # 3. IA Resumen
            if self.usar_ia_resumen.get():
                self.root.after(0, self.actualizar_barra, 100, "IA: Transcribiendo y resumiendo (puede tardar)...")
                self.procesar_resumen_ia(archivo_mp3, api_key, ruta)

            self.root.after(0, self.finalizacion_exitosa)

        except Exception as e:
            self.root.after(0, self.finalizacion_error, str(e))

    # --- FUNCIONES DE INTELIGENCIA ARTIFICIAL ---
    def procesar_metadatos_ia(self, archivo_mp3, titulo_bruto, api_key, ruta):
        try:
            client = OpenAI(api_key=api_key)
            prompt = f"""
            Analiza este título de un video de YouTube: "{titulo_bruto}"
            Extrae el nombre del artista y el nombre de la canción. Ignora palabras como "Official Video", "HD", "Remastered", "Letra", etc.
            Devuelve ÚNICAMENTE un objeto JSON válido con las claves "artista" y "cancion", sin texto adicional ni bloques de código.
            """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            # Limpieza de marcado markdown por si GPT devuelve ```json ... ```
            contenido_ia = response.choices[0].message.content.strip()
            contenido_ia = contenido_ia.replace("```json", "").replace("```", "").strip()

            datos = json.loads(contenido_ia)
            artista = datos.get("artista", "Desconocido")
            cancion = datos.get("cancion", "Desconocida")

            # Inyectar metadatos al MP3 con Mutagen
            try:
                audio = EasyID3(archivo_mp3)
            except ID3NoHeaderError:
                audio = mutagen.File(archivo_mp3, easy=True)
                audio.add_tags()
                
            audio['artist'] = artista
            audio['title'] = cancion
            audio.save()

            # Renombrar el archivo eliminando caracteres prohibidos en Windows
            nombre_limpio = "".join([c for c in f"{artista} - {cancion}" if c not in r'\/:*?"<>|'])
            nuevo_nombre = os.path.join(ruta, f"{nombre_limpio}.mp3")
            
            if not os.path.exists(nuevo_nombre):
                os.rename(archivo_mp3, nuevo_nombre)

        except Exception as e:
            self.root.after(0, messagebox.showwarning, "Error en Metadatos IA", f"No se pudo limpiar el título ni inyectar metadatos.\n\nDetalle técnico: {e}")

    def procesar_resumen_ia(self, archivo_mp3, api_key, ruta):
        try:
            # Validar tamaño del archivo (Whisper solo acepta hasta 25MB)
            peso_mb = os.path.getsize(archivo_mp3) / (1024 * 1024)
            if peso_mb > 25:
                raise Exception(f"El archivo pesa {peso_mb:.1f} MB. La API de Whisper solo acepta archivos de hasta 25 MB.")

            client = OpenAI(api_key=api_key)
            
            # 1. Transcribir con Whisper
            with open(archivo_mp3, "rb") as audio_file:
                transcripcion = client.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file
                )
            texto_completo = transcripcion.text

            # 2. Resumir con GPT
            prompt_resumen = f"Actúa como un asistente experto. Lee la siguiente transcripción y genera un resumen estructurado con los puntos clave en viñetas:\n\n{texto_completo[:10000]}"
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt_resumen}]
            )
            resumen = response.choices[0].message.content

            # 3. Guardar archivo .txt
            nombre_base = os.path.splitext(os.path.basename(archivo_mp3))[0]
            ruta_txt = os.path.join(ruta, f"{nombre_base} - RESUMEN.txt")
            
            with open(ruta_txt, "w", encoding="utf-8") as f:
                f.write(f"--- TRANSCRIPCIÓN ORIGINAL ---\n{texto_completo}\n\n")
                f.write(f"--- RESUMEN INTELIGENTE ---\n{resumen}")

        except Exception as e:
            self.root.after(0, messagebox.showwarning, "Error en Resumen IA", f"No se pudo generar la transcripción o el resumen.\n\nDetalle técnico: {e}")

    # --- MÉTODOS DE CIERRE ---
    def finalizacion_exitosa(self):
        self.frame_progreso.pack_forget()
        self.btn_convertir.configure(state="normal")
        self.url_var.set("")
        messagebox.showinfo("Éxito", "El proceso mágico finalizó correctamente.")

    def finalizacion_error(self, error_msg):
        self.frame_progreso.pack_forget()
        self.btn_convertir.configure(state="normal")
        messagebox.showerror("Error", f"Ocurrió un problema:\n{error_msg}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = YouTubeAIConverterApp(root)
    root.mainloop()