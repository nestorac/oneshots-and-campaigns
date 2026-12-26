# Makefile para generar el sitio web de personajes en web/
# Uso:
#   make          → genera index.html con resumen de todas las fichas
#   make pj       → copia la hoja DnD rellenable para cada PJ
#   make pnj      → copia la hoja DnD rellenable para cada PNJ
#   make sheets   → genera todas las fichas PDF + index.html
#   make serve    → sirve el sitio (solo regenera si hace falta)

.PHONY: all pj pnj sheets clean serve

WEBDIR = web
STAMP = $(WEBDIR)/.sheets.stamp

all: sheets

# Stamp file: only regenerates when sources change
$(STAMP): generate_sheets.py pj.txt pnj.txt
	@mkdir -p $(WEBDIR)
	python3 generate_sheets.py --all $(WEBDIR)
	@touch $(STAMP)

sheets: $(STAMP)

pj: generate_sheets.py pj.txt
	@mkdir -p $(WEBDIR)/pdf
	python3 generate_sheets.py pj.txt $(WEBDIR)

pnj: generate_sheets.py pnj.txt
	@mkdir -p $(WEBDIR)/pdf
	python3 generate_sheets.py pnj.txt $(WEBDIR)

clean:
	rm -f $(WEBDIR)/index.html $(STAMP)
	rm -rf $(WEBDIR)/pdf $(WEBDIR)/portraits $(WEBDIR)/md

serve: all
	@echo "Sirviendo web/ en http://localhost:8000"
	cd $(WEBDIR) && python3 -m http.server 8000

# Para Cloudflare Pages: publica el directorio web/
# El sitio incluye style.css, manifest.json, sw.js e iconos para PWA y diseño responsive.
