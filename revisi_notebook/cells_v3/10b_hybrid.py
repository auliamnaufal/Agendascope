# ---- modul uas/hybrid.py ----
"""Model topik hybrid (probabilistik/leksikal + embedding semantik), ditulis langsung di PyTorch.

- CombinedTM (Bianchi, Terragni & Hovy, 2021): encoder menerima BoW + embedding dokumen, decoder ProdLDA.
- ZeroShotTM (Bianchi dkk., 2021, EACL): encoder hanya menerima embedding dokumen, decoder ProdLDA (BoW).
- ETM (Dieng, Ruiz & Blei, 2020): encoder BoW, topik = softmax(alpha_k . rho); rho diinisialisasi embedding
  kata bge-m3 lalu ikut dilatih (varian "rho dilatih" di makalah aslinya). Dua varian di-tuning:
    * "standar"    : beta_k = softmax(alpha_k . rho)                    -> sesuai makalah
    * "modifikasi" : beta_k = softmax(b + s * alpha_k . rho)            -> s = skala yang dipelajari,
                     b = log-frekuensi latar korpus (tetap). Ditambahkan karena embedding bge-m3 ternormalisasi
                     membuat skor alpha.rho sempit sehingga varian standar cenderung kolaps (semua topik mirip).
  Varian yang terpilih dilaporkan apa adanya di tabel tuning.
- LDA-BERT: vektor LDA (x gamma) digabung embedding dokumen -> autoencoder -> K-Means -> kata kunci c-TF-IDF.

Ditulis sendiri (bukan paket contextualized-topic-models) agar tidak menurunkan versi pustaka lain di Kaggle;
arsitektur mengikuti makalah aslinya (VAE dengan prior Laplace-approx Dirichlet, ProdLDA, BatchNorm).
"""
import numpy as np


def _torch():
    import torch
    return torch, ("cuda" if torch.cuda.is_available() else "cpu")


def _build_vae(in_dim, vocab_size, k, kind, rho=None, bg=None, hidden=100, dropout=0.2, variant="standar"):
    torch, _ = _torch()
    nn = torch.nn

    class VAETopicModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.kind = kind
            self.modified = kind == "etm" and variant == "modifikasi"
            self.enc = nn.Sequential(nn.Linear(in_dim, hidden), nn.Softplus(),
                                     nn.Linear(hidden, hidden), nn.Softplus(), nn.Dropout(dropout))
            self.mu, self.lv = nn.Linear(hidden, k), nn.Linear(hidden, k)
            self.bn_mu = nn.BatchNorm1d(k, affine=False)
            self.bn_lv = nn.BatchNorm1d(k, affine=False)
            self.drop_theta = nn.Dropout(dropout)
            if kind == "etm":
                # V x E, diinisialisasi embedding kata bge-m3 lalu ikut dilatih (Dieng dkk., 2020, varian rho dilatih)
                self.rho = nn.Parameter(torch.tensor(rho, dtype=torch.float32))
                self.alpha = nn.Linear(rho.shape[1], k, bias=False)                   # embedding topik
                # (hanya varian "modifikasi") embedding bge-m3 ternormalisasi (|rho| = 1) -> skor alpha.rho sempit; skala yang dipelajari
                # mencegah distribusi topik-kata terlalu datar (topik kolaps jadi sama semua)
                self.log_scale = nn.Parameter(torch.tensor(float(np.log(20.0))))
                # log-frekuensi latar korpus (tetap): topik cukup memodelkan penyimpangan dari kata umum,
                # sehingga kata sangat sering (ai, hp, harga) tidak mendominasi semua topik
                self.register_buffer("bg", torch.tensor(bg, dtype=torch.float32))
            else:
                self.beta = nn.Parameter(torch.empty(k, vocab_size))
                nn.init.xavier_uniform_(self.beta)
                self.bn_beta = nn.BatchNorm1d(vocab_size, affine=False)
            # prior = aproksimasi Laplace Dirichlet(alpha=1) (Srivastava & Sutton, 2017)
            self.register_buffer("p_mu", torch.zeros(k))
            self.register_buffer("p_var", torch.full((k,), 1.0 - 1.0 / k))

        def topic_word(self):
            if self.kind == "etm" and self.modified:
                return torch.softmax(self.bg + self.alpha(self.rho).T * self.log_scale.exp(), dim=1)   # K x V
            if self.kind == "etm":
                return torch.softmax(self.alpha(self.rho).T, dim=1)                                    # ETM asli
            return self.beta

        def topic_keywords_score(self):
            """Skor peringkat kata kunci: bagian khas topik saja (tanpa log-frekuensi latar)."""
            if self.kind == "etm":
                return self.alpha(self.rho).T
            return self.beta

        def forward(self, x):
            h = self.enc(x)
            mu, lv = self.bn_mu(self.mu(h)), self.bn_lv(self.lv(h))
            z = mu + torch.randn_like(mu) * torch.exp(0.5 * lv) if self.training else mu
            theta = torch.softmax(z, dim=1)
            td = self.drop_theta(theta)
            if self.kind == "etm":
                logp = torch.log(td @ self.topic_word() + 1e-10)
            else:
                logp = torch.log_softmax(self.bn_beta(td @ self.beta), dim=1)
            return logp, mu, lv, theta

        def loss(self, x, bow):
            logp, mu, lv, _ = self(x)
            rec = -(bow * logp).sum(1)
            var = torch.exp(lv)
            kl = 0.5 * ((var / self.p_var) + (mu - self.p_mu) ** 2 / self.p_var - 1
                        + torch.log(self.p_var) - lv).sum(1)
            return (rec + kl).mean()

    return VAETopicModel()


def fit_vae(P, params, ctx, kind, seed=42, top_n=10, epochs=None, batch_size=64, lr=2e-3):
    """kind: 'combinedtm' | 'zeroshottm' | 'etm'."""
    torch, device = _torch()
    torch.manual_seed(seed); np.random.seed(seed)
    epochs = epochs or NEURAL_EPOCHS
    k = params["k"]
    bow = np.asarray(P.Xc[:, P.sel].todense(), dtype=np.float32)
    vocab = P.vocab[P.sel]
    if kind == "combinedtm":
        x_in = np.hstack([bow, P.emb]).astype(np.float32)
    elif kind == "zeroshottm":
        x_in = P.emb.astype(np.float32)
    elif kind == "etm":
        x_in = bow / np.maximum(bow.sum(1, keepdims=True), 1.0)
    else:
        raise ValueError(kind)
    bg = np.log(bow.sum(0) + 1.0) - np.log(bow.sum() + bow.shape[1])
    net = _build_vae(x_in.shape[1], bow.shape[1], k, kind, rho=P.rho, bg=bg, hidden=params.get("hidden", 100),
                     variant=params.get("variant", "standar")).to(device)
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    X, B = torch.tensor(x_in, device=device), torch.tensor(bow, device=device)
    g = torch.Generator(device="cpu").manual_seed(seed)
    n = len(X)
    for _ in range(epochs):
        net.train()
        perm = torch.randperm(n, generator=g)
        for i in range(0, n - batch_size + 1, batch_size):      # drop_last: BatchNorm butuh >1 sampel
            idx = perm[i:i + batch_size].to(device)
            opt.zero_grad()
            net.loss(X[idx], B[idx]).backward()
            opt.step()
    net.eval()
    with torch.no_grad():
        theta = np.vstack([net(X[i:i + 512])[3].cpu().numpy() for i in range(0, n, 512)])
        H = net.topic_keywords_score().cpu().numpy()
    del net, X, B
    if device == "cuda":
        torch.cuda.empty_cache()
    return from_factors(kind, H, theta, P, top_n, params, vocab=vocab)


def fit_combinedtm(P, params, ctx, seed=42, top_n=10):
    return fit_vae(P, params, ctx, "combinedtm", seed, top_n)


def fit_zeroshottm(P, params, ctx, seed=42, top_n=10):
    return fit_vae(P, params, ctx, "zeroshottm", seed, top_n)


def fit_etm(P, params, ctx, seed=42, top_n=10):
    return fit_vae(P, params, ctx, "etm", seed, top_n)


def _autoencode(X, dim=32, epochs=50, batch_size=128, seed=42):
    torch, device = _torch()
    torch.manual_seed(seed)
    nn = torch.nn
    d = X.shape[1]
    enc = nn.Sequential(nn.Linear(d, 256), nn.ReLU(), nn.Linear(256, dim)).to(device)
    dec = nn.Sequential(nn.Linear(dim, 256), nn.ReLU(), nn.Linear(256, d)).to(device)
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), lr=1e-3)
    T = torch.tensor(X, dtype=torch.float32, device=device)
    g = torch.Generator(device="cpu").manual_seed(seed)
    for _ in range(epochs):
        perm = torch.randperm(len(T), generator=g)
        for i in range(0, len(T), batch_size):
            b = T[perm[i:i + batch_size].to(device)]
            opt.zero_grad()
            nn.functional.mse_loss(dec(enc(b)), b).backward()
            opt.step()
    with torch.no_grad():
        Z = enc(T).cpu().numpy()
    return Z


def fit_lda_bert(P, params, ctx, seed=42, top_n=10):
    """Vektor gabungan [gamma * theta_LDA(k) ; embedding bge-m3] -> autoencoder 32 dim -> K-Means(k)."""
    from sklearn.cluster import KMeans
    k = params["k"]
    # theta LDA terbaik pada k yang sama (hasil tuning LDA); uji seed menimpa dengan LDA seed yang sama
    theta = ctx.get("lda_theta_seed", {}).get((P.portal, k, seed), ctx["lda_theta"][(P.portal, k)])
    X = np.hstack([params.get("gamma", 15) * theta, P.emb]).astype(np.float32)
    Z = _autoencode(X, seed=seed)
    km = KMeans(n_clusters=k, n_init=10, random_state=seed)
    return bertopic_on(P, Z, Z, km, "lda_bert", params, top_n)
