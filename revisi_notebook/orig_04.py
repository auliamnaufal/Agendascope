# ---- modul uas/loading.py ----
import glob
import os

import pandas as pd



def find_portal_file(name, roots):
    """Cari berkas `name` secara rekursif di tiap root; kembalikan path pertama atau None."""
    for root in roots:
        hits = sorted(glob.glob(os.path.join(root, "**", name), recursive=True))
        if hits:
            return hits[0]
    return None


def load_portal(path, portal):
    """Muat CSV satu portal, validasi skema `date,link,title,text,source`."""
    df = pd.read_csv(path)
    missing = [c for c in SCHEMA if c not in df.columns]
    if missing:
        raise ValueError(f"{portal}: kolom tidak sesuai skema, kurang {missing}")
    df = df[SCHEMA].copy()
    df["date"] = pd.to_datetime(df["date"].astype(str).str[:10], format="%Y-%m-%d", errors="coerce")
    df["link"] = df["link"].fillna("").astype(str)
    df["title"] = df["title"].fillna("").astype(str)
    df["text"] = df["text"].fillna("").astype(str)
    df["source"] = portal
    return df


def load_all(roots=("/kaggle/input",)):
    """Muat semua portal yang berkasnya ditemukan. Portal yang belum ada dilewati, bukan error."""
    data, status = {}, []
    for portal, fname in PORTAL_FILES.items():
        path = find_portal_file(fname, list(roots))
        row = dict(portal=portal, file=path, found=path is not None, rows=0, date_min=None, date_max=None)
        if path is not None:
            df = load_portal(path, portal)
            data[portal] = df
            row.update(rows=len(df), date_min=df["date"].min(), date_max=df["date"].max())
        status.append(row)
    return data, pd.DataFrame(status)