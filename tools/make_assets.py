#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (960x540): portal detector
de metais com arco, coluna de luzes e esteira; o GIF passa os itens
pelo arco e o portal apita vermelho."""
from PIL import Image, ImageDraw, ImageFont
import os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 960, 540


def fonte(tam, negrito=False):
    nome = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(nome, tam) if os.path.exists(nome) else ImageFont.load_default()


ITENS = ["aws-access-key AKIA••••89", "github-token ghp_••••JK",
         "stripe-secret sk_l••••90", "segredo-generico X9!k••••R7",
         "chave-privada ••••"]


def cena(quadro=99):
    img = Image.new("RGB", (W, H), (25, 20, 16))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 60], fill=(36, 28, 18))
    d.line([0, 60, W, 60], fill=(138, 109, 59), width=3)
    d.text((28, 30), "ARA 742 · Scanner de Segredos", font=fonte(24, True),
           fill=(245, 234, 214), anchor="lm")
    apitou = quadro >= 4
    d.text((W - 28, 30), "APITOU! bloquear commit" if apitou else "portal calibrando…",
           font=fonte(18, True), fill=(255, 179, 174) if apitou else (201, 180, 143), anchor="rm")
    # arco do portal (foco da cena)
    cx, base, raio = 300, 452, 168
    cor_arco = (140, 43, 39) if apitou else (74, 66, 56)
    d.arc([cx - raio, 96, cx + raio, 96 + 2 * raio], 180, 360, fill=cor_arco, width=44)
    d.rectangle([cx - raio - 22, 96 + raio, cx - raio + 22, base], fill=cor_arco)
    d.rectangle([cx + raio - 22, 96 + raio, cx + raio + 22, base], fill=cor_arco)
    d.arc([cx - raio, 96, cx + raio, 96 + 2 * raio], 180, 360, fill=(107, 95, 76), width=3)
    # linhas de varredura dentro do arco
    for dx in range(-110, 111, 36):
        d.line([cx + dx, 210, cx + dx, base], fill=(58, 48, 36), width=2)
    d.arc([cx - raio + 34, 130, cx + raio - 34, 130 + 2 * (raio - 34)], 180, 360,
          fill=(107, 95, 76), width=2)
    # placa
    d.rounded_rectangle([cx - 118, 66, cx + 118, 96], 5, fill=(232, 184, 75))
    d.text((cx, 81), "DETECTOR DE SEGREDOS", font=fonte(15, True), fill=(58, 44, 0), anchor="mm")
    # colunas de luzes nas laterais do arco
    for i in range(6):
        y = 150 + i * 46
        for x in (cx - raio - 52, cx + raio + 52):
            if apitou:
                cor = (214, 69, 65) if (i + quadro) % 2 else (90, 40, 36)
            else:
                cor = (63, 174, 90) if quadro >= 99 or i <= quadro else (58, 50, 38)
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=cor, outline=(107, 95, 76), width=2)
    # esteira com itens passando
    d.rectangle([40, base, 560, base + 44], fill=(46, 42, 36), outline=(85, 73, 58), width=2)
    for x in range(48, 560, 38):
        d.line([x, base, x, base + 44], fill=(61, 56, 47), width=4)
    desloc = (quadro if quadro < 99 else 10) * 34
    for i, rotulo in enumerate(ITENS):
        x = 52 + i * 146 + (desloc % 146) - 70
        if x > 520:
            continue
        d.rounded_rectangle([x, base + 8, x + 132, base + 36], 4,
                            fill=(243, 193, 189), outline=(214, 69, 65), width=2)
        d.text((x + 66, base + 22), rotulo.split(" ")[0], font=fonte(12, True),
               fill=(90, 30, 26), anchor="mm")
    # lista de retidos à direita
    y = 110
    d.text((600, y), "Itens retidos na revista", font=fonte(18, True), fill=(232, 184, 75))
    y += 36
    for i, rotulo in enumerate(ITENS):
        if quadro < 99 and quadro < 4 + i:
            break
        d.rounded_rectangle([600, y, 932, y + 44], 6, fill=(36, 28, 18))
        d.rectangle([600, y, 606, y + 44], fill=(214, 69, 65))
        d.text((620, y + 22), rotulo, font=fonte(14, True), fill=(245, 234, 214), anchor="lm")
        y += 54
    d.text((600, 486), "mascarados · placeholders ignorados", font=fonte(14),
           fill=(201, 180, 143), anchor="lm")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(99).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(q) for q in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=220, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
