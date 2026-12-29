"""Icônes du jeu : python3 tools/dev/icones.py (depuis la racine, Pillow). À relancer après une retouche de assets/icon/icon-512.png.
Tout part de assets/icon/icon-512.png, un carré plein sans transparence. Le O tient dans le disque central qu'Android garantit (rayon 40 %) :
les icônes « maskable » et iPhone sont donc la même image. Les petites (onglets, favicon.ico) sont recadrées sur le O, qui y serait trop
petit. build.py les copie dans dist/icons/ avec une empreinte."""
from PIL import Image
OUT = "assets/icon"
src = Image.open(f"{OUT}/icon-512.png").convert("RGB")
near = src.crop((72, 72, 440, 440))
for name, img, size in (("icon-192", src, 192), ("maskable-512", src, 512), ("maskable-192", src, 192), ("apple-touch-icon", src, 180),
                        ("favicon-96", near, 96), ("favicon-64", near, 64)):
    img.resize((size, size), Image.LANCZOS).save(f"{OUT}/{name}.png", optimize=True)
near.resize((48, 48), Image.LANCZOS).save(f"{OUT}/favicon.ico", sizes=[(48, 48)])
