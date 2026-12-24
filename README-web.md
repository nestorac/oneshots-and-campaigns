# Sitio web de personajes (generado en web/)

Los listados de personajes y el generador del sitio están en la raíz del repositorio. El directorio `web/` contiene únicamente el sitio estático generado, listo para publicar directamente en Cloudflare Pages.

## Uso

1. Edita `pj.txt` y/o `pnj.txt` (en la raíz) para añadir o modificar personajes.
2. Ejecuta `make` desde la raíz del repositorio.
3. El sitio se genera en `web/` (`index.html`, `pj.html`, `pnj.html`, `style.css`).
4. Para probar localmente: `make serve` (sirve el contenido de `web/`).

## Publicación en Cloudflare Pages

- Conecta el repositorio a Cloudflare Pages.
- Establece el **directorio de publicación** (output directory) como `web/`.
- No hace falta comando de build si generas los HTML localmente y los subes, o configura el comando de build como `make` y el directorio de salida como `web/`.

El sitio enlaza a los Markdown y PDF del repositorio mediante rutas relativas (`../`).

## Formato de los listados

Cada línea de `pj.txt` o `pnj.txt` tiene el formato:

```
aventura | nombre | tipo | archivo_fuente | imagen | pdf
```

Las líneas que empiezan por `#` se ignoran.
