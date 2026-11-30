"""Gera o ícone do aplicativo (PNG, ICO para Windows e ICNS para Mac) em diagnostico/recursos/.

Uso: python ferramentas/gerar_icone.py   (precisa do Pillow: pip install pillow)
Desenho: quadrado arredondado laranja com uma linha de "batimento" branca, como um monitor cardíaco.
"""
import os

from PIL import Image, ImageDraw

LARANJA = (255, 90, 31, 255)
BRANCO = (255, 255, 255, 255)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "diagnostico", "recursos")


def desenhar(tamanho=1024):
    img = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = tamanho * 0.06
    d.rounded_rectangle((m, m, tamanho - m, tamanho - m), radius=tamanho * 0.22, fill=LARANJA)
    u = tamanho / 100  # coordenadas em "porcento" do ícone
    pontos = [(16, 54), (34, 54), (41, 40), (50, 72), (59, 26), (67, 54), (84, 54)]
    d.line([(x * u, y * u) for x, y in pontos], fill=BRANCO, width=int(7 * u), joint="curve")
    for x, y in (pontos[0], pontos[-1]):
        r = 3.5 * u
        d.ellipse((x * u - r, y * u - r, x * u + r, y * u + r), fill=BRANCO)
    return img


def main():
    os.makedirs(DESTINO, exist_ok=True)
    grande = desenhar(1024)
    grande.resize((256, 256), Image.LANCZOS).save(os.path.join(DESTINO, "icone.png"))
    grande.save(os.path.join(DESTINO, "icone.ico"),
                sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    grande.save(os.path.join(DESTINO, "icone.icns"))
    print("Ícones gerados em", DESTINO)


if __name__ == "__main__":
    main()
