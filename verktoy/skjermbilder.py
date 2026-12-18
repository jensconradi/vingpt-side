#!/usr/bin/env python3
"""Lager de små skjermbildene på vingpt.no fra bilder/no/*.jpg og bilder/sv/*.jpg (kjøres for hånd, resultatet committes).

    python3 verktoy/skjermbilder.py

- bilder/guide/<marked>-hylla.webp: hele Utforsk-skjermen (hyllelista) til boksen på guidesidene, 440x956.
- bilder/<marked>/kort-<navn>.webp: utsnitt (560x340) til funksjonskortene på forsidene.
Ingen skjermbilder av etikettskanning. Utsnittene starter under Vivino-linjene på vinkortet.
"""
from pathlib import Path
from PIL import Image

ROT = Path(__file__).resolve().parent.parent

def lagre(img, sti, q=78):
    sti.parent.mkdir(parents=True, exist_ok=True)
    img.save(sti, "WEBP", quality=q, method=6)
    print(sti.relative_to(ROT), sti.stat().st_size // 1024, "kB")

def utsnitt(kilde, boks, bredde=560, høyde=340):
    im = Image.open(kilde).convert("RGB").crop(boks)
    return im.resize((bredde, høyde), Image.LANCZOS)

# (marked, hylle-fil, {kortnavn: (fil, (x0, y0, x1, y1))})
OPPSETT = {
    "no": ("1-utforsk", {"hylla": ("1-utforsk", (0, 350, 600, 350 + 364)),
                         "lager": ("2-vinkort", (60, 700, 540, 700 + 291)),
                         "sommelier": ("4-sommelier", (0, 252, 600, 252 + 364))}),
    "sv": ("1-utforska", {"hylla": ("1-utforska", (0, 340, 600, 340 + 364)),
                          "lager": ("2-vinkort", (60, 700, 540, 700 + 291)),
                          "sommelier": ("4-sommelier", (0, 336, 600, 336 + 364))}),
}

if __name__ == "__main__":
    for mk, (hylle, kort) in OPPSETT.items():
        im = Image.open(ROT / f"bilder/{mk}/{hylle}.jpg").convert("RGB").resize((440, 956), Image.LANCZOS)
        lagre(im, ROT / f"bilder/guide/{mk}-hylla.webp")
        for navn, (fil, boks) in kort.items():
            lagre(utsnitt(ROT / f"bilder/{mk}/{fil}.jpg", boks), ROT / f"bilder/{mk}/kort-{navn}.webp")
