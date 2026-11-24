#!/usr/bin/env bash
# Instala el motor de voz y descarga la voz de Daniela (es_AR). Idempotente.
set -euo pipefail
cd "$(dirname "$0")"
MODELO=vits-piper-es_AR-daniela-high
URL=https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$MODELO.tar.bz2

[ -d .venv ] || python3 -m venv .venv
# Versión fija: la 2.x ya no trae el fonemizador espeak y falla con "no frontend available".
.venv/bin/pip install -q "sherpa-onnx==1.13.8" numpy soundfile

mkdir -p modelos
if [ ! -f "modelos/$MODELO/es_AR-daniela-high.onnx" ]; then
  curl -fsSL "$URL" -o "modelos/$MODELO.tar.bz2"
  tar xjf "modelos/$MODELO.tar.bz2" -C modelos
  rm "modelos/$MODELO.tar.bz2"
fi
echo "Listo. Uso: voz/.venv/bin/python voz/narrar.py guion.txt salida.wav"
