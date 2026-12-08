"""Gera as folhas padrão do Mosaico em PDF (A4, escrita só na frente).

Uso:
  python gerar_folhas.py --modelo              folha em branco para treino e para a gráfica
  python gerar_folhas.py --bloco 1             folhas de um bloco, com cabeçalho e QR preenchidos
  python gerar_folhas.py --todos               uma pasta com todos os blocos
  python gerar_folhas.py --todos --saida docs/folhas   PDFs para download na página
Saída: folhas/*.pdf      Requer: pip install reportlab qrcode
"""
import argparse, csv, math
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, black
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from distribuir import EDICAO_CURTA, capitulos, link_ara

W, H = A4
M_COSTURA, M_EXT = 25*mm, 15*mm          # margem esquerda (costura) e direita
TOPO, BASE = 37*mm, 24*mm                # área do cabeçalho e do rodapé
ENTRELINHA = 8*mm
CINZA = Color(.72, .72, .72); CINZA_TXT = Color(.45, .45, .45)
VERS_POR_PAGINA = 10                     # estimativa para dimensionar as folhas de cada bloco
RAIZ = Path(__file__).resolve().parents[1]

def qr(c, texto, x, y, tam):
    w = QrCodeWidget(texto); b = w.getBounds()
    d = Drawing(tam, tam, transform=[tam/(b[2]-b[0]), 0, 0, tam/(b[3]-b[1]), 0, 0]); d.add(w)
    renderPDF.draw(d, c, x, y)

def pagina(c, bloco=None, p=None, tot=None):
    # cabeçalho
    c.setFillColor(CINZA_TXT); c.setFont("Helvetica", 7.5)
    c.drawString(M_COSTURA, H-12*mm, "MOSAICO 2027  ·  IGREJA ADVENTISTA DO BROOKLIN")
    c.setFillColor(black)
    if bloco:
        c.setFont("Times-Bold", 15); c.drawString(M_COSTURA, H-21*mm, f"{bloco['inicio']}  a  {bloco['fim']}")
        c.setFont("Helvetica", 8.5); c.setFillColor(CINZA_TXT)
        c.drawString(M_COSTURA, H-27*mm, f"Bloco {bloco['bloco']}  ·  {bloco['codigo']}  ·  Vol. {bloco['volume']}  ·  folha {p} de {tot}")
        caps = capitulos(bloco["inicio"], bloco["fim"]); l0, c0, _ = caps[0]
        c.setFillColor(black); c.setFont("Helvetica-Bold", 7.5)
        c.drawString(M_COSTURA, H-32*mm, f"Copiar da {EDICAO_CURTA}")
        c.setFont("Helvetica", 7.5); c.setFillColor(CINZA_TXT)
        x = M_COSTURA + c.stringWidth(f"Copiar da {EDICAO_CURTA}", "Helvetica-Bold", 7.5) + 3*mm
        c.drawString(x, H-32*mm, "·  texto em " + link_ara(l0, c0).replace("https://www.", ""))
        qr(c, f"MOSAICO|{int(bloco['bloco']):03d}|{bloco['codigo']}|{p:02d}|{tot:02d}", W-M_EXT-20*mm, H-31*mm, 20*mm)
    else:
        c.setFont("Helvetica", 8.5); c.setFillColor(CINZA_TXT)
        c.drawString(M_COSTURA, H-21*mm, "Trecho  ______________________________  a  ______________________________")
        c.drawString(M_COSTURA, H-27*mm, "Bloco ______   Código ________________   Volume ______   Folha ____ de ____")
        c.setFillColor(black); c.setFont("Helvetica-Bold", 7.5); c.drawString(M_COSTURA, H-32*mm, f"Copiar da {EDICAO_CURTA}")
        c.setStrokeColor(CINZA); c.rect(W-M_EXT-20*mm, H-31*mm, 20*mm, 20*mm)
    # pauta
    c.setStrokeColor(CINZA); c.setLineWidth(.35)
    y = H - TOPO - ENTRELINHA; n = 0
    while y >= BASE + 2*mm:
        c.line(M_COSTURA, y, W-M_EXT, y); y -= ENTRELINHA; n += 1
    c.setLineWidth(.2); c.line(M_COSTURA-4*mm, BASE, M_COSTURA-4*mm, H-TOPO)  # guia da margem de costura
    # rodapé
    c.setFillColor(CINZA_TXT); c.setFont("Helvetica", 7.5)
    c.drawString(M_COSTURA, 12*mm, "Nome  _______________________________________________________   Data ___/___/2027   Rubrica _____________")
    c.drawString(M_COSTURA, 7*mm, "Tinta pigmentada preta 0,5 · sem corretivo · escrever só na frente")
    if bloco:  # carimbo de sequência, usado na digitalização para ordenar as folhas
        c.setFillColor(black); c.setFont("Helvetica-Bold", 11)
        c.drawRightString(W-M_EXT, 9*mm, f"Nº {int(bloco['bloco']):03d}.{p:02d}")
        c.setFont("Helvetica", 6.5); c.setFillColor(CINZA_TXT)
        c.drawRightString(W-M_EXT, 5.5*mm, f"{bloco['codigo']} · {p}/{tot}")
    c.showPage()
    return n

def gerar_bloco(b, out):
    tot = math.ceil(int(b["versiculos"]) / VERS_POR_PAGINA) + 1  # +1 folha de folga
    c = canvas.Canvas(str(out / f"{int(b['bloco']):03d}-{b['codigo']}.pdf"), pagesize=A4, pageCompression=1)
    c.setTitle(f"Mosaico · Bloco {b['bloco']}")
    for p in range(1, tot+1): pagina(c, b, p, tot)
    c.save()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--saida", default="folhas", help="pasta de saída relativa à raiz (use docs/folhas para a página)"); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--modelo", action="store_true"); g.add_argument("--bloco", type=int); g.add_argument("--todos", action="store_true")
    a = ap.parse_args()
    out = RAIZ / a.saida; out.mkdir(parents=True, exist_ok=True)
    if a.modelo:
        c = canvas.Canvas(str(out / "folha-modelo.pdf"), pagesize=A4, pageCompression=1); c.setTitle("Mosaico · Folha modelo")
        print("linhas por folha:", pagina(c)); c.save(); return
    with open(RAIZ / "dados" / "distribuicao.csv", encoding="utf-8-sig") as f:
        blocos = list(csv.DictReader(f, delimiter=";"))
    for b in blocos:
        if a.todos or int(b["bloco"]) == a.bloco: gerar_bloco(b, out)
    print("ok")

if __name__ == "__main__":
    main()
