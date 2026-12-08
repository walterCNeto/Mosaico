"""Gera o título MOSAICO feito de peças de mosaico (SVG) para o topo do site.

Uso:  python gerar_titulo.py [--texto MOSAICO] [--espaco 0.16]
Saída: docs/img/titulo-mosaico.svg
Fonte: Josefin Sans Bold (SIL Open Font License), em scripts/fontes.
Requer: pip install shapely pillow numpy opencv-python
"""
import argparse, random
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import unary_union, voronoi_diagram

RAIZ = Path(__file__).resolve().parents[1]
# as mesmas cores do vitral que revela JESUS: azuis do logo e dourados
AZUIS = ["#3a63ad", "#4a72b8", "#5b80c2", "#7396d0", "#98b3e2", "#b3c8ea", "#dbe5f7", "#ffffff"]
DOURADOS = ["#c8891c", "#d4a017", "#e0b13a", "#e6a93a", "#f0c75e", "#f2d27a"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--texto", default="MOSAICO")
    ap.add_argument("--espaco", type=float, default=0.15, help="espaço entre letras, em fração da altura")
    ap.add_argument("--peca", type=float, default=15, help="tamanho médio das peças, em pixels")
    ap.add_argument("--semente", type=int, default=7)
    ap.add_argument("--dourado", type=float, default=.38, help="fração de peças douradas")
    ap.add_argument("--vao_min", type=float, default=.12, help="vãos internos menores que esta fração da letra são preenchidos")
    ap.add_argument("--engrossar", type=int, default=11, help="quanto engrossar o traço das letras, em pixels")
    a = ap.parse_args()
    rnd = random.Random(a.semente)
    fonte = ImageFont.truetype(str(RAIZ / "scripts/fontes/JosefinSans-Bold.ttf"), 260)

    # desenha as letras com espaçamento próprio
    larg = [fonte.getbbox(c)[2] - fonte.getbbox(c)[0] for c in a.texto]
    esp = int(260 * a.espaco)
    W = sum(larg) + esp * (len(a.texto) - 1) + 40
    img = Image.new("L", (W + 80, 380), 0); d = ImageDraw.Draw(img); x = 20
    for c, w in zip(a.texto, larg):
        d.text((x - fonte.getbbox(c)[0] + 40, 50), c, font=fonte, fill=255); x += w + esp
    m = np.array(img)
    if a.engrossar > 0:  # letras mais encorpadas: dilata o traço com um disco
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.engrossar + 1, 2 * a.engrossar + 1))
        m = cv2.dilate(m, k)
    ys, xs = np.where(m > 127)
    m = m[max(ys.min() - 6, 0): ys.max() + 7, max(xs.min() - 6, 0): xs.max() + 7]; H, W = m.shape

    # contorno das letras como polígonos (com os vãos do O e do A)
    conts, hier = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    formas = []
    for i, c in enumerate(conts):
        if hier[0][i][3] != -1 or len(c) < 3: continue
        furos = []; k = hier[0][i][2]
        area_letra = cv2.contourArea(c)
        while k != -1:   # mantém o vão do O; vãos pequenos (como o do A) ficam preenchidos
            if len(conts[k]) >= 3 and cv2.contourArea(conts[k]) > a.vao_min * area_letra:
                furos.append(conts[k].reshape(-1, 2))
            k = hier[0][k][0]
        formas.append(Polygon(c.reshape(-1, 2), furos).buffer(0))
    letras = unary_union(formas)

    # pontos numa grade tremida dentro das letras, depois relaxados
    s = a.peca; pts = []
    for y in np.arange(s / 2, H, s * 0.87):
        for x in np.arange(s / 2 + (s / 2 if int(y / s) % 2 else 0), W, s):
            px, py = x + rnd.uniform(-s * .3, s * .3), y + rnd.uniform(-s * .3, s * .3)
            if 0 <= int(py) < H and 0 <= int(px) < W and m[int(py), int(px)] > 127: pts.append((px, py))
    caixa = box(0, 0, W, H)
    pecas = []
    for g in voronoi_diagram(MultiPoint(pts), envelope=caixa).geoms:
        p = g.intersection(letras).buffer(-1.1, join_style=2)
        if p.is_empty or p.area < 6: continue
        for parte in getattr(p, "geoms", [p]):
            if parte.area >= 6: pecas.append(parte)

    # SVG com montagem animada (as peças aparecem em ordem aleatória, da esquerda para a direita)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{a.texto}">',
           '<style>polygon{animation:entra .5s ease-out both}@keyframes entra{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}'
           '@media (prefers-reduced-motion:reduce){polygon{animation:none}}</style>']
    for p in sorted(pecas, key=lambda q: q.centroid.x):
        cor = rnd.choice(DOURADOS) if rnd.random() < a.dourado else rnd.choice(AZUIS)
        cx, cy = p.centroid.x, p.centroid.y
        atraso = cx / W * 1.2 + rnd.uniform(0, .5)
        pt = " ".join(f"{x:.1f},{y:.1f}" for x, y in p.exterior.coords[:-1])
        out.append(f'<polygon points="{pt}" fill="{cor}" style="transform-origin:{cx:.0f}px {cy:.0f}px;animation-delay:{atraso:.2f}s"/>')
    out.append("</svg>")
    (RAIZ / "docs/img").mkdir(exist_ok=True)
    (RAIZ / "docs/img/titulo-mosaico.svg").write_text("\n".join(out), encoding="utf-8")
    print(f"{len(pecas)} peças, {W}x{H}, {sum(len(x) for x in out)/1024:.0f} KB")

if __name__ == "__main__":
    main()
