print("Berkas output:")
for p in sorted(glob.glob(os.path.join(OUT, "*")) + glob.glob(os.path.join(FIG, "*"))):
    if os.path.isfile(p):
        print(f"  {os.path.relpath(p, OUT):36s} {os.path.getsize(p):>12,d} B")