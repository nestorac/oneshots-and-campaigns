# Makefile para generar el sitio web de personajes
# Uso: make (dentro de web/)
# Genera index.html, pj.html, pnj.html y copia estilos

.PHONY: all clean serve

all: index.html pj.html pnj.html style.css

style.css:
	@echo "/* Estilos básicos para el sitio de personajes */" > style.css
	@echo "body { font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }" >> style.css
	@echo "h1, h2 { color: #3a2c4a; }" >> style.css
	@echo "table { width: 100%; border-collapse: collapse; margin: 1rem 0; }" >> style.css
	@echo "th, td { border: 1px solid #ddd; padding: 0.5rem; text-align: left; }" >> style.css
	@echo "th { background: #f0e8f6; }" >> style.css
	@echo "a { color: #7d4fa0; }" >> style.css
	@echo "img.portrait { max-width: 120px; height: auto; border-radius: 4px; }" >> style.css

pj.html: pj.txt style.css
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Personajes Jugadores</title><link rel="stylesheet" href="style.css"></head><body>' > pj.html
	@echo '<h1>Personajes Jugadores (PJ)</h1>' >> pj.html
	@echo '<p><a href="index.html">← Inicio</a> · <a href="pnj.html">Ver PNJ</a></p>' >> pj.html
	@echo '<table><thead><tr><th>Aventura</th><th>Nombre</th><th>Tipo</th><th>Fuente</th><th>Imagen</th><th>PDF</th></tr></thead><tbody>' >> pj.html
	@grep -v '^#' pj.txt | grep -v '^$$' | while IFS='|' read -r aventura nombre tipo fuente imagen pdf; do \
		echo "<tr><td>$$aventura</td><td>$$nombre</td><td>$$tipo</td><td><a href=\"../$$fuente\">ver</a></td>" >> pj.html; \
		if [ -n "$$imagen" ]; then echo "<td><img class=\"portrait\" src=\"../$$imagen\" alt=\"$$nombre\"></td>"; else echo "<td>—</td>"; fi >> pj.html; \
		if [ -n "$$pdf" ]; then echo "<td><a href=\"../$$pdf\">PDF</a></td>"; else echo "<td>—</td>"; fi >> pj.html; \
		echo "</tr>" >> pj.html; \
	done
	@echo '</tbody></table></body></html>' >> pj.html

pnj.html: pnj.txt style.css
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Personajes No Jugadores</title><link rel="stylesheet" href="style.css"></head><body>' > pnj.html
	@echo '<h1>Personajes No Jugadores (PNJ) y Jefes</h1>' >> pnj.html
	@echo '<p><a href="index.html">← Inicio</a> · <a href="pj.html">Ver PJ</a></p>' >> pnj.html
	@echo '<table><thead><tr><th>Aventura</th><th>Nombre</th><th>Tipo</th><th>Fuente</th><th>Imagen</th><th>PDF</th></tr></thead><tbody>' >> pnj.html
	@grep -v '^#' pnj.txt | grep -v '^$$' | while IFS='|' read -r aventura nombre tipo fuente imagen pdf; do \
		echo "<tr><td>$$aventura</td><td>$$nombre</td><td>$$tipo</td><td><a href=\"../$$fuente\">ver</a></td>" >> pnj.html; \
		if [ -n "$$imagen" ]; then echo "<td><img class=\"portrait\" src=\"../$$imagen\" alt=\"$$nombre\"></td>"; else echo "<td>—</td>"; fi >> pnj.html; \
		if [ -n "$$pdf" ]; then echo "<td><a href=\"../$$pdf\">PDF</a></td>"; else echo "<td>—</td>"; fi >> pnj.html; \
		echo "</tr>" >> pnj.html; \
	done
	@echo '</tbody></table></body></html>' >> pnj.html

index.html: style.css
	@echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Oneshots &amp; Campaigns — Personajes</title><link rel="stylesheet" href="style.css"></head><body>' > index.html
	@echo '<h1>Personajes de Oneshots &amp; Campaigns</h1>' >> index.html
	@echo '<p>Listado de PJ y PNJ extraídos de las aventuras del repositorio.</p>' >> index.html
	@echo '<ul>' >> index.html
	@echo '<li><a href="pj.html">Personajes Jugadores (PJ)</a></li>' >> index.html
	@echo '<li><a href="pnj.html">Personajes No Jugadores (PNJ) y Jefes</a></li>' >> index.html
	@echo '</ul>' >> index.html
	@echo '<p>Para añadir personajes edita <code>pj.txt</code> o <code>pnj.txt</code> y ejecuta <code>make</code>.</p>' >> index.html
	@echo '<p>Los PDF y Markdown originales están enlazados desde las tablas.</p>' >> index.html
	@echo '</body></html>' >> index.html

clean:
	rm -f index.html pj.html pnj.html style.css

serve: all
	@echo "Sirviendo en http://localhost:8000 (Ctrl+C para detener)"
	python3 -m http.server 8000

# Para publicar en Cloudflare Pages: sube el contenido de web/ (o configura el directorio de build)
