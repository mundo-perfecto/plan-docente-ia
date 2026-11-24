#!/usr/bin/env python3
"""Narra un guion con la voz de Daniela (es_AR) usando sherpa-onnx, 100% local.

Uso: python narrar.py guion.txt salida.wav [--velocidad 1.0]
     python narrar.py - salida.wav            (lee el texto de stdin)
"""
import argparse, os, re, sys, time
import sherpa_onnx, soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = os.path.join(AQUI, "modelos", "vits-piper-es_AR-daniela-high")

# Cómo pronunciar siglas y marcas. Agregá las que se lean raro (clave en minúscula).
PRONUNCIACION = {
    "ia": "i a",
    "pdf": "pe de efe",
    "wifi": "güifi",
    "whatsapp": "guasap",
    "facebook": "feisbuk",
}

def limpiar(texto: str) -> str:
    texto = re.sub(r"\[[^\]]*\]", " ", texto)  # quita etiquetas de emoción estilo ElevenLabs
    texto = re.sub(r"[*_#>`]", "", texto)       # restos de markdown
    def sub(m):
        return PRONUNCIACION.get(m.group(0).lower(), m.group(0))
    texto = re.sub(r"\b[\wáéíóúñ]+\b", sub, texto, flags=re.I)
    return re.sub(r"[ \t]+", " ", texto).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("salida")
    ap.add_argument("--velocidad", type=float, default=1.0)
    a = ap.parse_args()
    if not os.path.isdir(MODELO):
        sys.exit("Falta el modelo. Corré primero: voz/setup.sh")
    texto = sys.stdin.read() if a.guion == "-" else open(a.guion, encoding="utf-8").read()
    texto = limpiar(texto)
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model=f"{MODELO}/es_AR-daniela-high.onnx",
            tokens=f"{MODELO}/tokens.txt", data_dir=f"{MODELO}/espeak-ng-data"),
        num_threads=4))
    tts = sherpa_onnx.OfflineTts(cfg)
    t = time.time()
    audio = tts.generate(texto, sid=0, speed=a.velocidad)
    sf.write(a.salida, audio.samples, audio.sample_rate)
    dur = len(audio.samples) / audio.sample_rate
    print(f"{a.salida}: {dur:.1f}s de audio en {time.time()-t:.1f}s")

if __name__ == "__main__":
    main()
