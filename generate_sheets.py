#!/usr/bin/env python3
"""
Genera fichas de personajes (HTML con pandoc y PDF básico con reportlab)
a partir de pj.txt o pnj.txt.

Uso: python3 generate_sheets.py pj.txt web
"""

import sys
import os
import re
import subprocess
import tempfile
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:80]


def extract_section(source_path: str, character_name: str) -> str:
    """Extrae la sección del Markdown que corresponde al personaje."""
    if not os.path.isfile(source_path):
        return f"# {character_name}\n\nFuente no encontrada: {source_path}\n"
    with open(source_path, 'r', encoding='utf-8') as f:
        content = f.read()
    # Buscar heading que contenga el nombre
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
        # Si no hay sección, devolver todo el archivo
        return content
    # Extraer hasta el siguiente heading del mismo nivel o superior
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith('#'):
            this_level = len(lines[j]) - len(lines[j].lstrip('#'))
            if this_level <= level:
                end = j
                break
    return '\n'.join(lines[start:end])


def generate_html(md_content: str, out_path: str, title: str, image_path: str = ""):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    # Prepend image if exists
    full_md = md_content
    if image_path and os.path.isfile(image_path):
        full_md = f"![{title}]({image_path})\n\n" + full_md
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as tmp:
        tmp.write(full_md)
        tmp_path = tmp.name
    try:
        subprocess.run(
            ['pandoc', tmp_path, '-o', out_path,
             '--standalone', '--metadata', f'title={title}',
             '--css', '../style.css',
             '-V', 'lang=es'],
            check=True, capture_output=True
        )
    except subprocess.CalledProcessError as e:
        # Fallback simple HTML
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(f"<html><head><title>{title}</title><link rel='stylesheet' href='../style.css'></head><body>")
            f.write(f"<h1>{title}</h1><pre>{md_content}</pre></body></html>")
    finally:
        os.unlink(tmp_path)


def generate_pdf(md_content: str, out_path: str, title: str, image_path: str = ""):
    if not HAS_REPORTLAB:
        # Crear un placeholder
        with open(out_path.replace('.pdf', '.txt'), 'w') as f:
            f.write(f"PDF no generado (falta reportlab o motor). Contenido:\n\n{md_content}")
        return
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc = SimpleDocTemplate(out_path, pagesize=A4,
                            rightMargin=1.5*cm, leftMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleStyle', parent=styles['Heading1'], fontSize=16, spaceAfter=12))
    styles.add(ParagraphStyle(name='BodyStyle', parent=styles['Normal'], fontSize=10, leading=13, spaceAfter=6))
    story = []
    story.append(Paragraph(title, styles['TitleStyle']))
    if image_path and os.path.isfile(image_path):
        try:
            img = Image(image_path, width=6*cm, height=6*cm)
            story.append(img)
            story.append(Spacer(1, 0.5*cm))
        except Exception:
            pass
    # Texto simple (sin markdown completo)
    text = re.sub(r'[#*_`]', '', md_content)
    for para in text.split('\n\n'):
        if para.strip():
            story.append(Paragraph(para.strip().replace('\n', ' '), styles['BodyStyle']))
    doc.build(story)


def process_list(list_file: str, webdir: str, kind: str):
    html_dir = os.path.join(webdir, 'html')
    pdf_dir = os.path.join(webdir, 'pdf')
    os.makedirs(html_dir, exist_ok=True)
    os.makedirs(pdf_dir, exist_ok=True)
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
            section = extract_section(fuente, nombre)
            # HTML
            html_out = os.path.join(html_dir, f"{slug}.html")
            generate_html(section, html_out, nombre, imagen)
            # PDF
            pdf_out = os.path.join(pdf_dir, f"{slug}.pdf")
            generate_pdf(section, pdf_out, nombre, imagen)
            print(f"  {kind}: {nombre} -> html/{slug}.html , pdf/{slug}.pdf")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Uso: generate_sheets.py <pj.txt|pnj.txt> <webdir>")
        sys.exit(1)
    process_list(sys.argv[1], sys.argv[2], os.path.basename(sys.argv[1]))
