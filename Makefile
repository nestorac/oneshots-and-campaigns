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

all: sheets $(WEBDIR)/style.css

$(WEBDIR)/style.css:
	@mkdir -p $(WEBDIR)
	@echo "/* Estilos básicos */" > $(WEBDIR)/style.css
	@echo "body { font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }" >> $(WEBDIR)/style.css
	@echo "h1, h2 { color: #3a2c4a; }" >> $(WEBDIR)/style.css
	@echo "a { color: #7d4fa0; }" >> $(WEBDIR)/style.css
	@echo "img.portrait { max-width: 120px; height: auto; border-radius: 4px; }" >> $(WEBDIR)/style.css

# Stamp file: only regenerates when sources change
$(STAMP): generate_sheets.py pj.txt pnj.txt
	@mkdir -p $(WEBDIR)/pdf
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
	rm -f $(WEBDIR)/index.html $(WEBDIR)/style.css $(STAMP)
	rm -rf $(WEBDIR)/pdf $(WEBDIR)/portraits $(WEBDIR)/md

serve: all
	@echo "Sirviendo web/ en http://localhost:8000"
	cd $(WEBDIR) && python3 -m http.server 8000

# Para Cloudflare Pages: publica el directorio web/
