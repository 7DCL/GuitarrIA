#!/usr/bin/env bash
# Genera los PDFs de escalas (intervalos y nombres de notas). Uso: tools/escalas/generar.sh [tonica] [carpeta_salida]
set -euo pipefail
cd "$(dirname "$0")"
T="${1:-A}"; OUT="${2:-.}"
python3 -c "import matplotlib" 2>/dev/null || pip install -q matplotlib
python3 generar_escalas.py --tonica "$T" -o "$OUT/escalas-guitarra-$T-intervalos.pdf"
python3 generar_escalas.py --tonica "$T" --etiquetas notas -o "$OUT/escalas-guitarra-$T-notas.pdf"
