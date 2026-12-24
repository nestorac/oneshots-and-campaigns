#!/usr/bin/env python3
"""
Genera fichas PDF (copia de la hoja DnD rellenable) para cada personaje
y un index.html con resumen de todas las fichas y enlaces a los PDF.

Uso:
  python3 generate_sheets.py pj.txt web
  python3 generate_sheets.py pnj.txt web
  python3 generate_sheets.py --all web   # procesa pj.txt y pnj.txt y genera index combinado
"""

import sys
import os
import re
import shutil
from pathlib import Path

SHEET_SOURCE = "tools/sheets/hoja_pj_dnd5e.pdf"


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


def copy_sheets(characters, webdir):
    pdf_dir = os.path.join(webdir, "pdf")
    os.makedirs(pdf_dir, exist_ok=True)
    sheet_exists = os.path.isfile(SHEET_SOURCE)
    if not sheet_exists:
        print(f"Aviso: no se encontró {SHEET_SOURCE}")
    for c in characters:
        pdf_out = os.path.join(pdf_dir, f"{c['slug']}.pdf")
        if sheet_exists:
            shutil.copy2(SHEET_SOURCE, pdf_out)
        else:
            with open(pdf_out, 'w') as pf:
                pf.write(f"Hoja DnD no disponible. Personaje: {c['nombre']}\n")
        print(f"  {c['nombre']} -> pdf/{c['slug']}.pdf")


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
</style>
</head>
<body>
<h1>Personajes de Oneshots &amp; Campaigns</h1>
<p>Resumen de fichas. Cada enlace PDF abre una copia de la hoja rellenable de DnD 5e.</p>
""")
        for c in characters:
            img_html = ""
            if c["imagen"] and os.path.isfile(c["imagen"]):
                img_html = f'<img class="portrait" src="../{c["imagen"]}" alt="{c["nombre"]}" style="float:right; max-width:100px;">'
            idx.write(f"""
<div class="card">
  {img_html}
  <h2>{c["nombre"]}</h2>
  <div class="meta">{c["aventura"]} · {c["tipo"]}</div>
  <div class="summary">{c["summary"]}</div>
  <div class="links">
    <a href="pdf/{c["slug"]}.pdf">Hoja PDF rellenable</a>
    <a href="../{c["fuente"]}">Ver fuente</a>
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
        copy_sheets(chars, webdir)
        write_index(chars, webdir)
    else:
        chars = load_characters(arg)
        copy_sheets(chars, webdir)
        print("(Index no regenerado; usa --all o make sheets para el index combinado)")


if __name__ == '__main__':
    main()
