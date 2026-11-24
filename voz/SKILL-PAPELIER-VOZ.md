# Bloque de voz para la skill de Papelier

Reemplaza el punto "3. **Voz.**" de la sección 3 (Flujo de video) en tu skill de claude.ai.
Además: quitá `voz_kokoro.py` de la lista de scripts del encabezado (Kokoro ya no se usa).

3. **Voz.** Dos opciones, en este orden:
   - **Opción 1 (predeterminada): Daniela (es_AR, argentina), local.** Usarla siempre salvo que el usuario pida otra cosa o se necesite voz masculina o expresividad que ella no da.
     - Se genera en el propio entorno (sin créditos, sin cuenta, sin descargas externas): `voz/setup.sh` una vez por sesión (instala `sherpa-onnx==1.13.8`, NO la 2.x, y baja el modelo de GitHub releases; Hugging Face está bloqueado) y luego `voz/.venv/bin/python voz/narrar.py guion.txt narracion.wav`. Código en el repo `plan-docente-ia`, carpeta `voz/`.
     - Como el `.wav` queda en el entorno, es la voz **final**: no hace falta pedirle al usuario que adjunte nada.
     - Es una sola voz femenina, sin etiquetas de emoción: `narrar.py` borra los `[corchetes]`. Escribir el guion con puntuación clara y frases cortas; las siglas se pronuncian por letras (IA → "i a"): agregar las que suenen mal a `PRONUNCIACION` en `narrar.py`.
     - **Atribución obligatoria al publicar** (CC BY-SA 4.0, dataset OpenSLR 61): copiar el texto de `voz/ATRIBUCION.md` en la descripción del video. Queda pendiente verificar si la cláusula ShareAlike aplica al audio generado; si el usuario duda para una pieza de marca, ofrecer ElevenLabs.
   - **Opción 2: ElevenLabs**, modelo `eleven_v4`, con etiquetas de emoción entre corchetes (`[excited]`, `[playful]`, `[warm]`, `[whispering]`, `[inhales deeply]`, `[giggles]`). Usarla cuando el usuario la pida, cuando haga falta voz masculina o mayor expresividad, o cuando la pieza sea sensible a la licencia de Daniela.
     - Voz masculina amigable: **Tomás**, `gpNJzVUAYfxYn4LZQs0k` (acento argentino).
     - Voz femenina presentadora: **Julieta**, `YLtqUTaEXb7a9MAYuJu4` (rioplatense, expresiva).
     - Generar la locución completa en una sola llamada, en el flow `fp4M63BO0BA5ZUDcixPP` si sigue disponible.
     - El entorno NO puede descargar archivos de ElevenLabs. Pasarle al usuario los links de las tomas (con `creative_get_flow_run_status`; vencen en ~2–3 h) y pedirle que adjunte el MP3 elegido.
     - Mientras tanto, armar el video con la voz de Daniela como borrador y entregarlo.
   - **Créditos:** la cuenta gratis de ElevenLabs tiene 10.000 créditos por período. Antes de generar, estimar con `estimate_only: true`. eleven_v4 cuesta unos 18 créditos por segundo de voz y, por defecto, genera 2 tomas. Si no alcanzan los créditos: 1) pedir una sola toma (`generations_count: 1`); 2) usar `eleven_flash_v2_5` (la mitad del costo, sin etiquetas de emoción: sacarlas del texto). Decirle al usuario qué modelo se usó.
   - **Créditos ElevenLabs:** ver el texto original de la skill (estimar con `estimate_only: true`; `eleven_v4` ~18 créditos/s; alternativa `eleven_flash_v2_5` sin etiquetas).
