#!/usr/bin/env python3
"""Narra un guion con la voz de Daniela (es_AR) usando sherpa-onnx, 100% local.

Uso: python narrar.py guion.txt salida.wav [--velocidad 1.0]
     python narrar.py - salida.wav            (lee el texto de stdin)
"""
import argparse, os, re, sys, time
import numpy as np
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
    "hijo": "ijjjo",      # el modelo pronuncia mal /x/ en "hijo"; con tres j sale bien
    "hija": "ijjja",
    "hijos": "ijjjos",
    "hijas": "ijjjas",
}

# Pausas EXACTAS en segundos, insertadas como silencio digital entre frases.
PAUSAS = {
    "suspensivos": 0.35,   # ...
    "exclamacion": 0.2,    # !
    "coma": 0.3,           # , ; :
    "punto": 0.4,          # . ? y saltos de línea (no definido por el usuario: valor por defecto)
}
UMBRAL_SILENCIO = 0.01     # amplitud bajo la cual se recorta el silencio propio del modelo

def partir(texto: str):
    """Devuelve [(frase, pausa_en_segundos), ...]. La puntuación se conserva en la frase
    (para la entonación) y la pausa posterior se fija por la regla de PAUSAS."""
    texto = texto.replace("…", "...")
    texto = re.sub(r"\s*\n\s*", " \n ", texto)
    piezas = re.findall(r"[^,;:.!?\n]+(?:\.\.\.|[,;:.!?]+)?|\n", texto)
    out, buf = [], ""
    for p in piezas:
        if p == "\n":
            if out and out[-1][1] == 0: out[-1] = (out[-1][0], PAUSAS["punto"])
            continue
        p = p.strip()
        if not p: continue
        fin = re.search(r"(\.\.\.|[,;:.!?]+)$", p)
        marca = fin.group(1) if fin else ""
        if "..." in marca: pausa = PAUSAS["suspensivos"]
        elif "!" in marca: pausa = PAUSAS["exclamacion"]
        elif any(c in marca for c in ",;:"): pausa = PAUSAS["coma"]
        elif marca: pausa = PAUSAS["punto"]
        else: pausa = 0
        if re.fullmatch(r"[¡¿\s]*", re.sub(r"[,;:.!?]+$", "", p)):  # trozo sin palabras
            continue
        out.append((p, pausa))
    if out: out[-1] = (out[-1][0], 0)   # sin silencio al final
    return out

def recortar(x: np.ndarray, sr: int) -> np.ndarray:
    idx = np.where(np.abs(x) > UMBRAL_SILENCIO)[0]
    if len(idx) == 0: return x
    m = int(0.005 * sr)
    return x[max(idx[0] - m, 0): idx[-1] + m + 1]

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
    ap.add_argument("--verbose", action="store_true")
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
    trozos, sr, detalle = [], None, []
    for frase, pausa in partir(texto):
        audio = tts.generate(frase, sid=0, speed=a.velocidad)
        sr = audio.sample_rate
        trozos.append(recortar(np.asarray(audio.samples, dtype=np.float32), sr))
        if pausa:
            trozos.append(np.zeros(int(round(pausa * sr)), dtype=np.float32))
        detalle.append((frase, pausa))
    salida = np.concatenate(trozos)
    sf.write(a.salida, salida, sr)
    if a.verbose:
        for f, p in detalle: print(f"  {p:.2f}s <- {f[:70]}")
    print(f"{a.salida}: {len(salida)/sr:.1f}s de audio en {time.time()-t:.1f}s")

if __name__ == "__main__":
    main()
