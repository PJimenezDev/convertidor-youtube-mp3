import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import yt_dlp
import re
import os
import sys
import json
import subprocess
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
        
        # --- DETECCIÓN DE RUTAS (LOCAL Y EJECUTABLE) ---
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            base_dir = sys._MEIPASS
            self.bin_path = os.path.join(base_dir, "bin") if os.path.exists(os.path.join(base_dir, "bin")) else base_dir
            self.assets_path = os.path.join(base_dir, "assets") if os.path.exists(os.path.join(base_dir, "assets")) else base_dir
        else:
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.bin_path = os.path.join(root_dir, "bin")
            self.assets_path = os.path.join(root_dir, "assets")
            
        try:
            self.root.iconbitmap(os.path.join(self.assets_path, "icono.ico"))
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

        # Guardar la clave de forma segura en el sistema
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
            'ffmpeg_location': self.bin_path,
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
            'progress_hooks': [self.hook_progreso],
            'quiet': True,
            'nocheckcertificate': True
        }

        try:
            # 1. Descargar video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=True)
                titulo_original = info_dict.get("title", "Audio Desconocido")
                archivo_descargado = ydl.prepare_filename(info_dict)
                archivo_mp3 = os.path.splitext(archivo_descargado)[0] + ".mp3"

            # 2. IA Metadatos
            if self.usar_ia_metadatos.get():
                self.root.after(0, self.actualizar_barra, 100, "IA: Limpiando metadatos...")
                archivo_mp3 = self.procesar_metadatos_ia(
                    archivo_mp3,
                    titulo_original,
                    api_key,
                    ruta
                )

            # 3. IA Resumen (con soporte para archivos grandes)
            if self.usar_ia_resumen.get():
                self.root.after(0, self.actualizar_barra, 100, "IA: Procesando transcripción...")
                self.procesar_resumen_ia(archivo_mp3, api_key, ruta)

            self.root.after(0, self.finalizacion_exitosa)

        except Exception as e:
            self.root.after(0, self.finalizacion_error, str(e))

    # --- FUNCIONES AUXILIARES ---
    def dividir_audio(self, archivo_mp3):
        """Divide el MP3 en partes de 10 minutos (600 s) para no exceder los 25 MB de Whisper."""
        ffmpeg_exe = os.path.join(self.bin_path, "ffmpeg.exe")
        if not os.path.exists(ffmpeg_exe):
            ffmpeg_exe = "ffmpeg"

        directorio_temp = os.path.dirname(archivo_mp3)
        patron_salida = os.path.join(directorio_temp, "temp_part_%03d.mp3")

        self.root.after(0, self.actualizar_barra, 100, "IA: Segmentando audio largo con FFmpeg...")

        comando = [
            ffmpeg_exe,
            "-y",
            "-i", archivo_mp3,
            "-f", "segment",
            "-segment_time", "600",  # 10 minutos por fragmento
            "-c", "copy",
            patron_salida
        ]

        creationflags = 0
        if sys.platform == "win32":
            creationflags = subprocess.CREATE_NO_WINDOW

        resultado = subprocess.run(
            comando,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=creationflags
        )

        if resultado.returncode != 0:
            raise Exception(f"Error al segmentar el audio con FFmpeg: {resultado.stderr.decode('utf-8', errors='ignore')}")

        partes = []
        i = 0
        while True:
            nombre_parte = os.path.join(directorio_temp, f"temp_part_{i:03d}.mp3")
            if os.path.exists(nombre_parte):
                partes.append(nombre_parte)
                i += 1
            else:
                break

        if not partes:
            raise Exception("No se generaron fragmentos durante la segmentación del audio.")

        return partes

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
            
            if os.path.exists(archivo_mp3) and archivo_mp3 != nuevo_nombre:
                if not os.path.exists(nuevo_nombre):
                    os.rename(archivo_mp3, nuevo_nombre)
                    return nuevo_nombre
            return archivo_mp3

        except Exception as e:
            self.root.after(0, messagebox.showwarning, "Error en Metadatos IA", f"No se pudo limpiar el título ni inyectar metadatos.\n\nDetalle técnico: {e}")
            return archivo_mp3

    def procesar_resumen_ia(self, archivo_mp3, api_key, ruta):
        try:
            client = OpenAI(api_key=api_key)
            peso_mb = os.path.getsize(archivo_mp3) / (1024 * 1024)
            texto_completo = ""

            # Evaluación de tamaño para Whisper (Límite nativo: 25 MB)
            if peso_mb <= 24.0:
                self.root.after(0, self.actualizar_barra, 100, "IA: Transcribiendo audio completo...")
                with open(archivo_mp3, "rb") as audio_file:
                    transcripcion = client.audio.transcriptions.create(
                        model="whisper-1", 
                        file=audio_file
                    )
                texto_completo = transcripcion.text
            else:
                # Si supera los 24 MB, se ejecuta el proceso de segmentación dinámica
                partes = self.dividir_audio(archivo_mp3)
                total_partes = len(partes)
                transcripciones = []

                try:
                    for idx, parte_path in enumerate(partes, start=1):
                        self.root.after(0, self.actualizar_barra, 100, f"IA: Transcribiendo parte {idx}/{total_partes}...")
                        with open(parte_path, "rb") as audio_file:
                            transcripcion = client.audio.transcriptions.create(
                                model="whisper-1", 
                                file=audio_file
                            )
                            transcripciones.append(transcripcion.text)
                    
                    texto_completo = "\n\n".join(transcripciones)

                finally:
                    # Limpieza garantizada de archivos temporales de partes
                    for parte_path in partes:
                        if os.path.exists(parte_path):
                            try:
                                os.remove(parte_path)
                            except Exception:
                                pass

            # 2. Resumir con GPT
            self.root.after(0, self.actualizar_barra, 100, "IA: Generando resumen inteligente...")
            prompt_resumen = f"Actúa como un asistente experto. Lee la siguiente transcripción y genera un resumen estructurado con los puntos clave en viñetas:\n\n{texto_completo[:50000]}"
            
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