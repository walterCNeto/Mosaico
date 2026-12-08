"""Gera o plano de leitura semanal (Bíblia em 2027) e a pauta editorial base.

Uso:  python scripts/plano_leitura.py --inicio 2027-01-03 --fim 2027-12-25
Saída: dados/plano-leitura.csv e registro/pauta-editorial.csv
"""
import argparse, csv
from datetime import date, timedelta
from pathlib import Path
from distribuir import versiculos, ref, LIVROS

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inicio", default="2027-01-03")  # domingo
    ap.add_argument("--fim", default="2027-12-25")
    a = ap.parse_args()
    ini, fim = date.fromisoformat(a.inicio), date.fromisoformat(a.fim)
    semanas = (fim - ini).days // 7 + 1
    v = versiculos(); total = len(v)
    caps = [k for k, t in enumerate(v) if t[2] == 1]
    cortes = [0]
    for s in range(1, semanas):
        ideal = round(s * total / semanas)
        cortes.append(min((c for c in caps if c > cortes[-1]), key=lambda c: abs(c - ideal)))
    cortes.append(total)

    raiz = Path(__file__).resolve().parents[1]
    marcos = {"2027-03-13": "Lançamento e sorteio (sábado)", "2027-04-10": "Primeira sessão de escrita",
              "2027-09-25": "Encerramento da escrita", "2027-12-25": "Culto de dedicação (sábado de Natal)"}
    with open(raiz/"dados"/"plano-leitura.csv", "w", newline="", encoding="utf-8-sig") as f1, \
         open(raiz/"registro"/"pauta-editorial.csv", "w", newline="", encoding="utf-8-sig") as f2:
        w1, w2 = csv.writer(f1, delimiter=";"), csv.writer(f2, delimiter=";")
        w1.writerow(["semana","domingo","de","ate","capitulos","versiculos","versiculos_por_dia"])
        w2.writerow(["semana","domingo","trecho","dom_convite","ter_estudo","qui_depoimento","sex_pagina","marco","status"])
        for s in range(semanas):
            d = ini + timedelta(weeks=s)
            a0, a1 = v[cortes[s]], v[cortes[s+1]-1]
            n = cortes[s+1] - cortes[s]
            nc = sum(1 for c in caps if cortes[s] <= c < cortes[s+1])
            trecho = f"{ref(a0).rsplit(':',1)[0]} a {ref(a1).rsplit(':',1)[0]}"
            w1.writerow([s+1, d.isoformat(), ref(a0), ref(a1), nc, n, f"{n/7:.3f}".replace(".", ",")])
            m = next((t for k, t in marcos.items() if d <= date.fromisoformat(k) < d + timedelta(weeks=1)), "")
            w2.writerow([s+1, d.isoformat(), trecho, "", "", "", "", m, "a planejar"])
    print(f"{semanas} semanas, média {total/semanas:.3f} versículos por semana")

if __name__ == "__main__":
    main()
