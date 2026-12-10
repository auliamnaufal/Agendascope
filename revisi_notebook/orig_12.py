# ---- modul uas/export.py ----
import os

import numpy as np
import pandas as pd


def write_outputs(out_dir, balanced, results, evals, funnel, dropped, status):
    """Tulis berkas untuk tim & analisis kesesuaian agenda. Return daftar path."""
    os.makedirs(out_dir, exist_ok=True)
    topics, docs, sheet = [], [], []
    for (portal, model), r in results.items():
        sub = balanced[balanced["portal"] == portal].reset_index(drop=True)
        dt = np.asarray(r.doc_topic)
        dw = np.asarray(r.doc_weight)
        docs.append(pd.DataFrame(dict(portal=portal, model=model, doc_id=sub["doc_id"].values,
                                      date=pd.to_datetime(sub["date"]).dt.strftime("%Y-%m-%d").values,
                                      topic=dt)))
        for t, words in r.keywords.items():
            kw = " | ".join(str(w).replace("|", "/") for w in words)
            mask = dt == t
            order = np.argsort(-dw[mask], kind="mergesort")[:5]
            titles = " || ".join(sub.loc[mask, "title"].values[order])
            topics.append(dict(portal=portal, model=model, topic=int(t), keywords=kw, n_docs=int(mask.sum())))
            sheet.append(dict(portal=portal, model=model, topic=int(t), keywords=kw,
                              n_docs=int(mask.sum()), example_titles=titles, label=""))
    files = {
        "topics.csv": pd.DataFrame(topics, columns=["portal", "model", "topic", "keywords", "n_docs"]),
        "doc_topics.csv": (pd.concat(docs, ignore_index=True) if docs else
                           pd.DataFrame(columns=["portal", "model", "doc_id", "date", "topic"])),
        "labeling_sheet.csv": pd.DataFrame(sheet, columns=["portal", "model", "topic", "keywords", "n_docs",
                                                           "example_titles", "label"]),
        "model_eval.csv": pd.DataFrame(evals),
        "funnel.csv": funnel,
        "dropped_docs.csv": dropped,
        "portal_status.csv": status,
    }
    paths = []
    for name, df in files.items():
        p = os.path.join(out_dir, name)
        df.to_csv(p, index=False)
        paths.append(p)
    p = os.path.join(out_dir, "corpus_balanced.parquet")
    balanced.to_parquet(p, index=False)
    paths.append(p)
    return paths