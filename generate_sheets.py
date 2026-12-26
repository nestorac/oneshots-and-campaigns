#!/usr/bin/env python3
"""
Genera dos PDF por cada personaje a partir de un único MD:

- Narrativa: solo el contenido bajo ## Narrativa (exploración / roleo)
- Estratégica: hoja DnD 5e rellenada con los datos bajo ## Estratégica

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

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
    from reportlab.lib.units import cm
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

SHEET_SOURCE = "tools/sheets/hoja_pj_dnd5e.pdf"

FIELD_MAP = {
    "name": "text_1weyj",
    "race": "text_3urha",
    "class": "text_4ukbt",
    "alignment": "text_5dsdi",
    "level": "text_6mnxb",
    "str": "text_23pthx",
    "str_mod": "text_24imzb",
    "dex": "text_26jkkf",
    "dex_mod": "text_27qbxl",
    "con": "text_28awod",
    "con_mod": "text_29mwcm",
    "int": "text_31dott",
    "int_mod": "text_30nien",
    "wis": "text_34avru",
    "wis_mod": "text_35vpzz",
    "cha": "text_32sjya",
    "cha_mod": "text_33kngx",
}


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:80]


def split_md(md_content: str) -> tuple[str, str]:
    """Separa el MD en parte narrativa y parte estratégica."""
    narrative = []
    strategic = []
    current = narrative  # por defecto todo es narrativo si no hay secciones

    for line in md_content.splitlines():
        if re.match(r'^##\s+Narrativa', line, re.I):
            current = narrative
            continue
        if re.match(r'^##\s+Estrat[eé]gica', line, re.I):
            current = strategic
            continue
        current.append(line)

    return '\n'.join(narrative).strip(), '\n'.join(strategic).strip()


def extract_stats(strategic_content: str) -> dict:
    stats = {}
    m = re.search(r'\*\*Clase:\*\*\s*([^*\n]+)', strategic_content)
    if m:
        stats["class"] = m.group(1).strip()
    m = re.search(r'\*\*Nivel:\*\*\s*(\d+)', strategic_content)
    if m:
        stats["level"] = m.group(1)
    m = re.search(r'\*\*Puntos de golpe:\*\*\s*([^*\n]+)', strategic_content)
    if m:
        stats["hp"] = m.group(1).strip()
    m = re.search(r'\*\*Clase de armadura:\*\*\s*([^*\n]+)', strategic_content)
    if m:
        stats["ac"] = m.group(1).strip()

    m = re.search(
        r'\|\s*Fuerza\s*\|.*?\n\|[-| ]+\n\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|',
        strategic_content, re.DOTALL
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


def extract_summary(narrative_content: str, max_chars: int = 420) -> str:
    char_m = re.search(r'\*\*Carácter:\*\*\s*([^*\n]+)', narrative_content)
    lazo_m = re.search(r'\*\*Lazo con la aventura:\*\*\s*([^*\n]+)', narrative_content)
    if char_m and lazo_m:
        summary = f"{char_m.group(1).strip()} {lazo_m.group(1).strip()}"
    elif char_m:
        summary = char_m.group(1).strip()
    else:
        paragraphs = [p.strip() for p in narrative_content.split('\n\n') if len(p.strip()) > 40 and not p.strip().startswith('#')]
        summary = paragraphs[0] if paragraphs else narrative_content[:max_chars]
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

            md_content = ""
            if os.path.isfile(fuente):
                with open(fuente, 'r', encoding='utf-8') as mf:
                    md_content = mf.read()

            narrative, strategic = split_md(md_content)
            stats = extract_stats(strategic or md_content)
            summary = extract_summary(narrative or md_content)

            characters.append({
                "aventura": aventura,
                "nombre": nombre,
                "tipo": tipo,
                "slug": slug,
                "summary": summary,
                "imagen": imagen,
                "fuente": fuente,
                "stats": stats,
                "narrative": narrative or md_content,
                "strategic": strategic,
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


def fill_strategic_sheet(character: dict, out_path: str):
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


def make_narrative_pdf(character: dict, out_path: str):
    if not HAS_REPORTLAB:
        with open(out_path.replace(".pdf", ".txt"), "w", encoding="utf-8") as f:
            f.write(character.get("narrative", "Sin contenido narrativo"))
        return

    doc = SimpleDocTemplate(out_path, pagesize=A4,
                            rightMargin=1.5*cm, leftMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleChar", parent=styles["Title"], fontSize=18, spaceAfter=12))
    styles.add(ParagraphStyle(name="BodyChar", parent=styles["BodyText"], fontSize=11, leading=14, spaceAfter=8))
    styles.add(ParagraphStyle(name="MetaChar", parent=styles["Normal"], fontSize=10, textColor="gray", spaceAfter=12))

    story = []
    story.append(Paragraph(character["nombre"], styles["TitleChar"]))
    meta = f"{character['aventura']} · {character['tipo']}"
    stats = character.get("stats", {})
    if stats.get("class"):
        meta += f" · {stats['class']}"
    if stats.get("level"):
        meta += f" (Nivel {stats['level']})"
    story.append(Paragraph(meta, styles["MetaChar"]))

    if character.get("portrait_web") and os.path.isfile(os.path.join("web", character["portrait_web"])):
        try:
            img_path = os.path.join("web", character["portrait_web"])
            story.append(RLImage(img_path, width=3.5*cm, height=3.5*cm))
            story.append(Spacer(1, 0.4*cm))
        except Exception:
            pass

    content = character.get("narrative", "")
    content = re.sub(r'!\[.*?\]\(.*?\)', '', content)
    for para in content.split('\n\n'):
        para = para.strip()
        if not para:
            continue
        para = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', para)
        para = re.sub(r'\*(.*?)\*', r'<i>\1</i>', para)
        para = para.replace('\n', '<br/>')
        if para.startswith('#'):
            story.append(Paragraph(para.lstrip('#').strip(), styles["Heading2"]))
        else:
            story.append(Paragraph(para, styles["BodyChar"]))

    doc.build(story)


def process_characters(characters, webdir):
    strat_dir = os.path.join(webdir, "pdf", "strategic")
    narr_dir = os.path.join(webdir, "pdf", "narrative")
    portraits_dir = os.path.join(webdir, "portraits")
    md_dir = os.path.join(webdir, "md")
    os.makedirs(strat_dir, exist_ok=True)
    os.makedirs(narr_dir, exist_ok=True)
    os.makedirs(portraits_dir, exist_ok=True)
    os.makedirs(md_dir, exist_ok=True)

    for c in characters:
        strat_out = os.path.join(strat_dir, f"{c['slug']}.pdf")
        fill_strategic_sheet(c, strat_out)

        narr_out = os.path.join(narr_dir, f"{c['slug']}.pdf")
        make_narrative_pdf(c, narr_out)

        portrait_out = os.path.join(portraits_dir, f"{c['slug']}.jpg")
        if c["imagen"] and make_portrait(c["imagen"], portrait_out):
            c["portrait_web"] = f"portraits/{c['slug']}.jpg"
        else:
            c["portrait_web"] = ""

        c["md_web"] = copy_source_md(c["fuente"], md_dir, c["slug"])
        print(f"  {c['nombre']} -> estratégica + narrativa")


def write_index(characters, webdir):
    index_path = os.path.join(webdir, "index.html")
    with open(index_path, 'w', encoding='utf-8') as idx:
        idx.write("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#3a2c4a">
<title>Oneshots &amp; Campaigns — Personajes</title>
<link rel="stylesheet" href="style.css">
<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon-192.png">
</head>
<body>
<h1>Personajes de Oneshots &amp; Campaigns</h1>
<p>Cada personaje tiene dos versiones generadas desde el mismo Markdown:</p>
<ul>
<li><strong>Narrativa</strong> — solo la descripción (exploración y roleo)</li>
<li><strong>Estratégica</strong> — hoja DnD 5e rellenada (combates serios)</li>
</ul>
""")
        for c in characters:
            img_html = ""
            if c.get("portrait_web"):
                img_html = f'<div class="portrait-wrap"><img class="portrait" src="{c["portrait_web"]}" alt="{c["nombre"]}"></div>'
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
            md_link = f'<a href="{c["md_web"]}">Fuente MD</a>' if c.get("md_web") else ""
            idx.write(f"""
<div class="card">
  {img_html}
  <div class="card-content">
    <h2>{c["nombre"]}</h2>
    <div class="meta">{c["aventura"]} · {c["tipo"]}</div>
    {stats_html}
    <div class="summary">{c["summary"]}</div>
    <div class="links">
      <a href="pdf/narrative/{c["slug"]}.pdf">Ficha narrativa</a>
      <a href="pdf/strategic/{c["slug"]}.pdf">Ficha estratégica</a>
      {md_link}
    </div>
  </div>
</div>
""")
        idx.write("""
<script>
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('./sw.js');
  });
}
</script>
</body></html>
""")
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
