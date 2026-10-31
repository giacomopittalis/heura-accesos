#!/bin/sh
# Crea dist/heura-accesos-vX.Y.Z.zip con todo lo necesario para usar la app.
# Uso: sh empaquetar.sh
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n "s/^const VERSION_APP = '\(.*\)';/\1/p" index.html)
mkdir -p dist
python3 - "$VERSION" <<'PY'
import sys, zipfile
version = sys.argv[1]
ficheros = ["index.html", "manifest.json", "sw.js", "icon-192.png", "icon-512.png",
            "INSTRUCCIONES.html", "PRUEBA-MVP.html", "usuarios_sinteticos.csv"]
destino = f"dist/heura-accesos-v{version}.zip"
with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
    for f in ficheros:
        z.write(f, f"heura-accesos/{f}")
print("Paquete creado:", destino)
PY
