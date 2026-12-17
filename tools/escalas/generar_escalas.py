#!/usr/bin/env python3
"""Genera un PDF con escalas de guitarra marcadas en el diapasón.

Uso:  python3 tools/escalas/generar_escalas.py [--tonica A] [--trastes 15] [--etiquetas intervalos|notas] [-o salida.pdf]
Requiere: matplotlib
"""
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

LETRAS = "CDEFGAB"
PC_LETRA = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SEMI = {"1": 0, "b2": 1, "2": 2, "#2": 3, "b3": 3, "3": 4, "4": 5, "#4": 6, "b5": 6,
        "5": 7, "#5": 8, "b6": 8, "6": 9, "bb7": 9, "b7": 10, "7": 11}
SOLFEO = {"C": "Do", "D": "Re", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Si"}

ESCALAS = [
    ("Mayor (jónica)", "1 2 3 4 5 6 7", "La escala base. Tono-tono-semitono-tono-tono-tono-semitono."),
    ("Menor natural (eólica)", "1 2 b3 4 5 b6 b7", "Relativa menor de la mayor."),
    ("Pentatónica menor", "1 b3 4 5 b7", "La más usada en rock y blues."),
    ("Pentatónica mayor", "1 2 3 5 6", "Sonido abierto, country y pop."),
    ("Blues (menor)", "1 b3 4 b5 5 b7", "Pentatónica menor + blue note (b5)."),
    ("Blues mayor", "1 2 b3 3 5 6", "Pentatónica mayor + b3 de paso."),
    ("Menor armónica", "1 2 b3 4 5 b6 7", "Séptima mayor: sonido neoclásico/flamenco."),
    ("Menor melódica (jazz)", "1 2 b3 4 5 6 7", "Menor con 6 y 7 mayores."),
    ("Dórica", "1 2 b3 4 5 6 b7", "Menor con 6 mayor (funk, Santana)."),
    ("Frigia", "1 b2 b3 4 5 b6 b7", "Menor con b2 (metal, flamenco)."),
    ("Lidia", "1 2 3 #4 5 6 7", "Mayor con #4 (sonido 'flotante')."),
    ("Mixolidia", "1 2 3 4 5 6 b7", "Mayor con b7 (rock, blues)."),
    ("Locria", "1 b2 b3 4 b5 b6 b7", "Disminuida, la más inestable."),
    ("Frigia dominante", "1 b2 3 4 5 b6 b7", "5º modo de la menor armónica."),
    ("Cromática", None, "Las 12 notas (referencia del diapasón)."),
]

# Cuerdas de grave a agudo: (nombre, altura MIDI)
CUERDAS = [("E", 40), ("A", 45), ("D", 50), ("G", 55), ("B", 59), ("e", 64)]

ROJO, AZUL, GRIS = "#d62728", "#1f4e79", "#666666"


def deletrear(tonica, intervalo):
    """Nombre correcto de la nota (p.ej. tónica A, 'b3' -> C)."""
    num = int(intervalo.lstrip("b#"))
    letra = LETRAS[(LETRAS.index(tonica[0]) + num - 1) % 7]
    alt_t = tonica.count("#") - tonica.count("b")
    pc = (PC_LETRA[tonica[0]] + alt_t + SEMI[intervalo]) % 12
    d = (pc - PC_LETRA[letra] + 6) % 12 - 6
    return letra + ("#" * d if d > 0 else "b" * -d)


def pc_de(tonica):
    return (PC_LETRA[tonica[0]] + tonica.count("#") - tonica.count("b")) % 12


def dibujar(ax, notas, titulo, subtitulo, trastes, desde=0):
    """notas: dict (cuerda_idx, traste) -> (etiqueta, es_tonica)."""
    hasta = trastes
    ax.set_xlim(desde - 0.9, hasta + 0.6)
    ax.set_ylim(-0.8, 5.9)
    ax.axis("off")
    for s in range(6):
        ax.plot([desde - 0.5 if desde == 0 else desde - 0.5, hasta + 0.5], [s, s],
                color="#8a6d3b", lw=0.6 + (5 - s) * 0.25, zorder=1)
        ax.text(desde - 0.8, s, CUERDAS[s][0], ha="center", va="center", fontsize=8, color=GRIS)
    for f in range(max(desde, 1), hasta + 1):
        ax.plot([f + 0.5 - 1, f + 0.5 - 1], [0, 5], color="#999", lw=0.8, zorder=1)
    ax.plot([hasta + 0.5, hasta + 0.5], [0, 5], color="#999", lw=0.8, zorder=1)
    if desde == 0:
        ax.plot([0.5, 0.5], [0, 5], color="#222", lw=3, zorder=2)  # cejuela
    for f in range(desde, hasta + 1):
        ax.text(f, -0.65, str(f), ha="center", va="center", fontsize=7, color=GRIS)
        if f % 12 in (3, 5, 7, 9) and f:
            ax.add_patch(plt.Circle((f, 2.5), 0.13, color="#e6e6e6", zorder=0))
        if f % 12 == 0 and f:
            for y in (1.5, 3.5):
                ax.add_patch(plt.Circle((f, y), 0.13, color="#e6e6e6", zorder=0))
    for (s, f), (lab, ton) in notas.items():
        if not desde <= f <= hasta:
            continue
        ax.add_patch(plt.Circle((f, s), 0.34, color=ROJO if ton else AZUL, zorder=3))
        ax.text(f, s, lab, ha="center", va="center", fontsize=6.5 if len(lab) > 2 else 7.5,
                color="white", weight="bold", zorder=4)
    ax.set_title(titulo, loc="left", fontsize=13, weight="bold", pad=14)
    ax.text(desde - 0.9, 5.75, subtitulo, fontsize=8.5, color="#333", va="bottom")
    ax.set_aspect("equal")


def notas_escala(tonica, intervalos, trastes, etiquetas):
    t = pc_de(tonica)
    por_pc = {(t + SEMI[i]) % 12: i for i in intervalos}
    out = {}
    for s, (_, midi) in enumerate(CUERDAS):
        for f in range(trastes + 1):
            pc = (midi + f) % 12
            if pc in por_pc:
                i = por_pc[pc]
                lab = i if etiquetas == "intervalos" else deletrear(tonica, i)
                out[(s, f)] = ("R" if (i == "1" and etiquetas == "intervalos") else lab, i == "1")
    return out


def cromatica(tonica, trastes):
    nombres = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    t = pc_de(tonica)
    return {(s, f): (nombres[(m + f) % 12], (m + f) % 12 == t)
            for s, (_, m) in enumerate(CUERDAS) for f in range(trastes + 1)}


def patrones_pentatonica(tonica):
    """5 posiciones (sistema CAGED) de la pentatónica menor, 2 notas por cuerda."""
    t = pc_de(tonica)
    grados = ["1", "b3", "4", "5", "b7"]
    pcs = [(t + SEMI[g]) % 12 for g in grados]
    # Notas de la escala sobre la 6ª cuerda, desde la tónica (traste 0..11)
    raiz = (t - 40) % 12
    pats = []
    for k in range(5):
        inicio_pitch = 40 + raiz + [0, 3, 5, 7, 10][k]  # 1, b3, 4, 5, b7
        while inicio_pitch - 40 > 12:
            inicio_pitch -= 12
        # Secuencia ascendente de 12 notas de la escala
        seq, p = [], inicio_pitch
        while len(seq) < 12:
            if p % 12 in pcs:
                seq.append(p)
            p += 1
        notas = {}
        for i, p in enumerate(seq):
            s = i // 2
            f = p - CUERDAS[s][1]
            g = grados[pcs.index(p % 12)]
            notas[(s, f)] = ("R" if g == "1" else g, g == "1")
        pats.append(notas)
    pats.sort(key=lambda n: min(f for (_, f) in n))
    return pats


def portada(pdf, tonica, trastes):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.text(0.07, 0.85, "Escalas de guitarra en el diapasón", fontsize=28, weight="bold")
    fig.text(0.07, 0.79, f"Tónica de referencia: {tonica} ({SOLFEO[tonica[0]]}{tonica[1:]}) · "
             f"afinación estándar E A D G B E · trastes 0–{trastes}", fontsize=13)
    y = 0.70
    fig.text(0.07, y, "Cómo leerlo", fontsize=15, weight="bold"); y -= 0.045
    for linea in [
        "● Rojo = tónica (R).  ● Azul = resto de notas, con su intervalo respecto de la tónica.",
        "La cuerda de abajo es la 6ª (Mi grave), como se ve en una tablatura.",
        "Para cambiar de tonalidad, mové todo el dibujo: cada traste es un semitono",
        "(p. ej. La → Do = 3 trastes hacia arriba). O regenerá el PDF con --tonica C.",
        "Intervalos: R=1 tónica, b2/2 segunda, b3/3 tercera, 4 cuarta, #4/b5 tritono,",
        "5 quinta, b6/6 sexta, b7/7 séptima.",
    ]:
        fig.text(0.09, y, linea, fontsize=11); y -= 0.038
    y -= 0.02
    fig.text(0.07, y, "Contenido", fontsize=15, weight="bold"); y -= 0.045
    items = [n for n, _, _ in ESCALAS] + ["5 posiciones de la pentatónica menor (CAGED)"]
    for i, n in enumerate(items):
        col, fila = divmod(i, 8)
        fig.text(0.09 + col * 0.42, y - fila * 0.034, f"{i + 1}. {n}", fontsize=11)
    fig.text(0.07, 0.04, "Generado con tools/escalas/generar_escalas.py (GuitarrIA)",
             fontsize=8, color=GRIS)
    pdf.savefig(fig); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tonica", default="A")
    ap.add_argument("--trastes", type=int, default=15)
    ap.add_argument("--etiquetas", choices=["intervalos", "notas"], default="intervalos")
    ap.add_argument("-o", "--salida", default="escalas-guitarra.pdf")
    a = ap.parse_args()
    ton = a.tonica[0].upper() + a.tonica[1:]

    with PdfPages(a.salida) as pdf:
        portada(pdf, ton, a.trastes)
        # 2 diapasones por hoja A4 apaisada
        for i in range(0, len(ESCALAS), 2):
            fig, axes = plt.subplots(2, 1, figsize=(11.69, 8.27))
            for ax, (nombre, form, desc) in zip(axes, ESCALAS[i:i + 2]):
                if form is None:
                    dibujar(ax, cromatica(ton, a.trastes), f"{nombre} — referencia", desc, a.trastes)
                    continue
                ints = form.split()
                notas = notas_escala(ton, ints, a.trastes, a.etiquetas)
                nombres = "  ".join(f"{x if x != '1' else 'R'}={deletrear(ton, x)}" for x in ints)
                dibujar(ax, notas, f"{ton} {nombre}", f"{desc}   Fórmula: {nombres}", a.trastes)
            for ax in axes[len(ESCALAS[i:i + 2]):]:
                ax.axis("off")
            fig.tight_layout(pad=1.5)
            pdf.savefig(fig); plt.close(fig)
        # Pentatónica: 5 posiciones
        pats = patrones_pentatonica(ton)
        rel = deletrear(ton, "b3")
        fig, axes = plt.subplots(3, 2, figsize=(11.69, 8.27))
        axes = axes.flatten()
        for k, (ax, n) in enumerate(zip(axes, pats)):
            lo = max(0, min(f for (_, f) in n) - 1)
            hi = max(f for (_, f) in n) + 1
            dibujar(ax, n, f"Posición {k + 1}", f"Trastes {lo}–{hi}", hi, desde=lo)
        axes[5].axis("off")
        axes[5].text(0.05, 0.5, f"Las 5 posiciones encadenadas cubren todo el mástil\n"
                     f"y se repiten 12 trastes más arriba.\n\n"
                     f"{ton} pentatónica menor = {rel} pentatónica mayor\n(mismas notas, otra tónica).\n\n"
                     f"Para el blues agregá la b5 ({deletrear(ton, 'b5')}).",
                     fontsize=11, va="center")
        fig.suptitle(f"{ton} pentatónica menor — 5 posiciones (CAGED)", fontsize=15, weight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.96))
        pdf.savefig(fig); plt.close(fig)
    print("PDF generado:", a.salida)


if __name__ == "__main__":
    main()
