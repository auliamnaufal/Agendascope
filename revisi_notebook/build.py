"""Rakit uas-topic-modelling-revisi.ipynb dari sel asli (orig_XX) dan sel baru (cells/).

Jalankan:  python revisi_notebook/build.py
Sel orig_XX diekstrak dari uas-topic-modelling.ipynb (versi 3) dan tidak diubah.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MANIFEST = [
    "cells/00_intro.md",
    "orig_01.md", "cells/02_packages.py", "cells/03_config.py",
    "orig_04.py", "orig_05.py", "orig_06.py", "orig_07.py", "orig_08.py",
    "cells/09_classic.py", "cells/10_neural.py", "cells/10b_hybrid.py", "cells/11_evaluation.py", "cells/11b_perplexity.py",
    "orig_12.py", "orig_13.py", "cells/13b_agenda_term.py", "cells/14_viz.py", "orig_15.py", "cells/15b_domain_stop.py",
    "cells/16_settings.md", "cells/17_settings.py", "cells/17b_method.md", "cells/17c_flowchart.py",
    "orig_18.md", "orig_19.py", "orig_20.md", "orig_21.py",
    "cells/22_balance.md", "orig_23.py", "cells/24_tokenize.md", "orig_25.py",
    "cells/26_eda.md", "orig_27.py", "orig_28.py", "orig_29.py", "orig_30.py",
    "cells/31_modelling.md", "cells/32_features.py", "cells/32b_tuning.py", "cells/32c_seeds.py",
    "cells/33_eval.md", "cells/34_eval_table.py", "cells/34c_seed_table.py", "cells/34b_tuning_plot.py", "cells/35_eval_plot.py",
    "cells/34d_perplexity.py", "cells/34e_alpha.py",
    "cells/36_wordcloud.md", "cells/36b_wordcloud.py",
    "cells/37_export.md", "cells/38_export.py", "cells/38b_intrusion.py", "cells/38c_demo_export.py",
    "cells/38d_error.md", "cells/38e_error.py", "cells/38f_linguistic.md", "cells/38g_linguistic.py",
    "cells/39_agenda.md", "cells/40_agenda.py", "cells/40b_terms_qc.py",
    "cells/41_rho_plot.py", "cells/42_rho_heatmap.py", "cells/42a_robust.md", "cells/42b_robust.py", "cells/43_agenda_plot.py", "orig_44.py",
]


def cell(path, i):
    src = open(os.path.join(HERE, path), encoding="utf-8").read().rstrip("\n")
    lines = src.splitlines(keepends=True)
    if path.endswith(".md"):
        return {"cell_type": "markdown", "id": f"c{i:03d}", "metadata": {}, "source": lines}
    return {"cell_type": "code", "id": f"c{i:03d}", "metadata": {}, "execution_count": None,
            "outputs": [], "source": lines}


def main(out=None, smoke_overrides=None):
    orig = json.load(open(os.path.join(ROOT, "uas-topic-modelling.ipynb"), encoding="utf-8"))
    cells = [cell(p, i) for i, p in enumerate(MANIFEST)]
    if smoke_overrides:   # dipakai uji lokal: ganti teks di sel tertentu
        for c in cells:
            s = "".join(c["source"])
            for a, b in smoke_overrides:
                s = s.replace(a, b)
            c["source"] = s.splitlines(keepends=True)
    nb = {"cells": cells, "metadata": orig["metadata"], "nbformat": 4, "nbformat_minor": 5}
    out = out or os.path.join(ROOT, "uas-topic-modelling-revisi.ipynb")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
    print(out, len(cells), "sel")
    return out


if __name__ == "__main__":
    main(*sys.argv[1:2])
