# -*- coding: utf-8 -*-
"""Generador determinista del notebook único Google Colab desde src/hybrid_search_colab_v3.py."""

import argparse
from pathlib import Path
import sys
import nbformat


def parsear_bloques_py(source_text: str):
    """Divide un script Python con marcadores '# %% [markdown]' y '# %%' en celdas."""
    lines = source_text.splitlines()
    bloques = []
    actual_tipo = None
    actual_lineas = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# %%"):
            if actual_tipo is not None:
                bloques.append((actual_tipo, "\n".join(actual_lineas).strip()))
            actual_tipo = "markdown" if "[markdown]" in stripped else "code"
            actual_lineas = []
        elif actual_tipo is not None:
            actual_lineas.append(line)

    if actual_tipo is not None:
        bloques.append((actual_tipo, "\n".join(actual_lineas).strip()))

    return bloques


def _limpiar_markdown(texto_comentado: str) -> str:
    """Convierte líneas comentadas '# ...' de un bloque markdown en texto Markdown limpio."""
    salida = []
    for line in texto_comentado.splitlines():
        if line.startswith("# "):
            salida.append(line[2:])
        elif line == "#":
            salida.append("")
        elif line.startswith("#"):
            salida.append(line[1:].lstrip())
        else:
            salida.append(line)
    return "\n".join(salida).strip()


def construir_notebook(py_path: Path) -> nbformat.NotebookNode:
    """Construye un NotebookNode nbformat v4 configurado para Google Colab GPU T4."""
    source_text = py_path.read_text(encoding="utf-8")
    bloques = parsear_bloques_py(source_text)
    if not bloques:
        raise ValueError(f"No se encontraron marcadores '# %%' en {py_path}")

    cells = []
    for idx, (tipo, contenido) in enumerate(bloques):
        if tipo == "markdown":
            cell = nbformat.v4.new_markdown_cell(_limpiar_markdown(contenido))
        else:
            cell = nbformat.v4.new_code_cell(contenido)
            primera = next((ln.strip() for ln in contenido.splitlines() if ln.strip()), "")
            if primera.startswith("#@title") or primera.startswith("# @title"):
                cell["metadata"]["cellView"] = "form"
        cell["id"] = f"colab-v3-cell-{idx}"
        cells.append(cell)

    nb = nbformat.v4.new_notebook(cells=cells)
    nb["metadata"] = {
        "accelerator": "GPU",
        "colab": {
            "name": "hybrid_search_colab_v3.ipynb",
            "provenance": [],
            "accelerator": "GPU",
            "gpuClass": "standard",
        },
        "kernelspec": {
            "display_name": "Python 3",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
        },
    }
    nbformat.validate(nb)
    return nb


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Genera o valida hybrid_search_colab_v3.ipynb")
    parser.add_argument("--src", default="src/hybrid_search_colab_v3.py", help="Script fuente con marcadores # %%")
    parser.add_argument("--out", default="hybrid_search_colab_v3.ipynb", help="Notebook .ipynb de salida")
    parser.add_argument("--check", action="store_true", help="Verifica que el .ipynb esté sincronizado sin escribir")
    args = parser.parse_args(argv)

    src_path = Path(args.src)
    out_path = Path(args.out)
    nb = construir_notebook(src_path)
    rendered = nbformat.writes(nb) + "\n"

    if args.check:
        if not out_path.exists():
            print(f"❌ Falta el archivo {out_path}")
            return 1
        actual = out_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        if actual != rendered:
            print(f"❌ {out_path} está desincronizado respecto a {src_path}")
            return 1
        print(f"✅ {out_path} sincronizado y válido ({len(nb['cells'])} celdas)")
        return 0

    out_path.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"✅ Generado {out_path} con {len(nb['cells'])} celdas desde {src_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
