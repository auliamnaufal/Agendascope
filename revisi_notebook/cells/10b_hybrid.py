# ---- modul uas/hybrid.py ----
"""CombinedTM (Bianchi, Terragni & Hovy, 2021): hybrid PROBABILISTIK + NEURAL, ditulis langsung di PyTorch.

- Inti generatif: ProdLDA (Srivastava & Sutton, 2017), yaitu model topik probabilistik dengan prior
  Dirichlet yang didekati Laplace; distribusi kata per dokumen = softmax(BN(theta . beta)).
- Bagian neural: encoder VAE menerima BoW + embedding dokumen bge-m3 (konteks transformer).

Catatan: "CTM" di taksonomi materi kelas adalah Correlated Topic Model (Blei & Lafferty, 2006), model lain.
Ditulis sendiri (bukan paket contextualized-topic-models) agar tidak menurunkan versi pustaka lain di Kaggle.
ETM, ZeroShotTM, dan LDA-BERT dipakai di v3 dan dikeluarkan di V4 (lihat §7).
"""
import numpy as np


def _torch():
    import torch
    return torch, ("cuda" if torch.cuda.is_available() else "cpu")


def _build_vae(in_dim, vocab_size, k, hidden=100, dropout=0.2):
    torch, _ = _torch()
    nn = torch.nn

    class ProdLDAVAE(nn.Module):
        def __init__(self):
            super().__init__()
            self.enc = nn.Sequential(nn.Linear(in_dim, hidden), nn.Softplus(),
                                     nn.Linear(hidden, hidden), nn.Softplus(), nn.Dropout(dropout))
            self.mu, self.lv = nn.Linear(hidden, k), nn.Linear(hidden, k)
            self.bn_mu = nn.BatchNorm1d(k, affine=False)
            self.bn_lv = nn.BatchNorm1d(k, affine=False)
            self.drop_theta = nn.Dropout(dropout)
            self.beta = nn.Parameter(torch.empty(k, vocab_size))
            nn.init.xavier_uniform_(self.beta)
            self.bn_beta = nn.BatchNorm1d(vocab_size, affine=False)
            # prior = aproksimasi Laplace Dirichlet(alpha=1) (Srivastava & Sutton, 2017)
            self.register_buffer("p_mu", torch.zeros(k))
            self.register_buffer("p_var", torch.full((k,), 1.0 - 1.0 / k))

        def theta(self, x):
            h = self.enc(x)
            mu, lv = self.bn_mu(self.mu(h)), self.bn_lv(self.lv(h))
            z = mu + torch.randn_like(mu) * torch.exp(0.5 * lv) if self.training else mu
            return torch.softmax(z, dim=1), mu, lv

        def word_logprob(self, theta):
            """log P(w|d) per dokumen (n x V)."""
            return torch.log_softmax(self.bn_beta(theta @ self.beta), dim=1)

        def forward(self, x):
            theta, mu, lv = self.theta(x)
            return self.word_logprob(self.drop_theta(theta)), mu, lv, theta

        def loss(self, x, bow):
            logp, mu, lv, _ = self(x)
            rec = -(bow * logp).sum(1)
            var = torch.exp(lv)
            kl = 0.5 * ((var / self.p_var) + (mu - self.p_mu) ** 2 / self.p_var - 1
                        + torch.log(self.p_var) - lv).sum(1)
            return (rec + kl).mean()

    return ProdLDAVAE()


def train_combinedtm(bow, emb, k, hidden=100, seed=42, epochs=None, batch_size=64, lr=2e-3):
    """Latih CombinedTM pada BoW (n x V) + embedding (n x E). Mengembalikan jaringan (mode eval)."""
    torch, device = _torch()
    torch.manual_seed(seed); np.random.seed(seed)
    epochs = epochs or NEURAL_EPOCHS
    x_in = np.hstack([bow, emb]).astype(np.float32)
    net = _build_vae(x_in.shape[1], bow.shape[1], k, hidden=hidden).to(device)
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
    return net


def combinedtm_theta(net, bow, emb):
    torch, device = _torch()
    X = torch.tensor(np.hstack([bow, emb]).astype(np.float32), device=device)
    with torch.no_grad():
        return np.vstack([net.theta(X[i:i + 512])[0].cpu().numpy() for i in range(0, len(X), 512)])


def combinedtm_word_logprob(net, theta):
    torch, device = _torch()
    T = torch.tensor(theta.astype(np.float32), device=device)
    with torch.no_grad():
        return np.vstack([net.word_logprob(T[i:i + 512]).cpu().numpy() for i in range(0, len(T), 512)])


def fit_combinedtm(P, params, ctx, seed=42, top_n=10):
    torch, device = _torch()
    bow = np.asarray(P.Xc[:, P.sel].todense(), dtype=np.float32)
    net = train_combinedtm(bow, P.emb, params["k"], hidden=params.get("hidden", 100), seed=seed)
    theta = combinedtm_theta(net, bow, P.emb)
    H = net.beta.detach().cpu().numpy()
    del net
    if device == "cuda":
        torch.cuda.empty_cache()
    # beta ProdLDA bisa negatif (skor sebelum softmax); peringkat kata cukup dari urutan nilainya
    return from_factors("combinedtm", H - H.min(axis=1, keepdims=True), theta, P, top_n, params,
                        vocab=P.vocab[P.sel])
