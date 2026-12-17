#!/usr/bin/env python3
"""Comprime i modelli .glb del gioco kamidana con meshopt (gltfpack) in una cartella di uscita.

Non tocca mai i file di partenza: scrive solo nella cartella di uscita, che deve essere diversa.
Dopo la compressione controlla ogni file: stessi nomi di nodi e materiali (il gioco assegna i materiali
per nome di slot), stessi attributi (TEXCOORD_0 e COLOR_0 compresi), nessuna trasformazione aggiunta
ai nodi e nessun KHR_texture_transform (il gioco sostituisce i materiali e lo perderebbe).
Un file che non supera il controllo non viene lasciato nella cartella di uscita.

Il sito legge sia i modelli compressi sia quelli non compressi: il decodificatore
media/kamidana/meshopt_decoder.js si scarica solo se un modello lo richiede.

Uso (dalla radice del repository; serve Node.js per gltfpack):
  python3 tools/kamidana_comprimi.py --uscita /tmp/kamidana_compressi
  python3 tools/kamidana_comprimi.py --ingresso media/kamidana --uscita /tmp/k --livello esatto

Livelli:
  alto    (predefinito) meshopt + normali e colori a 8 bit, posizioni e UV in virgola mobile.
          Resa a occhio identica; scarto medio per pixel sotto 1/255 nelle prove.
  esatto  meshopt senza quantizzazione: file piu grandi, geometria invariata.

Per sostituire i modelli del sito, dopo la verifica visiva, si copiano a mano i file dalla cartella di uscita.
Solo libreria standard.
"""
import argparse
import gzip
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
VERSIONE_GLTFPACK = "1.3.0"
OPZIONI = {
    "alto": ["-cc", "-vpf", "-vtf", "-kv", "-kn", "-km", "-ke"],
    "esatto": ["-c", "-noq", "-kv", "-kn", "-km", "-ke"],
}


def leggi_json(percorso):
    dati = percorso.read_bytes()
    if dati[:4] != b"glTF":
        raise ValueError("non è un .glb")
    lung = struct.unpack("<I", dati[12:16])[0]
    return json.loads(dati[20:20 + lung])


def firma(g):
    nodi = sorted(n.get("name", "") for n in g.get("nodes", []) if n.get("name"))
    mat = sorted(m.get("name", "") for m in g.get("materials", []))
    attr = sorted(tuple(sorted(p["attributes"])) for m in g.get("meshes", []) for p in m["primitives"])
    trasf = sum(1 for n in g.get("nodes", []) if any(k in n for k in ("scale", "matrix", "translation", "rotation")))
    return nodi, mat, attr, trasf


def controlla(orig, nuovo):
    a, b = leggi_json(orig), leggi_json(nuovo)
    fa, fb = firma(a), firma(b)
    problemi = []
    for nome, x, y in zip(("nomi dei nodi", "nomi dei materiali", "attributi", "trasformazioni dei nodi"), fa, fb):
        if x != y:
            problemi.append(nome)
    if "KHR_texture_transform" in json.dumps(b):
        problemi.append("KHR_texture_transform")
    return problemi


def comando_gltfpack():
    if shutil.which("gltfpack"):
        return ["gltfpack"]
    if shutil.which("npx"):
        return ["npx", "--yes", "gltfpack@" + VERSIONE_GLTFPACK]
    sys.exit("Serve gltfpack (npm install -g gltfpack) oppure Node.js con npx.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ingresso", default=str(RADICE / "media" / "kamidana"))
    ap.add_argument("--uscita", required=True)
    ap.add_argument("--livello", choices=sorted(OPZIONI), default="alto")
    arg = ap.parse_args()
    ing, usc = Path(arg.ingresso).resolve(), Path(arg.uscita).resolve()
    if ing == usc:
        sys.exit("La cartella di uscita deve essere diversa da quella di ingresso.")
    usc.mkdir(parents=True, exist_ok=True)
    file = sorted(ing.glob("*.glb"))
    if not file:
        sys.exit("Nessun .glb in " + str(ing))
    gp = comando_gltfpack()
    tot_a = tot_b = gz_a = gz_b = 0
    scartati = []
    for f in file:
        dest = usc / f.name
        r = subprocess.run(gp + ["-i", str(f), "-o", str(dest)] + OPZIONI[arg.livello], capture_output=True, text=True)
        if r.returncode != 0 or not dest.exists():
            scartati.append((f.name, "gltfpack: " + (r.stderr.strip().splitlines() or ["errore"])[-1]))
            continue
        problemi = controlla(f, dest)
        if problemi:
            dest.unlink()
            scartati.append((f.name, ", ".join(problemi)))
            continue
        a, b = f.read_bytes(), dest.read_bytes()
        tot_a += len(a); tot_b += len(b)
        gz_a += len(gzip.compress(a, 9)); gz_b += len(gzip.compress(b, 9))
    print(f"Livello {arg.livello}: {len(file) - len(scartati)} di {len(file)} modelli compressi in {usc}")
    if tot_a:
        print(f"Peso: {tot_a / 1e6:.2f} MB -> {tot_b / 1e6:.2f} MB ({100 * tot_b / tot_a:.0f}%)")
        print(f"Con gzip: {gz_a / 1e6:.2f} MB -> {gz_b / 1e6:.2f} MB")
    for nome, motivo in scartati:
        print(f"SCARTATO {nome}: {motivo}")
    return 1 if scartati else 0


if __name__ == "__main__":
    sys.exit(main())
