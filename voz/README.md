# Voz de narración

Predeterminada: **Daniela (es_AR)**, local, sin créditos ni cuenta. Segunda opción: ElevenLabs.

    voz/setup.sh                                   # una vez por sesión (instala y descarga ~115 MB)
    voz/.venv/bin/python voz/narrar.py guion.txt salida.wav

- Quita las etiquetas `[excited]` y similares (son de ElevenLabs y Daniela no las entiende).
- Siglas/marcas: editá `PRONUNCIACION` en `narrar.py` (ej. IA → "i a").
- Es una sola voz femenina, sin control de emoción. Para voz masculina o más expresiva, usar ElevenLabs.
- Publicar con la atribución de `ATRIBUCION.md`.
