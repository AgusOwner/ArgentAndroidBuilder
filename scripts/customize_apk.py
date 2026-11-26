#!/usr/bin/env python3
"""Aplica la personalizacion del panel (nombre, color de acento, icono y
logo) sobre los recursos YA DECODIFICADOS por apktool, antes de recompilar.

Lee todo de variables de entorno. No falla si un campo viene vacio: ese
campo simplemente no se toca y el APK sale con el valor original.
"""
import os
import re
import subprocess
import sys

DECODED = "build/decoded"
STRINGS_XML = f"{DECODED}/res/values/strings.xml"
COLORS_XML = f"{DECODED}/res/values/colors.xml"

# Rutas de imagenes dentro del APK ya mapeadas a mano (ver analisis previo
# del APK). Si la estructura de resources cambia en una version nueva de la
# app, estas rutas hay que revisarlas de nuevo.
ICON_DST = f"{DECODED}/res/mipmap-xhdpi-v4/ic_launcher.png"
LOGO_DST = f"{DECODED}/res/drawable-xhdpi-v4/eee.png"
ICON_SIZE = 192   # debe calzar con el tamano original del ic_launcher.png
LOGO_SIZE = 736   # debe calzar con el tamano original de eee.png

# Colores de acento que definen el tema rojo/negro de la app (ver colors.xml)
ACCENT_COLOR_NAMES = ["colorAccent", "colorControlHighlight", "colorControlNormal"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def set_app_name(name):
    if not name:
        return
    if len(name) > 40 or re.search(r"[\x00-\x1f]", name):
        sys.exit("ERROR: app_name invalido (maximo 40 caracteres, sin saltos de linea)")
    xml = name.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = read(STRINGS_XML)
    new, n = re.subn(
        r'(<string name="app_name">)[^<]*(</string>)',
        lambda m: m.group(1) + xml + m.group(2),
        text,
        count=1,
    )
    if n != 1:
        sys.exit("ERROR: no encontre <string name=\"app_name\"> en strings.xml")
    write(STRINGS_XML, new)
    print(f"OK nombre = {name}")


def set_accent_color(hexcolor):
    if not hexcolor:
        return
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", hexcolor)
    if not m:
        sys.exit("ERROR: accent_color debe ser un hex de 6 digitos, ej. #3CD616")
    value = "#" + m.group(1).upper()
    text = read(COLORS_XML)
    for name in ACCENT_COLOR_NAMES:
        text, n = re.subn(
            rf'(<color name="{name}">)[^<]*(</color>)',
            lambda m: m.group(1) + value + m.group(2),
            text,
            count=1,
        )
        if n != 1:
            print(f"AVISO: no encontre <color name=\"{name}\"> (se deja como estaba)")
    write(COLORS_XML, text)
    print(f"OK color = {value}")


def resolve_asset_path(raw_path, assets_dir, label):
    """Solo acepta rutas dentro de WebBuilds/incoming/, igual que en el flujo
    de iOS, para que el panel no pueda apuntar a archivos arbitrarios del repo."""
    norm = os.path.normpath(raw_path)
    allowed_prefix = os.path.join("WebBuilds", "incoming") + os.sep
    if not norm.startswith(allowed_prefix) or ".." in norm.split(os.sep):
        sys.exit(f"ERROR: ruta de {label} no permitida: {raw_path}")
    full = os.path.join(assets_dir or ".", norm)
    if not os.path.isfile(full):
        sys.exit(f"ERROR: no existe el archivo de {label}: {raw_path}")
    return full


def place_image(src_path, dst_path, size, label):
    if not src_path:
        return
    subprocess.run(
        ["convert", src_path, "-resize", f"{size}x{size}^", "-gravity", "center",
         "-extent", f"{size}x{size}", dst_path],
        check=True,
    )
    print(f"OK {label} <- {src_path} (redimensionado a {size}x{size})")


def main():
    set_app_name(os.environ.get("APP_NAME", "").strip())
    set_accent_color(os.environ.get("ACCENT_COLOR", "").strip())

    assets_dir = os.environ.get("ASSETS_DIR", "").strip()
    icon_path = os.environ.get("ICON_PATH", "").strip()
    logo_path = os.environ.get("LOGO_PATH", "").strip()

    if icon_path:
        full = resolve_asset_path(icon_path, assets_dir, "icono")
        place_image(full, ICON_DST, ICON_SIZE, "icono")
    if logo_path:
        full = resolve_asset_path(logo_path, assets_dir, "logo")
        place_image(full, LOGO_DST, LOGO_SIZE, "logo")


if __name__ == "__main__":
    main()
