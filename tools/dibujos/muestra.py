"""Hoja de contacto para revisar dibujos: python tools/dibujos/muestra.py salida.png id id ...  (o modulo:desde:hasta)"""
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import generar
from PIL import Image, ImageDraw


def main():
    ids = []
    for a in sys.argv[2:]:
        if ":" in a:
            m, i, j = a.split(":")
            k = [q for q in generar.D if generar.ORIGEN[q] == m]
            ids += k[int(i or 0):int(j) if j else None]
        else:
            ids.append(a)
    raros = [i for i in generar.D if i not in generar.BY_ID]
    if raros:
        print("IDS DESCONOCIDOS:", raros)
    N, w, h = 7, 280, 176
    S = Image.new("RGB", (N * (w + 4), ((len(ids) - 1) // N + 1) * (h + 18)), "#111")
    t = ImageDraw.Draw(S)
    with ProcessPoolExecutor(9) as ex:
        for k, (i, im) in enumerate(zip(ids, ex.map(generar.prueba, ids))):
            x, y = k % N * (w + 4), k // N * (h + 18)
            if isinstance(im, str):
                print(i, "ERROR", im)
                continue
            im.thumbnail((w, h))
            S.paste(im, (x, y))
            t.text((x + 2, y + h + 2), i[:44], fill="white")
    S.save(sys.argv[1])
    print(len(ids))


if __name__ == "__main__":
    main()
