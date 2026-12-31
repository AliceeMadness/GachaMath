"""Dibuja las ilustraciones de las cartas sin retrato en docs/img/dibujos/.

python tools/dibujos/generar.py            solo las que falten
python tools/dibujos/generar.py --todo     todas
python tools/dibujos/generar.py id id ...  esas

Necesita numpy, scipy, matplotlib, networkx, mpmath y Pillow.
"""
import importlib, sys, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from cartas import CARDS
from escenas import D
import motor

OUT = Path(__file__).resolve().parent.parent.parent / "docs" / "img" / "dibujos"
MODULOS = ["analisis", "analisis2", "geometria", "geometria2", "algebra", "numeros", "topologia", "discreta", "azar", "aplicada", "personas", "acertijos", "ideas", "obras", "anem"]
BY_ID = {c["id"]: c for c in CARDS}
ORIGEN = {}
for _m in MODULOS:
    if (Path(__file__).parent / f"{_m}.py").exists():
        _antes = dict(D)
        importlib.import_module(_m)
        ORIGEN.update({k: _m for k in D if D[k] is not _antes.get(k)})


def dibuja(i):
    c = BY_ID.get(i, {"field": "ana", "tex": 1})
    motor.empieza(not c.get("tex"))
    D[i]()
    return motor.termina(c["field"], zlib.crc32(i.encode()))


def prueba(i):
    import traceback
    try:
        return dibuja(i)
    except Exception:
        motor.plt.close("all")
        return traceback.format_exc()[-400:]


def guarda(i):
    dibuja(i).save(OUT / f"{i}.webp", quality=82, method=6)
    return i


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    todas = [c["id"] for c in CARDS if not c.get("credit")]
    faltan = [i for i in todas if i not in D]
    if faltan:
        print(f"Sin dibujo ({len(faltan)}):", " ".join(faltan))
    args = sys.argv[1:]
    ids = todas if args == ["--todo"] else args or [i for i in todas if not (OUT / f"{i}.webp").exists()]
    with ProcessPoolExecutor(9) as ex:
        for k, i in enumerate(ex.map(guarda, [i for i in ids if i in D], chunksize=2), 1):
            if k % 100 == 0:
                print(k, flush=True)


if __name__ == "__main__":
    main()
