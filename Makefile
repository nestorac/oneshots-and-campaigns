# Makefile para generar el sitio web de personajes en web/
# Uso: make (desde la raíz del repositorio)
# Genera web/index.html, web/pj.html, web/pnj.html y web/style.css

.PHONY: all clean serve

WEBDIR = web

all: $(WEBDIR)/index.html $(WEBDIR)/pj.html $(WEBDIR)/pnj.html $(WEBDIR)/style.css

$(WEBDIR)/style.css:
	@mkdir -p $(WEBDIR)
	@echo "/* Estilos básicos para el sitio de personajes */" > $(WEBDIR)/style.css
	@echo "body { font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }" >> $(WEBDIR)/style.css
	@echo "h1, h2 { color: #3a2c4a; }" >> $(WEBDIR)/style.css
	@echo "table { width: 100%; border-collapse: collapse; margin: 1rem 0; }" >> $(WEBDIR)/style.css
	@echo "th, td { border: 1px solid #ddd; padding: 0.5rem; text-align: left; }" >> $(WEBDIR)/style.css
	@echo "th { background: #f0e8f6; }" >> $(WEBDIR)/style.css
	@echo "a { color: #7d4fa0; }" >> $(WEBDIR)/style.css
	@echo "img.portrait { max-width: 120px; height: auto; border-radius: 4px; }" >> $(WEBDIR)/style.css

$(WEBDIR)/pj.html: pj.txt $(WEBDIR)/style.css
	@mkdir -p $(WEBDIR)
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Personajes Jugadores</title><link rel="stylesheet" href="style.css"></head><body>' > $(WEBDIR)/pj.html
	@echo '<h1>Personajes Jugadores (PJ)</h1>' >> $(WEBDIR)/pj.html
	@echo '<p><a href="index.html">← Inicio</a> · <a href="pnj.html">Ver PNJ</a></p>' >> $(WEBDIR)/pj.html
	@echo '<table><thead><tr><th>Aventura</th><th>Nombre</th><th>Tipo</th><th>Fuente</th><th>Imagen</th><th>PDF</th></tr></thead><tbody>' >> $(WEBDIR)/pj.html
	@grep -v '^#' pj.txt | grep -v '^$$' | while IFS='|' read -r aventura nombre tipo fuente imagen pdf; do \
		echo "<tr><td>$$aventura</td><td>$$nombre</td><td>$$tipo</td><td><a href=\"../$$fuente\">ver</a></td>" >> $(WEBDIR)/pj.html; \
		if [ -n "$$imagen" ]; then echo "<td><img class=\"portrait\" src=\"../$$imagen\" alt=\"$$nombre\"></td>"; else echo "<td>—</td>"; fi >> $(WEBDIR)/pj.html; \
		if [ -n "$$pdf" ]; then echo "<td><a href=\"../$$pdf\">PDF</a></td>"; else echo "<td>—</td>"; fi >> $(WEBDIR)/pj.html; \
		echo "</tr>" >> $(WEBDIR)/pj.html; \
	done
	@echo '</tbody></table></body></html>' >> $(WEBDIR)/pj.html

$(WEBDIR)/pnj.html: pnj.txt $(WEBDIR)/style.css
	@mkdir -p $(WEBDIR)
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Personajes No Jugadores</title><link rel="stylesheet" href="style.css"></head><body>' > $(WEBDIR)/pnj.html
	@echo '<h1>Personajes No Jugadores (PNJ) y Jefes</h1>' >> $(WEBDIR)/pnj.html
	@echo '<p><a href="index.html">← Inicio</a> · <a href="pj.html">Ver PJ</a></p>' >> $(WEBDIR)/pnj.html
	@echo '<table><thead><tr><th>Aventura</th><th>Nombre</th><th>Tipo</th><th>Fuente</th><th>Imagen</th><th>PDF</th></tr></thead><tbody>' >> $(WEBDIR)/pnj.html
	@grep -v '^#' pnj.txt | grep -v '^$$' | while IFS='|' read -r aventura nombre tipo fuente imagen pdf; do \
		echo "<tr><td>$$aventura</td><td>$$nombre</td><td>$$tipo</td><td><a href=\"../$$fuente\">ver</a></td>" >> $(WEBDIR)/pnj.html; \
		if [ -n "$$imagen" ]; then echo "<td><img class=\"portrait\" src=\"../$$imagen\" alt=\"$$nombre\"></td>"; else echo "<td>—</td>"; fi >> $(WEBDIR)/pnj.html; \
		if [ -n "$$pdf" ]; then echo "<td><a href=\"../$$pdf\">PDF</a></td>"; else echo "<td>—</td>"; fi >> $(WEBDIR)/pnj.html; \
		echo "</tr>" >> $(WEBDIR)/pnj.html; \
	done
	@echo '</tbody></table></body></html>' >> $(WEBDIR)/pnj.html

$(WEBDIR)/index.html: $(WEBDIR)/style.css
	@mkdir -p $(WEBDIR)
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Oneshots &amp; Campaigns — Personajes</title><link rel="stylesheet" href="style.css"></head><body>' > $(WEBDIR)/index.html
	@echo '<h1>Personajes de Oneshots &amp; Campaigns</h1>' >> $(WEBDIR)/index.html
	@echo '<p>Listado de PJ y PNJ extraídos de las aventuras del repositorio.</p>' >> $(WEBDIR)/index.html
	@echo '<ul>' >> $(WEBDIR)/index.html
	@echo '<li><a href="pj.html">Personajes Jugadores (PJ)</a></li>' >> $(WEBDIR)/index.html
	@echo '<li><a href="pnj.html">Personajes No Jugadores (PNJ) y Jefes</a></li>' >> $(WEBDIR)/index.html
	@echo '</ul>' >> $(WEBDIR)/index.html
	@echo '<p>Para añadir personajes edita <code>pj.txt</code> o <code>pnj.txt</code> en la raíz y ejecuta <code>make</code>.</p>' >> $(WEBDIR)/index.html
	@echo '<p>Los PDF y Markdown originales están enlazados desde las tablas.</p>' >> $(WEBDIR)/index.html
	@echo '</body></html>' >> $(WEBDIR)/index.html

clean:
	rm -f $(WEBDIR)/index.html $(WEBDIR)/pj.html $(WEBDIR)/pnj.html $(WEBDIR)/style.css

serve: all
	@echo "Sirviendo web/ en http://localhost:8000 (Ctrl+C para detener)"
	cd $(WEBDIR) && python3 -m http.server 8000

# Para publicar en Cloudflare Pages: apunta el directorio de publicación a web/
# (el contenido de web/ es el sitio estático listo)
