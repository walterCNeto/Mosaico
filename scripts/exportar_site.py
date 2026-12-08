"""Exporta os CSVs para os JSONs que a página (docs/) lê.

Uso:  python scripts/exportar_site.py
Rodar depois de atualizar dados/distribuicao.csv ou dados/plano-leitura.csv.
"""
import csv, json
from pathlib import Path
from distribuir import capitulos, link_ara

raiz = Path(__file__).resolve().parents[1]
out = raiz / "docs" / "data"; out.mkdir(parents=True, exist_ok=True)

def ler(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))

blocos = ler(raiz / "dados" / "distribuicao.csv")
prontos = {"revisado", "digitalizado", "encadernado"}
json.dump([{"b": int(r["bloco"]), "c": r["codigo"], "v": r["volume"], "i": r["inicio"], "f": r["fim"],
            "n": int(r["versiculos"]), "s": r["status"], "t": r["tipo"],
            "caps": [[f"{n} {c}", link_ara(l, c)] for l, c, n in capitulos(r["inicio"], r["fim"])],
            "pdf": f'folhas/{int(r["bloco"]):03d}-{r["codigo"]}.pdf'} for r in blocos],
          open(out / "blocos.json", "w", encoding="utf-8"), ensure_ascii=False)
escritos = sum(int(r["versiculos"]) for r in blocos if r["status"] in prontos | {"escrito"})
json.dump({"total": sum(int(r["versiculos"]) for r in blocos), "escritos": escritos,
           "blocos": len(blocos), "blocos_prontos": sum(1 for r in blocos if r["status"] in prontos)},
          open(out / "progresso.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump([{"s": int(r["semana"]), "d": r["domingo"], "de": r["de"], "ate": r["ate"]}
           for r in ler(raiz / "dados" / "plano-leitura.csv")],
          open(out / "plano.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok", escritos)
