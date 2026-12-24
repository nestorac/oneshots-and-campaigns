#!/usr/bin/env python3
"""
Genera fichas PDF rellenas (usando la hoja DnD 5e) para cada personaje,
copias pequeñas de los retratos en web/portraits/,
copias de los Markdown de fuente en web/md/,
y un index.html con resumen de todas las fichas y enlaces locales.

Mapeo de campos principales (página 1):
  text_1weyj  → Nombre del personaje
  text_3urha  → Raza / Tipo
  text_4ukbt  → Clase / Vocación / Trasfondo
  text_5dsdi  → Alineamiento / Notas
  text_6mnxb  → Nivel / Experiencia

Uso:
  python3 generate_sheets.py --all web
"""

import sys
import os
import re
import shutil
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

SHEET_SOURCE = "tools/sheets/hoja_pj_dnd5e.pdf"

FIELD_MAP = {
    "name": "text_1weyj",
    "race": "text_3urha",
    "class": "text_4ukbt",
    "alignment": "text_5dsdi",
    "level": "text_6mnxb",
}


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:80]


def extract_summary(source_path: str, character_name: str, max_chars: int = 350) -> str:
    if not os.path.isfile(source_path):
        return "Fuente no encontrada."
    with open(source_path, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.splitlines()
    start = None
    level = None
    name_clean = character_name.strip()
    for i, line in enumerate(lines):
        if line.startswith('#') and name_clean.lower() in line.lower():
            start = i
            level = len(line) - len(line.lstrip('#'))
            break
    if start is None:
        text = content[:max_chars]
    else:
        end = len(lines)
        for j in range(start + 1, len(lines)):
            if lines[j].startswith('#'):
                this_level = len(lines[j]) - len(lines[j].lstrip('#'))
                if this_level <= level:
                    end = j
                    break
        text = '\n'.join(lines[start:end])
    text = re.sub(r'[#*_`]', '', text)
    text = re.sub(r'\n+', ' ', text).strip()
    if len(text) > max_chars:
        text = text[:max_chars].rsplit(' ', 1)[0] + "…"
    return text or "Sin descripción disponible."


def load_characters(list_file: str):
    characters = []
    with open(list_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = [p.strip() for p in line.split('|')]
            if len(parts) < 4:
                continue
            aventura, nombre, tipo, fuente = parts[0], parts[1], parts[2], parts[3]
            imagen = parts[4] if len(parts) > 4 else ""
            slug = slugify(nombre)
            summary = extract_summary(fuente, nombre)
            characters.append({
                "aventura": aventura,
                "nombre": nombre,
                "tipo": tipo,
                "slug": slug,
                "summary": summary,
                "imagen": imagen,
                "fuente": fuente,
            })
    return characters


def make_portrait(src_path: str, dest_path: str, size: int = 160):
    if not HAS_PIL or not os.path.isfile(src_path):
        return False
    try:
        img = Image.open(src_path)
        img.thumbnail((size, size), Image.Resampling.LANCZOS)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(dest_path, "JPEG", quality=85)
        return True
    except Exception as e:
        print(f"  Aviso: no se pudo procesar imagen {src_path}: {e}")
        return False


def copy_source_md(src_path: str, md_dir: str, slug: str) -> str:
    """Copia el Markdown de fuente a web/md/ y devuelve la ruta relativa web."""
    if not os.path.isfile(src_path):
        return ""
    # Nombre de archivo seguro
    base = os.path.basename(src_path)
    dest_name = f"{slug}--{base}"
    dest_path = os.path.join(md_dir, dest_name)
    try:
        shutil.copy2(src_path, dest_path)
        return f"md/{dest_name}"
    except Exception as e:
        print(f"  Aviso: no se pudo copiar {src_path}: {e}")
        return ""


def fill_sheet(character: dict, out_path: str):
    if not HAS_PYPDF or not os.path.isfile(SHEET_SOURCE):
        if os.path.isfile(SHEET_SOURCE):
            shutil.copy2(SHEET_SOURCE, out_path)
        else:
            with open(out_path, 'w') as f:
                f.write(f"Hoja no disponible. Personaje: {character['nombre']}\n")
        return

    reader = PdfReader(SHEET_SOURCE)
    writer = PdfWriter()
    writer.append(reader)

    values = {
        FIELD_MAP["name"]: character["nombre"],
        FIELD_MAP["race"]: character["tipo"],
        FIELD_MAP["class"]: character.get("aventura", ""),
        FIELD_MAP["alignment"]: "Ver fuente",
        FIELD_MAP["level"]: "1",
    }
    writer.update_page_form_field_values(writer.pages[0], values)
    with open(out_path, "wb") as f:
        writer.write(f)


def process_characters(characters, webdir):
    pdf_dir = os.path.join(webdir, "pdf")
    portraits_dir = os.path.join(webdir, "portraits")
    md_dir = os.path.join(webdir, "md")
    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(portraits_dir, exist_ok=True)
    os.makedirs(md_dir, exist_ok=True)

    for c in characters:
        # PDF relleno
        pdf_out = os.path.join(pdf_dir, f"{c['slug']}.pdf")
        fill_sheet(c, pdf_out)

        # Retrato pequeño
        portrait_out = os.path.join(portraits_dir, f"{c['slug']}.jpg")
        if c["imagen"] and make_portrait(c["imagen"], portrait_out):
            c["portrait_web"] = f"portraits/{c['slug']}.jpg"
        else:
            c["portrait_web"] = ""

        # Copia del Markdown de fuente
        c["md_web"] = copy_source_md(c["fuente"], md_dir, c["slug"])

        extras = []
        if c["portrait_web"]:
            extras.append("retrato")
        if c["md_web"]:
            extras.append("md")
        extra_str = " + ".join(extras) if extras else "solo PDF"
        print(f"  {c['nombre']} -> pdf/{c['slug']}.pdf ({extra_str})")


def write_index(characters, webdir):
    index_path = os.path.join(webdir, "index.html")
    with open(index_path, 'w', encoding='utf-8') as idx:
        idx.write("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Oneshots &amp; Campaigns — Personajes</title>
<link rel="stylesheet" href="style.css">
<style>
.card { border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin: 1rem 0; background: #faf8fc; overflow: auto; }
.card h2 { margin-top: 0; }
.meta { color: #666; font-size: 0.9rem; }
.summary { margin: 0.5rem 0; }
.links a { margin-right: 1rem; }
.portrait { float: right; max-width: 120px; height: auto; border-radius: 6px; margin-left: 1rem; }
</style>
</head>
<body>
<h1>Personajes de Oneshots &amp; Campaigns</h1>
<p>Resumen de fichas. Cada PDF es una hoja de DnD 5e rellenada con los datos básicos del personaje. Los Markdown de fuente están copiados en <code>md/</code>.</p>
""")
        for c in characters:
            img_html = ""
            if c.get("portrait_web"):
                img_html = f'<img class="portrait" src="{c["portrait_web"]}" alt="{c["nombre"]}">'
            md_link = ""
            if c.get("md_web"):
                md_link = f'<a href="{c["md_web"]}">Ver fuente (MD)</a>'
            else:
                md_link = f'<a href="../{c["fuente"]}">Ver fuente</a>'
            idx.write(f"""
<div class="card">
  {img_html}
  <h2>{c["nombre"]}</h2>
  <div class="meta">{c["aventura"]} · {c["tipo"]}</div>
  <div class="summary">{c["summary"]}</div>
  <div class="links">
    <a href="pdf/{c["slug"]}.pdf">Hoja PDF rellena</a>
    {md_link}
  </div>
</div>
""")
        idx.write("</body></html>\n")
    print(f"Index generado: {index_path}")


def main():
    if len(sys.argv) < 3:
        print("Uso: generate_sheets.py <pj.txt|pnj.txt|--all> <webdir>")
        sys.exit(1)
    arg = sys.argv[1]
    webdir = sys.argv[2]
    os.makedirs(webdir, exist_ok=True)

    if arg == "--all":
        chars = []
        for lf in ("pj.txt", "pnj.txt"):
            if os.path.isfile(lf):
                chars.extend(load_characters(lf))
        process_characters(chars, webdir)
        write_index(chars, webdir)
    else:
        chars = load_characters(arg)
        process_characters(chars, webdir)
        print("(Index no regenerado; usa --all o make sheets)")


if __name__ == '__main__':
    main()
