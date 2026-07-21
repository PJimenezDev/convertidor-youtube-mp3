# 🎵 AI YouTube to MP3 Converter

Una aplicación de escritorio moderna, portable e inteligente desarrollada en **Python**. Permite descargar y convertir videos de YouTube a formato **MP3**, limpiar e inyectar metadatos **ID3** utilizando **GPT-3.5**, y transcribir/resumir el contenido del audio mediante **Whisper** y la API de **OpenAI**.

---

## ✨ Características Principales

- 🚀 **Portable y Autónoma:** Empaquetada en un único archivo ejecutable (`.exe`) con **FFmpeg** integrado. No requiere instalación de códecs ni software externo.
- 🏷️ **Limpieza Inteligente de Metadatos (IA):** Analiza títulos desordenados de YouTube (por ejemplo: `Artista - Canción (HD Official Video)`), renombra automáticamente el archivo e inserta las etiquetas ID3 (`Artista` y `Título`) utilizando **GPT-3.5**.
- 📜 **Transcripción y Resumen (IA):** Convierte el audio a texto mediante **Whisper** y genera un archivo `.txt` con un resumen estructurado en viñetas, ideal para podcasts, conferencias y clases.
- 🔒 **Almacenamiento Seguro de la API Key:** La clave de OpenAI se guarda localmente de forma cifrada utilizando el Administrador de Credenciales de Windows mediante `keyring`.
- 🎨 **Interfaz Moderna:** Desarrollada con **CustomTkinter**, compatible con modo claro y oscuro del sistema operativo.

---

## 📁 Estructura del Proyecto

```text
convertidor-youtube-mp3/
│
├── .github/
│   └── workflows/
│       ├── compilar.yml          # CI/CD para pruebas de compilación en main
│       └── release.yml           # CI/CD para generar Releases con tags v*
│
├── src/
│   └── convertidor.py           # Código fuente principal
│
├── assets/
│   └── icono.ico                # Ícono de la aplicación
│
├── bin/
│   ├── ffmpeg.exe               # FFmpeg (desarrollo local)
│   └── ffprobe.exe              # FFprobe (desarrollo local)
│
├── .gitignore
└── README.md
```

---

# 🚀 Uso (Usuario Final)

1. Descarga la última versión de **`convertidor.exe`** desde la sección **Releases**.
2. Ejecuta la aplicación.
3. Introduce tu **OpenAI API Key** (solo la primera vez; posteriormente quedará almacenada de forma segura).
4. Pega el enlace del video de YouTube.
5. Selecciona la carpeta de destino.
6. Activa las funciones de Inteligencia Artificial que desees utilizar.
7. Haz clic en **Iniciar Proceso Mágico**.

---

# 💻 Desarrollo y Compilación

## 1. Clonar el repositorio

```bash
git clone https://github.com/PJimenezDev/convertidor-youtube-mp3.git
cd convertidor-youtube-mp3
```

---

## 2. Crear y activar el entorno virtual

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## 4. Configuración local de FFmpeg

Descarga los ejecutables de **FFmpeg** desde:

https://ffmpeg.org/download.html

Crea la siguiente estructura:

```text
bin/
├── ffmpeg.exe
└── ffprobe.exe
```

---

## 5. Ejecutar el proyecto

```bash
python src/convertidor.py
```

---

## 6. Compilar el ejecutable

```bash
pyinstaller --noconsole --onefile ^
--icon="assets/icono.ico" ^
--add-data "assets/icono.ico;assets" ^
--add-binary "bin/ffmpeg.exe;bin" ^
--add-binary "bin/ffprobe.exe;bin" ^
--collect-all customtkinter ^
src/convertidor.py
```

> **Nota:** Puedes ejecutar el comando en una sola línea o utilizar `^` para dividirlo en varias líneas dentro de la consola de Windows.

El ejecutable generado aparecerá en:

```text
dist/
└── convertidor.exe
```

---

# 📦 Automatización de Releases (CI/CD)

Este proyecto utiliza **GitHub Actions** para automatizar la compilación y publicación de nuevas versiones.

Cada vez que se crea una nueva etiqueta (*tag*) de versión y se envía al repositorio, GitHub:

- ✅ Compila automáticamente el ejecutable.
- ✅ Crea una nueva **Release**.
- ✅ Adjunta el archivo `.exe` listo para descargar.

## Publicar una nueva versión

```bash
git add .
git commit -m "feat: actualización de funciones"
git push origin main

# Crear una nueva versión
git tag -a v1.2.0 -m "Versión 1.2.0"

# Subir la etiqueta
git push origin v1.2.0
```

---

# 🛠️ Tecnologías Utilizadas

- **Python 3.11+**
- **CustomTkinter**
- **yt-dlp**
- **FFmpeg**
- **PyInstaller**
- **OpenAI GPT-3.5**
- **Whisper**
- **Mutagen**
- **Keyring**
- **GitHub Actions**

---

# ⚠️ Descargo de Responsabilidad

Este proyecto fue desarrollado únicamente con fines **educativos**.

La descarga de contenido protegido por derechos de autor puede infringir los **Términos de Servicio de YouTube** y la legislación vigente en tu país.

Asimismo, el uso de las funciones de Inteligencia Artificial consume créditos asociados a tu **OpenAI API Key**, los cuales son responsabilidad exclusiva del usuario.

Los desarrolladores de este proyecto no se hacen responsables del uso indebido del software.

---

# 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**, permitiendo su uso, modificación y distribución de acuerdo con los términos establecidos en dicha licencia.