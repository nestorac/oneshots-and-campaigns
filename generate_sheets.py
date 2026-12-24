#!/usr/bin/env python3
"""
Genera fichas PDF rellenas y un index.html.

Mapeo basado en posiciones reales de los campos de la hoja DnD 5e.
Rellena nombre, raza, clase, nivel, alineamiento y los seis atributos
con sus modificadores.

Uso: python3 generate_sheets.py --all web
"""

import sys
import os
import re
import shutil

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

# Campos identificados por posición (y desde arriba del PDF)
FIELD_MAP = {
    # Cabecera
    "name": "text_1weyj",          # y≈757 x=27
    "race": "text_3urha",          # y≈735 x=26
    "class": "text_4ukbt",         # y≈736 x=148
    "alignment": "text_5dsdi",     # y≈714 x=26
    "level": "text_6mnxb",         # y≈714 x=149
    # Atributos (cajas grandes izquierda)
    "str": "text_23pthx",          # y≈636 x=45  (caja grande)
    "str_mod": "text_24imzb",      # y≈641 x=138
    "dex": "text_26jkkf",          # y≈564 x=32  (caja grande)
    "dex_mod": "text_27qbxl",      # y≈555 x=66
    "con": "text_28awod",          # y≈445 x=32  (caja grande)
    "con_mod": "text_29mwcm",      # y≈437 x=66
    "int": "text_31dott",          # y≈299 x=32  (caja grande)
    "int_mod": "text_30nien",      # y≈291 x=64
    "wis": "text_34avru",          # y≈293 x=138
    "wis_mod": "text_35vpzz",      # y≈284 x=173
    "cha": "text_32sjya",          # y≈467 x=138
    "cha_mod": "text_33kngx",      # y≈457 x=171
}


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:80]


def extract_stats(md_content: str) -> dict:
    stats = {}
    m = re.search(r'\*\*Clase:\*\*\s*([^*\n]+)', md_content)
    if m:
        stats["class"] = m.group(1).strip()
    m = re.search(r'\*\*Nivel:\*\*\s*(\d+)', md_content)
    if m:
        stats["level"] = m.group(1)
    m = re.search(r'\*\*Puntos de golpe:\*\*\s*([^*\n]+)', md_content)
    if m:
        stats["hp"] = m.group(1).strip()
    m = re.search(r'\*\*Clase de armadura:\*\*\s*([^*\n]+)', md_content)
    if m:
        stats["ac"] = m.group(1).strip()

    # Tabla de atributos
    m = re.search(
        r'\|\s*Fuerza\s*\|.*?\n\|[-| ]+\n\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|',
        md_content, re.DOTALL
    )
    if m:
        def parse_score(cell):
            cell = cell.strip()
            score_m = re.match(r'(\d+)', cell)
            mod_m = re.search(r'\(([+-]\d+)\)', cell)
            return {
                "score": score_m.group(1) if score_m else "",
                "mod": mod_m.group(1) if mod_m else ""
            }
        stats["str"] = parse_score(m.group(1))
        stats["dex"] = parse_score(m.group(2))
        stats["con"] = parse_score(m.group(3))
        stats["int"] = parse_score(m.group(4))
        stats["wis"] = parse_score(m.group(5))
        stats["cha"] = parse_score(m.group(6))
    return stats


def extract_summary(source_path: str, character_name: str, max_chars: int = 420) -> str:
    if not os.path.isfile(source_path):
        return "Descripción no disponible."
    with open(source_path, 'r', encoding='utf-8') as f:
        content = f.read()
    char_m = re.search(r'\*\*Carácter:\*\*\s*([^*\n]+)', content)
    lazo_m = re.search(r'\*\*Lazo con la aventura:\*\*\s*([^*\n]+)', content)
    if char_m and lazo_m:
        summary = f"{char_m.group(1).strip()} {lazo_m.group(1).strip()}"
    elif char_m:
        summary = char_m.group(1).strip()
    else:
        paragraphs = [p.strip() for p in content.split('\n\n') if len(p.strip()) > 40 and not p.strip().startswith('#')]
        summary = paragraphs[0] if paragraphs else content[:max_chars]
    summary = re.sub(r'[#*_`]', '', summary)
    summary = re.sub(r'\s+', ' ', summary).strip()
    if len(summary) > max_chars:
        summary = summary[:max_chars].rsplit(' ', 1)[0] + "…"
    return summary or "Sin descripción disponible."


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
            stats = {}
            if os.path.isfile(fuente):
                with open(fuente, 'r', encoding='utf-8') as mf:
                    stats = extract_stats(mf.read())
            characters.append({
                "aventura": aventura,
                "nombre": nombre,
                "tipo": tipo,
                "slug": slug,
                "summary": summary,
                "imagen": imagen,
                "fuente": fuente,
                "stats": stats,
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
    except Exception:
        return False


def copy_source_md(src_path: str, md_dir: str, slug: str) -> str:
    if not os.path.isfile(src_path):
        return ""
    base = os.path.basename(src_path)
    dest_name = f"{slug}--{base}"
    dest_path = os.path.join(md_dir, dest_name)
    try:
        shutil.copy2(src_path, dest_path)
        return f"md/{dest_name}"
    except Exception:
        return ""


def fill_sheet(character: dict, out_path: str):
    if not HAS_PYPDF or not os.path.isfile(SHEET_SOURCE):
        if os.path.isfile(SHEET_SOURCE):
            shutil.copy2(SHEET_SOURCE, out_path)
        return

    reader = PdfReader(SHEET_SOURCE)
    writer = PdfWriter()
    writer.append(reader)

    stats = character.get("stats", {})
    values = {
        FIELD_MAP["name"]: character["nombre"],
        FIELD_MAP["race"]: character["tipo"],
        FIELD_MAP["class"]: stats.get("class", ""),
        FIELD_MAP["alignment"]: "Ver ficha",
        FIELD_MAP["level"]: stats.get("level", "1"),
    }

    for abil in ("str", "dex", "con", "int", "wis", "cha"):
        data = stats.get(abil)
        if isinstance(data, dict):
            score_key = FIELD_MAP.get(abil)
            mod_key = FIELD_MAP.get(f"{abil}_mod")
            if score_key and data.get("score"):
                values[score_key] = data["score"]
            if mod_key and data.get("mod"):
                values[mod_key] = data["mod"]

    try:
        writer.update_page_form_field_values(writer.pages[0], values)
    except Exception as e:
        print(f"  (aviso al rellenar {character['nombre']}: {e})")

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
        pdf_out = os.path.join(pdf_dir, f"{c['slug']}.pdf")
        fill_sheet(c, pdf_out)

        portrait_out = os.path.join(portraits_dir, f"{c['slug']}.jpg")
        if c["imagen"] and make_portrait(c["imagen"], portrait_out):
            c["portrait_web"] = f"portraits/{c['slug']}.jpg"
        else:
            c["portrait_web"] = ""

        c["md_web"] = copy_source_md(c["fuente"], md_dir, c["slug"])
        print(f"  {c['nombre']} -> pdf + {'retrato' if c['portrait_web'] else ''} + md")


def write_index(characters, webdir):
    index_path = os.path.join(webdir, "index.html")
    with open(index_path, 'w', encoding='utf-8') as idx:
        idx.write("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Oneshots &amp; Campaigns — Personajes</title>
<style>
.card { border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin: 1rem 0; background: #faf8fc; overflow: auto; }
.card h2 { margin-top: 0; }
.meta { color: #666; font-size: 0.9rem; }
.summary { margin: 0.5rem 0; line-height: 1.4; }
.links a { margin-right: 1rem; }
.portrait { float: right; max-width: 120px; height: auto; border-radius: 6px; margin-left: 1rem; }
.stats { font-size: 0.85rem; color: #555; margin-top: 0.3rem; }
</style>
</head>
<body>
<h1>Personajes de Oneshots &amp; Campaigns</h1>
<p>Fichas listas para jugar. Cada PDF es una hoja de DnD 5e rellenada con nombre, raza, clase, nivel y atributos.</p>
""")
        for c in characters:
            img_html = ""
            if c.get("portrait_web"):
                img_html = f'<img class="portrait" src="{c["portrait_web"]}" alt="{c["nombre"]}">'
            stats = c.get("stats", {})
            stats_html = ""
            if stats.get("class") or stats.get("hp"):
                parts = []
                if stats.get("class"):
                    parts.append(stats["class"])
                if stats.get("level"):
                    parts.append(f"Nivel {stats['level']}")
                if stats.get("hp"):
                    parts.append(f"PG {stats['hp']}")
                if stats.get("ac"):
                    parts.append(f"CA {stats['ac']}")
                stats_html = f'<div class="stats">{" · ".join(parts)}</div>'
            md_link = f'<a href="{c["md_web"]}">Ver ficha completa</a>' if c.get("md_web") else ""
            idx.write(f"""
<div class="card">
  {img_html}
  <h2>{c["nombre"]}</h2>
  <div class="meta">{c["aventura"]} · {c["tipo"]}</div>
  {stats_html}
  <div class="summary">{c["summary"]}</div>
  <div class="links">
    <a href="pdf/{c["slug"]}.pdf">Hoja PDF</a>
    {md_link}
  </div>
</div>
""")
        idx.write("</body></html>\n")
    print(f"Index generado: {index_path}")


def main():
    if len(sys.argv) < 3:
        print("Uso: generate_sheets.py --all web")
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
        print("Usa --all para generar todo")


if __name__ == '__main__':
    main()
