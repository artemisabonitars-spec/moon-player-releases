# Catálogo de audífonos de Moon Player

`v1.json` es una versión compacta de la base de datos de [OPRA](https://github.com/opra-project/OPRA)
(«Open Profiles for Revealing Audio»), que reúne ecualizaciones de la comunidad: AutoEQ, oratory1990,
Rtings y otros. Moon Player la usa para dibujar la firma sonora de cada audífono en su ecualizador.

- Los datos tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es), la
  misma que en OPRA. Cada medición conserva a su autor (`author`) y a quien midió (`by`).
- Cambios respecto al original: solo entran las ecualizaciones hacia el objetivo de Harman, se juntan
  los modelos repetidos y se abrevian los nombres de los campos.
- La parte de AutoEQ viene de [AutoEq](https://github.com/jaakkopasanen/AutoEq), con licencia MIT,
  © 2018-2022 Jaakko Pasanen.
- Se actualiza sola cada lunes (`.github/workflows/audifonos.yml`). A mano:
  `python3 audifonos/generar.py database_v1.jsonl audifonos/v1.json`.
