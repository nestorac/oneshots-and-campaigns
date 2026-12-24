# Sitio web de personajes

Este directorio genera un sitio estático con el listado de Personajes Jugadores (PJ) y Personajes No Jugadores (PNJ) de las aventuras del repositorio.

## Uso

1. Edita `pj.txt` y/o `pnj.txt` para añadir o modificar personajes.
2. Ejecuta `make` dentro de esta carpeta.
3. Abre `index.html` en el navegador o ejecuta `make serve` para probar localmente.

## Publicación en Cloudflare

El contenido generado (HTML + CSS) se puede publicar directamente en Cloudflare Pages:

- Conecta el repositorio a Cloudflare Pages.
- Establece el directorio de build como `web/` (o configura un comando de build `cd web && make`).
- El sitio servirá los HTML estáticos y enlazará a los PDF y Markdown del repositorio (ajusta las rutas si usas un dominio personalizado).

## Formato de los listados

Cada línea de `pj.txt` o `pnj.txt` tiene el formato:

```
aventura | nombre | tipo | archivo_fuente | imagen | pdf
```

Las líneas que empiezan por `#` se ignoran.
