"""Gera o ícone do aplicativo (PNGs, ICO para Windows e ICNS para Mac) em diagnostico/recursos/.

Uso: python ferramentas/gerar_icone.py   (precisa do Pillow: pip install pillow)

Desenho: quadrado arredondado laranja com uma linha de "batimento" branca, como um monitor cardíaco.
Cada tamanho é desenhado separadamente, alinhado aos pixels, para ficar nítido: nos tamanhos pequenos a
linha é mais grossa e o zigue-zague é mais simples (encolher o desenho grande deixa tudo borrado).
"""
import os

from PIL import Image, ImageDraw

LARANJA = (255, 90, 31, 255)
BRANCO = (255, 255, 255, 255)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "diagnostico", "recursos")
SUPER = 8  # desenha 8x maior e reduz: bordas suaves, mas com a geometria presa à grade de pixels

# Linha do batimento em "pixels do ícone" de 0 a 1 (x, y). Versão simples para ícones pequenos.
LINHA_SIMPLES = [(0.14, 0.56), (0.36, 0.56), (0.48, 0.22), (0.60, 0.80), (0.70, 0.56), (0.86, 0.56)]
LINHA_COMPLETA = [(0.15, 0.55), (0.34, 0.55), (0.41, 0.40), (0.50, 0.72), (0.59, 0.25), (0.67, 0.55), (0.85, 0.55)]


def _espessura(t):
    """Largura da linha em pixels do tamanho final: nunca menos de 2 px."""
    return max(2, round(t * 0.085))


def desenhar(t):
    """Ícone de t x t pixels, desenhado especificamente para esse tamanho."""
    s = t * SUPER
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    margem = 0 if t <= 32 else round(t * 0.04)  # tamanhos pequenos usam todos os pixels
    raio = max(2, round(t * 0.22))
    d.rounded_rectangle((margem * SUPER, margem * SUPER, s - margem * SUPER - 1, s - margem * SUPER - 1),
                        radius=raio * SUPER, fill=LARANJA)
    larg = _espessura(t)
    pontos = LINHA_SIMPLES if t <= 32 else LINHA_COMPLETA
    meio = 0.5 if larg % 2 else 0.0  # linha de largura ímpar fica centrada no pixel
    coords = [((round(x * t) + meio) * SUPER, (round(y * t) + meio) * SUPER) for x, y in pontos]
    d.line(coords, fill=BRANCO, width=larg * SUPER, joint="curve")
    r = larg * SUPER / 2
    for x, y in (coords[0], coords[-1]):  # pontas arredondadas
        d.ellipse((x - r, y - r, x + r, y + r), fill=BRANCO)
    return img.resize((t, t), Image.LANCZOS)


TAMANHOS_ICO = [16, 20, 24, 32, 40, 48, 64, 128, 256]
TAMANHOS_PNG = [16, 24, 32, 48, 64, 128, 256]  # usados na janela (o sistema escolhe o mais adequado)


def main():
    os.makedirs(DESTINO, exist_ok=True)
    imagens = {t: desenhar(t) for t in sorted(set(TAMANHOS_ICO + TAMANHOS_PNG + [512, 1024]))}
    for t in TAMANHOS_PNG:
        imagens[t].save(os.path.join(DESTINO, f"icone-{t}.png"))
    imagens[256].save(os.path.join(DESTINO, "icone.png"))
    # ICO: cada tamanho com o seu próprio desenho
    imagens[256].save(os.path.join(DESTINO, "icone.ico"), sizes=[(t, t) for t in TAMANHOS_ICO],
                      append_images=[imagens[t] for t in TAMANHOS_ICO if t != 256])
    imagens[1024].save(os.path.join(DESTINO, "icone.icns"))
    print("Ícones gerados em", DESTINO)


if __name__ == "__main__":
    main()
