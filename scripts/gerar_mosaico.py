"""Gera o desenho do mosaico (peças irregulares) que revela uma palavra quando todos os blocos estão concluídos.

Uso:  python gerar_mosaico.py [--semente 2512]
Saída: docs/data/mosaico.json (uma peça por bloco) e docs/data/mosaico-previa.png (mosaico completo)
Requer: pip install shapely pillow numpy

As letras são desenhadas numa grade, como nos mosaicos de pedra, e a grade é tremida para que as peças
fiquem irregulares. O bloco 1 (Gênesis) fica no canto superior esquerdo e o último (Apocalipse) no
inferior direito, lendo em linhas como um texto.
"""
import argparse, csv, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw
from shapely.geometry import MultiPoint, Point, box
from shapely.ops import voronoi_diagram

RAIZ = Path(__file__).resolve().parents[1]
FUNDO = ["#0c296d", "#14357a", "#1d4289", "#2f56a3", "#3a63ad", "#0f2f74", "#23488f", "#4a72b8", "#16397f", "#5b80c2"]
LETRA = ["#d4a017", "#e0b13a", "#c8891c", "#f0c75e", "#b8860b", "#e6a93a", "#dcae4f", "#f2d27a"]
GLIFOS = {  # 6 colunas x 9 linhas, traço de 2 peças
 "J": ["..####", "....##", "....##", "....##", "....##", "....##", "##..##", "######", ".####."],
 "E": ["######", "######", "##....", "##....", "#####.", "##....", "##....", "######", "######"],
 "S": [".#####", "######", "##....", "#####.", ".#####", "....##", "....##", "######", "#####."],
 "U": ["##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "######", ".####."],
}
GL, GA, ESP = 6, 9, 1  # largura, altura e espaço entre letras (em peças)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--palavra", default="JESUS"); ap.add_argument("--semente", type=int, default=2512)
    ap.add_argument("--tremor", type=float, default=.33, help="0 = grade reta, .45 = bem irregular")
    a = ap.parse_args()
    with open(RAIZ / "dados" / "distribuicao.csv", encoding="utf-8-sig") as f:
        n = sum(1 for _ in csv.DictReader(f, delimiter=";"))
    rnd = random.Random(a.semente)

    larg_palavra = len(a.palavra) * GL + (len(a.palavra) - 1) * ESP
    cols = max(larg_palavra + 3, round(math.sqrt(n * 2.5)))
    rows = max(GA + 4, math.ceil(n / cols))
    lado = 32; W, H = cols * lado, rows * lado

    # letras na grade, centralizadas
    letra = set(); x0 = (cols - larg_palavra) // 2; y0 = (rows - GA) // 2
    for k, ch in enumerate(a.palavra):
        for r, linha in enumerate(GLIFOS[ch]):
            for c, v in enumerate(linha):
                if v == "#": letra.add((y0 + r, x0 + k * (GL + ESP) + c))
    posicoes = [(r, c) for r in range(rows) for c in range(cols)]
    sobra = len(posicoes) - n
    fundo = [p for p in posicoes if p not in letra and 0 < p[0] < rows - 1]
    if sobra > len(fundo): raise SystemExit("poucos blocos para desenhar a palavra")
    for p in rnd.sample(fundo, sobra): posicoes.remove(p)  # vizinhos crescem e ocupam o espaço

    sementes = [((c + .5 + rnd.uniform(-a.tremor, a.tremor)) * lado, (r + .5 + rnd.uniform(-a.tremor, a.tremor)) * lado)
                for r, c in posicoes]
    caixa = box(0, 0, W, H)
    polys = [g.intersection(caixa) for g in voronoi_diagram(MultiPoint(sementes), envelope=caixa).geoms]
    poly_de = {}
    for g in polys:
        for i, s in enumerate(sementes):
            if i not in poly_de and g.contains(Point(s)): poly_de[i] = g; break
    assert len(poly_de) == n

    saida, prev = [], Image.new("RGB", (W, H), "#f7f3ea"); dp = ImageDraw.Draw(prev)
    for i, (r, c) in enumerate(posicoes):  # posicoes já está em ordem de leitura
        g = poly_de[i]; eh_letra = (r, c) in letra
        cor = rnd.choice(LETRA if eh_letra else FUNDO)
        coords = [(round(x, 1), round(y, 1)) for x, y in g.exterior.coords[:-1]]
        saida.append({"b": i + 1, "p": " ".join(f"{x},{y}" for x, y in coords), "cor": cor, "l": eh_letra})
        dp.polygon(coords, fill=cor, outline="#f3f6fb", width=3)

    out = RAIZ / "docs" / "data"
    json.dump({"w": W, "h": H, "palavra": a.palavra, "pecas": saida}, open(out / "mosaico.json", "w"), separators=(",", ":"))
    prev.save(out / "mosaico-previa.png")
    print(f"{n} peças em {cols}x{rows}, {sum(p['l'] for p in saida)} formam a palavra")

if __name__ == "__main__":
    main()
