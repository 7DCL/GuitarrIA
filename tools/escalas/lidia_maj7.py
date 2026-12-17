#!/usr/bin/env python3
"""Lámina didáctica: Do lidia sobre Cmaj7. Uso: python3 lidia_maj7.py -o lidia.png"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from generar_escalas import dibujar, notas_escala, ROJO, AZUL

VERDE, NARANJA = "#2ca02c", "#ff7f0e"


def colorear(ax, notas, colores):
    for (s, f), (lab, _) in notas.items():
        c = colores.get(lab)
        if c:
            ax.add_patch(plt.Circle((f, s), 0.34, color=c, zorder=5))
            ax.text(f, s, lab, ha="center", va="center", fontsize=8, color="white", weight="bold", zorder=6)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("-o", default="lidia-sobre-maj7.png"); a = ap.parse_args()
    fig = plt.figure(figsize=(13, 10))
    fig.suptitle("¿Cómo suena la lidia sobre un acorde maj7?  (ejemplo en Do)", fontsize=17, weight="bold", y=0.985)

    # 1) Acorde
    ax = fig.add_axes([0.03, 0.62, 0.2, 0.27])
    acorde = {(1, 3): ("C", True), (2, 2): ("E", False), (3, 0): ("G", False), (4, 0): ("B", False), (5, 0): ("E", False)}
    dibujar(ax, acorde, "1. El acorde: Cmaj7", "x32000 — loopealo", 4)
    colorear(ax, acorde, {"E": VERDE, "G": VERDE, "B": VERDE})
    ax.text(-0.45, 0, "×", ha="center", va="center", fontsize=11, color=ROJO)  # 6ª muda: tapa letra

    # 2) Mayor vs lidia
    ax = fig.add_axes([0.28, 0.62, 0.7, 0.27]); ax.axis("off")
    ax.set_title("2. La única diferencia con la escala mayor: el 4º grado sube medio tono", loc="left", fontsize=13, weight="bold")
    for fila, (nombre, notas) in enumerate([("Do mayor", "C D E F G A B"), ("Do lidia", "C D E F# G A B")]):
        y = 0.62 - fila * 0.4
        ax.text(0.02, y, nombre, fontsize=14, weight="bold", va="center", transform=ax.transAxes)
        for k, n in enumerate(notas.split()):
            col = ROJO if n == "C" else (VERDE if n in "EGB" else (NARANJA if n == "F#" else ("#999" if n == "F" else AZUL)))
            ax.scatter([0.22 + k * 0.1], [y], s=1400, color=col, transform=ax.transAxes, clip_on=False)
            ax.text(0.22 + k * 0.1, y, n, transform=ax.transAxes, ha="center", va="center", color="white", weight="bold")
    ax.text(0.22, 0.0, "F natural choca con el E del acorde (medio tono) → F# suena 'abierto' y luminoso: eso es la lidia.",
            fontsize=10.5, transform=ax.transAxes)

    # 3) Diapasón
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.52])
    notas = notas_escala("C", "1 2 3 #4 5 6 7".split(), 12, "notas")
    dibujar(ax, notas, "3. Do lidia en el diapasón (trastes 0–12)",
            "Mismas notas que Sol mayor, pero arrancá y terminá en C. Apoyate en las verdes y la naranja; las azules son de paso.", 12)
    colorear(ax, notas, {"E": VERDE, "G": VERDE, "B": VERDE, "F#": NARANJA})
    fig.text(0.03, 0.015, "Rojo = tónica (C)   Verde = notas del acorde (E G B)   Naranja = #4, el color lidio (F#)   Azul = de paso (D A)",
             fontsize=11)
    fig.savefig(a.o, dpi=150); print("PNG:", a.o)


if __name__ == "__main__":
    main()
