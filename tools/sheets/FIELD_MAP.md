# Mapeo de campos de la hoja DnD 5e (tools/sheets/hoja_pj_dnd5e.pdf)
# Basado en posiciones de la página 1 (coordenadas y, x aproximadas)
#
# Campo PDF          | Posición aprox. | Uso
# -------------------|-----------------|----------------------------------
# text_1weyj         | y=757 x=27      | Nombre del personaje
# text_3urha         | y=735 x=26      | Raza / Tipo
# text_4ukbt         | y=736 x=148     | Clase / Vocación / Trasfondo
# text_5dsdi         | y=714 x=26      | Alineamiento / Notas
# text_6mnxb         | y=714 x=149     | Nivel / Experiencia
#
# Notas:
# - Los nombres de campo son generados automáticamente por el formulario.
# - Este mapeo cubre los datos básicos. Para rellenar atributos, habilidades,
#   equipo, etc., se puede ampliar el diccionario FIELD_MAP en generate_sheets.py
#   y extraer más datos de los Markdown fuente (p. ej. de pj_combat.md).
# - Para verificar o ajustar el mapeo, abre la hoja en un visor de PDF y
#   compara las posiciones de los campos.
