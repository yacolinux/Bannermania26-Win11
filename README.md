# Bannermania26-Win11

Réplica visual retro del clásico **BannerMania** (Brøderbund / Pixellite Group, 1989) compilada y adaptada para **Windows 11 (x86-64)** con **Qt6 (PyQt6)**, deformaciones geométricas, efectos 3D y exportación a **imágenes PNG panorámicas largas** y **PDFs**.

## Ejecución rápida en Windows 11 (sin instalar nada)

El ejecutable portable de 64 bits está incluido en [`dist/BannerMania-Win11.exe`](dist/BannerMania-Win11.exe) (y en la sección **Releases** del repositorio):

1. Descargá `BannerMania-Win11.exe`.
2. Hacé doble clic para abrir la aplicación (no requiere instalar Python ni librerías).
   - *Nota:* Si Windows SmartScreen muestra un aviso porque el binario no tiene firma comercial, hacé clic en **Más información → Ejecutar de todas formas**.
3. Las exportaciones y `settings.json` se guardan automáticamente junto al ejecutable.

## Características principales

- **Interfaz EGA/VGA de 1989** con 4 temas intercambiables (`EGA BannerMania Blue`, `VGA DOS Classic Gray`, `CGA Cyan/Magenta`, `Amber Monochrome CRT`).
- **20 formas geométricas (*warps*)** (`Arch Up/Down`, `Dome`, `Bridge`, `Pennant`, `Wedge`, `Wave`, `Double Wave`, `Flag`, `Bulge`, `Pinch`, `Slant`, `Ribbon Scroll`, `Roof`, `Valley`, `Perspective`, etc.).
- **16 efectos especiales** (`3D Extrude`, `3D Deep Block`, `Outline`, `Double Outline`, `Drop/Long Shadow`, `Accordion Echo`, `Venetian Blinds`, rayas, tablero, lunares, degradado y reflejo).
- **14 tipografías**, **12 paletas EGA/VGA** + selectores libres de color y el clásico botón **`TRANSMOGRIFY!` (`[T]`)** con `UNDO`.
- **Exportación** a **PNG panorámico largo**, **PDF multipágina en mosaico** (`Letter` / `A4` con guías de corte/pegado), **PDF panorámico de 1 página** y proyectos `.bm.json`.

## Compilar desde el código fuente en Windows 11

Si querés recompilar el ejecutable localmente con Python 3.12+:

```bat
build_windows.bat
```

O ejecutar directamente desde código fuente:

```bat
pip install -r requirements.txt
python launch_bannermania.py
```
