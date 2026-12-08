"""Gera a distribuição dos 31.102 versículos em blocos contínuos para o Mosaico.

Uso:  python scripts/distribuir.py --membros 500 --reserva 0.10
Saída: dados/distribuicao.csv e dados/resumo.txt

Requer: pip install pythonbible  (só para a contagem de versículos por capítulo)
"""
import argparse, csv, math, random
from pathlib import Path
import pythonbible as pb

LIVROS = [
 ("GEN","Gênesis"),("EXO","Êxodo"),("LEV","Levítico"),("NUM","Números"),("DEU","Deuteronômio"),
 ("JOS","Josué"),("JUI","Juízes"),("RUT","Rute"),("1SA","1 Samuel"),("2SA","2 Samuel"),
 ("1RE","1 Reis"),("2RE","2 Reis"),("1CR","1 Crônicas"),("2CR","2 Crônicas"),("ESD","Esdras"),
 ("NEE","Neemias"),("EST","Ester"),("JOB","Jó"),("SAL","Salmos"),("PRO","Provérbios"),
 ("ECL","Eclesiastes"),("CAN","Cantares"),("ISA","Isaías"),("JER","Jeremias"),("LAM","Lamentações"),
 ("EZE","Ezequiel"),("DAN","Daniel"),("OSE","Oseias"),("JOE","Joel"),("AMO","Amós"),
 ("OBA","Obadias"),("JON","Jonas"),("MIQ","Miqueias"),("NAU","Naum"),("HAB","Habacuque"),
 ("SOF","Sofonias"),("AGE","Ageu"),("ZAC","Zacarias"),("MAL","Malaquias"),
 ("MAT","Mateus"),("MAR","Marcos"),("LUC","Lucas"),("JOA","João"),("ATO","Atos"),
 ("ROM","Romanos"),("1CO","1 Coríntios"),("2CO","2 Coríntios"),("GAL","Gálatas"),("EFE","Efésios"),
 ("FIL","Filipenses"),("COL","Colossenses"),("1TS","1 Tessalonicenses"),("2TS","2 Tessalonicenses"),
 ("1TI","1 Timóteo"),("2TI","2 Timóteo"),("TIT","Tito"),("FLM","Filemom"),("HEB","Hebreus"),
 ("TIA","Tiago"),("1PE","1 Pedro"),("2PE","2 Pedro"),("1JO","1 João"),("2JO","2 João"),
 ("3JO","3 João"),("JUD","Judas"),("APO","Apocalipse"),
]
USFM = ["GEN","EXO","LEV","NUM","DEU","JOS","JDG","RUT","1SA","2SA","1KI","2KI","1CH","2CH","EZR","NEH","EST",
        "JOB","PSA","PRO","ECC","SNG","ISA","JER","LAM","EZK","DAN","HOS","JOL","AMO","OBA","JON","MIC","NAM",
        "HAB","ZEP","HAG","ZEC","MAL","MAT","MRK","LUK","JHN","ACT","ROM","1CO","2CO","GAL","EPH","PHP","COL",
        "1TH","2TH","1TI","2TI","TIT","PHM","HEB","JAS","1PE","2PE","1JN","2JN","3JN","JUD","REV"]
EDICAO = "Almeida Revista e Atualizada (ARA), 2ª edição, Sociedade Bíblica do Brasil, 1993"
EDICAO_CURTA = "Almeida Revista e Atualizada (ARA)"

def link_ara(livro, cap):
    """Capítulo na ARA do YouVersion (bible.com, versão 1608, texto autorizado pela SBB)."""
    return f"https://www.bible.com/pt/bible/1608/{USFM[livro-1]}.{cap}.ARA"

def livro_de(ref):
    nome = ref.rsplit(" ", 1)[0]
    return next(i for i, (_, n) in enumerate(LIVROS, start=1) if n == nome)

def capitulos(inicio, fim):
    """Lista (livro, capítulo, nome) de todos os capítulos tocados por um bloco."""
    li, lf = livro_de(inicio), livro_de(fim)
    ci, cf = int(inicio.rsplit(" ", 1)[1].split(":")[0]), int(fim.rsplit(" ", 1)[1].split(":")[0])
    out = []
    for l in range(li, lf + 1):
        a = ci if l == li else 1
        b = cf if l == lf else pb.get_number_of_chapters([x for x in pb.Book if x.value <= 66][l-1])
        out += [(l, c, LIVROS[l-1][1]) for c in range(a, b + 1)]
    return out

VOLUMES = [(1,5,"I Pentateuco"),(6,10,"II Históricos A"),(11,17,"III Históricos B"),
           (18,22,"IV Poéticos"),(23,27,"V Profetas maiores"),(28,39,"VI Profetas menores"),
           (40,44,"VII Evangelhos e Atos"),(45,66,"VIII Epístolas e Apocalipse")]

def versiculos():
    v = []
    livros = [b for b in pb.Book if b.value <= 66]
    for i, b in enumerate(livros, start=1):
        for c in range(1, pb.get_number_of_chapters(b) + 1):
            for n in range(1, pb.get_number_of_verses(b, c) + 1):
                v.append((i, c, n))
    return v

def volume(i):
    return next(nome for a, z, nome in VOLUMES if a <= i <= z)

def ref(t):
    i, c, n = t
    return f"{LIVROS[i-1][1]} {c}:{n}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--membros", type=int, default=500)
    ap.add_argument("--reserva", type=float, default=0.10, help="blocos a mais que o número de membros, todos livres")
    ap.add_argument("--tolerancia", type=int, default=15, help="versículos de folga para cortar no fim de capítulo")
    ap.add_argument("--semente", type=int, default=2027)
    a = ap.parse_args()

    v = versiculos(); total = len(v)
    nblocos = math.ceil(a.membros * (1 + a.reserva))
    inicios_cap = {k for k, t in enumerate(v) if t[2] == 1}

    cortes = [0]
    for k in range(1, nblocos):
        ideal = round(k * total / nblocos)
        cands = [j for j in range(ideal - a.tolerancia, ideal + a.tolerancia + 1)
                 if j in inicios_cap and j > cortes[-1]]
        cortes.append(min(cands, key=lambda j: abs(j - ideal)) if cands else max(ideal, cortes[-1] + 1))
    cortes.append(total)

    # blocos a mais que os membros (folga), todos livres
    nres = nblocos - a.membros
    passo = nblocos / nres if nres else 0
    reserva = {round(passo * k + passo / 2) for k in range(nres)} if nres else set()

    out = Path(__file__).resolve().parents[1] / "dados"
    out.mkdir(exist_ok=True)
    tamanhos = []
    with open(out / "distribuicao.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["bloco","codigo","volume","inicio","fim","versiculos","tipo","membro","igreja","status"])
        for b in range(nblocos):
            ini, fim = v[cortes[b]], v[cortes[b+1]-1]
            n = cortes[b+1] - cortes[b]; tamanhos.append(n)
            cod = f"{LIVROS[ini[0]-1][0]}-{ini[1]:03d}-{ini[2]:03d}"
            w.writerow([b+1, cod, volume(ini[0]), ref(ini), ref(fim), n,
                        "membro", "", "", "a atribuir"])

    alinhados = sum(1 for c in cortes[1:-1] if c in inicios_cap)
    resumo = (f"Versículos: {total}\nBlocos: {nblocos} ({a.membros} membros + {nres} de folga, todos livres)\n"
              f"Média por bloco: {total/nblocos:.3f}\nMínimo: {min(tamanhos)}  Máximo: {max(tamanhos)}\n"
              f"Cortes no fim de capítulo: {alinhados} de {len(cortes)-2} ({alinhados/(len(cortes)-2):.3%})\n")
    (out / "resumo.txt").write_text(resumo, encoding="utf-8")
    print(resumo)

if __name__ == "__main__":
    main()
