# 🎵 YouTube to MP3 Converter

Una aplicación de escritorio ligera y portable creada en **Python** que permite descargar audios de YouTube en la mejor calidad y convertirlos a formato **MP3**.

Su principal ventaja es la **portabilidad**: el proyecto está diseñado para compilarse en un único archivo ejecutable (`.exe`) que incluye todas las dependencias necesarias (incluyendo los binarios de **FFmpeg**). Esto significa que el usuario final no necesita instalar Python, dependencias ni configurar variables de entorno para utilizar la aplicación.

---

## ✨ Características

- 🎨 **Interfaz gráfica moderna:** Construida con **CustomTkinter** para un diseño limpio y soporte de modo oscuro/claro.
- 📦 **100% Portable:** FFmpeg y FFprobe se empaquetan dentro del ejecutable.
- ⚡ **Descarga asíncrona:** La interfaz permanece responsiva durante la descarga.
- 📈 **Feedback en tiempo real:** Barra de progreso dinámica que obtiene la información directamente desde `yt-dlp`.
- 📋 **Portapapeles integrado:** Soporte para copiar, cortar y pegar mediante menú contextual.

---

## 🛠️ Tecnologías Utilizadas

- **Python 3.x**
- **CustomTkinter**
- **yt-dlp**
- **FFmpeg**
- **PyInstaller**

---

## 🚀 Uso (Usuario Final)

1. Descarga el archivo **`convertidor.exe`** desde la sección de **Releases**.
2. Ejecuta el archivo haciendo doble clic.
3. Pega el enlace del video de YouTube.
4. Selecciona la carpeta de destino.
5. Haz clic en **Convertir a MP3**.

---

## 💻 Desarrollo y Compilación

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO
```

### 2. Crear y activar el entorno virtual

#### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
pip install yt-dlp customtkinter pyinstaller
```

### 4. Añadir FFmpeg

Descarga los binarios de **FFmpeg** para Windows desde:

https://ffmpeg.org/download.html

Extrae los siguientes archivos en la raíz del proyecto:

```
ffmpeg.exe
ffprobe.exe
```

Además, coloca tu icono:

```
icono.ico
```

La estructura debería verse así:

```text
Proyecto/
│
├── convertidor.py
├── icono.ico
├── ffmpeg.exe
├── ffprobe.exe
└── ...
```

### 5. Compilar el ejecutable

```bash
pyinstaller --noconsole --onefile ^
--icon="icono.ico" ^
--add-data "icono.ico;." ^
--add-binary "ffmpeg.exe;." ^
--add-binary "ffprobe.exe;." ^
convertidor.py
```

> **Nota:** En Windows puedes escribir todo el comando en una sola línea o utilizar `^` para dividirlo en varias líneas dentro de la consola.

El ejecutable final se generará en:

```text
dist/
└── convertidor.exe
```

---

## 📂 Estructura del Proyecto

```text
Proyecto/
│
├── convertidor.py
├── icono.ico
├── ffmpeg.exe
├── ffprobe.exe
├── README.md
├── dist/
├── build/
└── .venv/
```

---

## ⚠️ Aviso Legal

Este proyecto fue desarrollado con fines **educativos y personales**.

El usuario es el único responsable del uso que haga de esta aplicación. Asegúrate de respetar los términos de servicio de YouTube y las leyes de derechos de autor vigentes en tu país antes de descargar cualquier contenido.

Los desarrolladores de este proyecto no se responsabilizan por el uso indebido del software.

---

## 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Puedes modificarlo y distribuirlo libremente respetando los términos de dicha licencia.