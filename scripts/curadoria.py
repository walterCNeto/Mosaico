"""Curadoria do Mosaico — organiza e padroniza as folhas escaneadas ou fotografadas.

Uso (no Windows, de dentro da pasta scripts):
    python curadoria.py "C:\\caminho\\da\\pasta\\do\\scanner"
    python curadoria.py ENTRADA --saida "G:\\Meu Drive\\Mosaico - digitalizacoes"

O que faz com cada arquivo da pasta de entrada (JPG, PNG, TIF, HEIC* ou PDF de várias páginas):
  1. Lê o QR code da folha (MOSAICO|bloco|código|folha|total), mesmo com a folha de cabeça para baixo.
  2. Se for foto de celular, encontra a página na imagem e corrige a perspectiva.
  3. Padroniza: A4 em 300 dpi, orientação certa, tons de cinza com fundo branco.
  4. Salva como  <saida>/imagens/126/126-03.jpg  e monta  <saida>/126-JUI-020-001.pdf  com as folhas em ordem.
  5. Gera  <saida>/relatorio.csv  com o que está completo, o que falta e o que veio repetido.
Imagens sem QR legível vão para  <saida>/sem_qr/  para conferir à mão.

Rodar de novo é seguro, porque as folhas já processadas são reaproveitadas e uma folha nova substitui a antiga.
Se a pasta de saída estiver no Google Drive para computador, os PDFs sobem sozinhos e o Apps Script
(função sincronizarDigitalizacoes) preenche a planilha e o site.

Requer: pip install opencv-python numpy pillow pypdfium2      (*HEIC: pip install pillow-heif)
"""
import argparse, csv, re, shutil, sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

DPI = 300
A4 = (2480, 3508)                       # largura, altura em pixels a 300 dpi
PADRAO = re.compile(r"^MOSAICO\|(\d{3})\|([A-Z0-9]{3}-\d{3}-\d{3})\|(\d{2})\|(\d{2})$")
EXT_IMG = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".heic"}
qr = cv2.QRCodeDetector()


# ---------- leitura ----------
def paginas(arq):
    """Gera (nome, imagem BGR) para cada página de um arquivo."""
    if arq.suffix.lower() == ".pdf":
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(arq))
        for i in range(len(pdf)):
            img = pdf[i].render(scale=DPI / 72).to_pil().convert("RGB")
            yield f"{arq.name}#p{i+1}", cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    else:
        img = Image.open(arq).convert("RGB")
        yield arq.name, cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


def ler_qr(img):
    """Tenta ler o QR do Mosaico. Devolve (texto, pontos) ou (None, None)."""
    h, w = img.shape[:2]
    cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    escala = 1600 / max(h, w) if max(h, w) > 1600 else 1.0
    tentativas = []
    peq = cv2.resize(cinza, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA) if escala < 1 else cinza
    tentativas.append((peq, escala, 0, 0))
    # cantos (o QR fica no canto superior direito; de cabeça para baixo, no inferior esquerdo)
    for (y0, x0) in [(0, w // 2), (h // 2, 0), (0, 0), (h // 2, w // 2)]:
        rec = cinza[y0:y0 + h // 2, x0:x0 + w // 2]
        tentativas.append((rec, 1.0, x0, y0))
        tentativas.append((cv2.threshold(rec, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1], 1.0, x0, y0))
    for im, esc, dx, dy in tentativas:
        txt, pts, _ = qr.detectAndDecode(im)
        if txt and PADRAO.match(txt.strip()):
            pts = pts.reshape(-1, 2) / esc + np.array([dx, dy]) if pts is not None else None
            return txt.strip(), pts
    return None, None


# ---------- geometria ----------
def ordenar_cantos(p):
    s, d = p.sum(1), np.diff(p, axis=1).ravel()
    return np.array([p[s.argmin()], p[d.argmin()], p[s.argmax()], p[d.argmax()]], dtype=np.float32)


def recortar_pagina(img):
    """Se a folha for uma foto com fundo, encontra o contorno da página e corrige a perspectiva."""
    h, w = img.shape[:2]
    esc = 1000 / max(h, w)
    peq = cv2.resize(img, None, fx=esc, fy=esc)
    cinza = cv2.GaussianBlur(cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    bordas = cv2.dilate(cv2.Canny(cinza, 40, 120), np.ones((3, 3), np.uint8))
    conts, _ = cv2.findContours(bordas, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    area_total = peq.shape[0] * peq.shape[1]
    for c in sorted(conts, key=cv2.contourArea, reverse=True)[:5]:
        ap = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
        a = cv2.contourArea(ap)
        if len(ap) == 4 and 0.25 * area_total < a < 0.97 * area_total:
            src = ordenar_cantos(ap.reshape(4, 2).astype(np.float32) / esc)
            larg = np.linalg.norm(src[0] - src[1]); alt = np.linalg.norm(src[0] - src[3])
            dst = np.array([[0, 0], [A4[0], 0], [A4[0], A4[1]], [0, A4[1]]], dtype=np.float32)
            if larg > alt:  # página deitada na foto
                dst = np.array([[0, A4[1]], [0, 0], [A4[0], 0], [A4[0], A4[1]]], dtype=np.float32)
            M = cv2.getPerspectiveTransform(src, dst)
            return cv2.warpPerspective(img, M, A4, flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255)), True
    return img, False


def endireitar(img):
    """Garante que o QR fique no canto superior direito (folha em pé e na orientação certa)."""
    for _ in range(4):
        txt, pts = ler_qr(img)
        if txt is None:
            return img, None
        h, w = img.shape[:2]
        cx, cy = pts.mean(0) if pts is not None else (w, 0)
        if cy < h / 2 and cx > w / 2:
            return img, txt
        if cy > h / 2 and cx < w / 2:
            img = cv2.rotate(img, cv2.ROTATE_180)
        elif cy < h / 2 and cx < w / 2:
            img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
        else:
            img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return img, ler_qr(img)[0]


def padronizar(img):
    """A4 a 300 dpi, tons de cinza, fundo branco e tinta escura uniformes."""
    h, w = img.shape[:2]
    if h < w:
        img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE); h, w = w, h
    img = cv2.resize(img, A4, interpolation=cv2.INTER_AREA if w > A4[0] else cv2.INTER_CUBIC)
    cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    fundo = cv2.medianBlur(cv2.dilate(cinza, np.ones((15, 15), np.uint8)), 31)   # tira sombra e iluminação irregular
    norm = cv2.divide(cinza, fundo, scale=255)
    return cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)


# ---------- fluxo ----------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help="pasta com as imagens ou PDFs do scanner/celular")
    ap.add_argument("--saida", default=None, help="pasta de saída (padrão: <entrada>/../Mosaico-curadoria)")
    ap.add_argument("--aceitar", default="", help="blocos que você conferiu e aceita mesmo com poucas folhas, ex. 126,340")
    a = ap.parse_args()
    ent = Path(a.entrada)
    sai = Path(a.saida) if a.saida else ent.parent / "Mosaico-curadoria"
    (sai / "imagens").mkdir(parents=True, exist_ok=True); (sai / "sem_qr").mkdir(exist_ok=True)

    arquivos = sorted(p for p in ent.rglob("*") if p.is_file() and (p.suffix.lower() in EXT_IMG or p.suffix.lower() == ".pdf"))
    if not arquivos:
        sys.exit(f"Nenhuma imagem ou PDF em {ent}")
    vistos = defaultdict(list)
    aceitos = {int(x) for x in a.aceitar.replace(" ", "").split(",") if x}
    versos = {}
    dist = Path(__file__).resolve().parents[1] / "dados" / "distribuicao.csv"
    if dist.exists():
        versos = {int(r["bloco"]): int(r["versiculos"]) for r in csv.DictReader(open(dist, encoding="utf-8-sig"), delimiter=";")}
    novos = sem_qr = 0
    for arq in arquivos:
        for nome, img in paginas(arq):
            img2, txt = endireitar(img)
            if txt is None:                       # talvez seja foto com fundo: recorta e tenta de novo
                rec, ok = recortar_pagina(img)
                if ok:
                    img2, txt = endireitar(rec)
            else:
                rec, ok = recortar_pagina(img2)
                if ok:
                    r2, t2 = endireitar(rec)
                    if t2 == txt: img2 = r2
            if txt is None:
                sem_qr += 1
                destino = sai / "sem_qr" / (nome.replace("#", "_") + (".png" if "#" in nome else ""))
                if "#" in nome: cv2.imwrite(str(destino), img)
                else: shutil.copy2(arq, destino)
                print(f"  sem QR legível: {nome}")
                continue
            m = PADRAO.match(txt); bloco, codigo, folha, total = int(m[1]), m[2], int(m[3]), int(m[4])
            pasta = sai / "imagens" / f"{bloco:03d}"; pasta.mkdir(exist_ok=True)
            final = padronizar(img2)
            Image.fromarray(final).save(pasta / f"{bloco:03d}-{folha:02d}.jpg", quality=88, dpi=(DPI, DPI))
            vistos[(bloco, codigo, total)].append((folha, nome)); novos += 1
            print(f"  {nome}  →  bloco {bloco:03d}, folha {folha:02d}/{total:02d}")

    # monta os PDFs e o relatório a partir de tudo que existe na pasta de imagens (inclui rodadas anteriores)
    linhas = []
    codigos = {(b, c): t for (b, c, t) in vistos}
    for pasta in sorted((sai / "imagens").iterdir()):
        if not pasta.is_dir(): continue
        bloco = int(pasta.name)
        imgs = sorted(pasta.glob(f"{bloco:03d}-*.jpg"))
        folhas = [int(p.stem.split("-")[1]) for p in imgs]
        codigo, total = next(((c, t) for (b, c), t in codigos.items() if b == bloco), (None, None))
        if codigo is None:                         # bloco de rodada anterior: recupera do relatório antigo
            antigo = sai / "relatorio.csv"
            if antigo.exists():
                for r in csv.DictReader(open(antigo, encoding="utf-8-sig"), delimiter=";"):
                    if int(r["bloco"]) == bloco: codigo, total = r["codigo"], int(r["folhas_no_pdf_original"])
        ultimo = max(folhas)
        buracos = [f for f in range(1, ultimo + 1) if f not in folhas]
        repetidas = sorted({f for (b, c, t), lst in vistos.items() if b == bloco
                            for f in [x[0] for x in lst] if [x[0] for x in lst].count(f) > 1})
        minimo = -(-versos.get(bloco, 0) // 14)        # mesmo com letra miúda, menos que isso é suspeito
        if buracos:
            situacao = "faltam folhas no meio"
        elif len(folhas) < minimo and bloco not in aceitos:
            situacao = f"parece incompleto ({len(folhas)} folhas para {versos[bloco]} versículos)"
        else:
            situacao = "ok"
        if codigo and situacao == "ok":
            paginas_pdf = [Image.open(p).convert("L") for p in imgs]
            paginas_pdf[0].save(sai / f"{bloco:03d}-{codigo}.pdf", save_all=True, append_images=paginas_pdf[1:], resolution=DPI)
        linhas.append({"bloco": bloco, "codigo": codigo or "", "folhas_recebidas": len(folhas),
                       "folhas_no_pdf_original": total or "", "faltando": " ".join(f"{f:02d}" for f in buracos),
                       "repetidas_nesta_rodada": " ".join(f"{f:02d}" for f in repetidas),
                       "situacao": situacao, "pdf": f"{bloco:03d}-{codigo}.pdf" if codigo and situacao == "ok" else ""})
    with open(sai / "relatorio.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";"); w.writeheader(); w.writerows(linhas)

    ok = sum(1 for l in linhas if l["situacao"] == "ok")
    print(f"\n{novos} folhas processadas nesta rodada, {sem_qr} sem QR.")
    print(f"{len(linhas)} blocos na pasta, {ok} com PDF pronto, {len(linhas) - ok} pendentes (veja a coluna situacao).")
    for l in linhas:
        if l["situacao"] != "ok": print(f"  bloco {l['bloco']:03d}: {l['situacao']}" + (f", faltando {l['faltando']}" if l['faltando'] else ""))
    print(f"Relatório em {sai / 'relatorio.csv'}")
    print("Obs.: a última folha de cada bloco é de folga e pode não ter sido usada, então ela não conta como falta.")
    print("Se um bloco 'parece incompleto' mas você conferiu que está certo, rode de novo com --aceitar NUMERO.")

if __name__ == "__main__":
    main()
