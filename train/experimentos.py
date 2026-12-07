"""Experimentos de downscaling GFS (~27 km) -> WRF (3 km).

Un solo script para probar los candidatos de docs-general/estado-del-arte-modelos.md
con la MISMA validacion del starter (ultimas 2 semanas de junio) y la misma metrica.

Uso, desde la raiz del repo:
  python train/experimentos.py --name unet_base --model unet
  python train/experimentos.py --name unet_ae   --model unet --aux-dem
  python train/experimentos.py --name unet_gfs  --model unet --target gfs
  python train/experimentos.py --name convlstm  --model convlstm
  python train/experimentos.py --name final     --model unet --full --epochs 40 --submit
  python train/experimentos.py --ensemble unet_base unet_ae convlstm
  python train/experimentos.py --name humo --model unet --quick       # prueba rapida en CPU
  python train/experimentos.py --name ema --target gfs --ema 0.998 --seeds 3   # 3 semillas + su ensemble

Cada corrida deja en runs/<name>/:
  model.pt (solo state_dict), stats.npz (normalizacion, contrato con el producto),
  config.json, metrics.json, val_pred.npy, test_pred.npy y, con --submit, submission.csv.
Ademas agrega una fila a runs/results.csv para comparar experimentos.
"""
import argparse
import copy
import csv
import json
import os
import time
from pathlib import Path

os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')   # requerido para cuBLAS determinista

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RUNS = ROOT / 'runs'
VARS = ['RH', 'T', 'U', 'V']
VAL_START = '2024061600'          # igual que el starter
H, W = 70, 35                     # grilla WRF
PAD_H, PAD_W = 80, 40             # divisible entre 8 para una U-Net de 3 niveles


# ----------------------------------------------------------------------------- data

def hour(t):
    return np.array([int(k[-2:]) for k in t])


def climatology(Y, t):
    h = hour(t)
    return np.stack([Y[h == k].mean(0) for k in range(24)])          # (24, 70, 35, 4)


def windows(X, t, lags=(2, 1, 0)):
    """(n, 17, 13, 4) -> (n, L, 17, 13, 4) con [t-lag for lag in lags]; lag<0 = hora futura
    (el GFS es pronostico: las horas siguientes existen al momento de correr). Si falta, repite t."""
    ts = pd.to_datetime(t, format='%Y%m%d%H')
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(X), len(lags)) + X.shape[1:], np.float32)
    for i, k in enumerate(ts):
        for j, lag in enumerate(lags):
            idx = pos.get(k - pd.Timedelta(hours=lag))
            out[i, j] = X[idx] if idx is not None else X[i]
    return out


def make_grid(st):
    """Posicion de cada pixel WRF dentro de la grilla GFS, en el formato de grid_sample."""
    glat, glon = st['gfs_lats'], st['gfs_lons']                       # GFS: fila 0 = norte
    LAT, LON = np.meshgrid(st['wrf_lats'], st['wrf_lons'], indexing='ij')   # WRF: fila 0 = sur
    gy = (LAT - glat[0]) / (glat[-1] - glat[0]) * 2 - 1
    gx = (LON - glon[0]) / (glon[-1] - glon[0]) * 2 - 1
    return torch.tensor(np.stack([gx, gy], -1)[None], dtype=torch.float32)  # (1, 70, 35, 2)


def interp(Wn, grid, bs=256):
    """(n, L, 17, 13, 4) -> (n, L, 4, 70, 35), interpolacion bilineal a la grilla WRF."""
    L = Wn.shape[1]
    out = np.empty((len(Wn), L, 4, H, W), np.float32)
    for s in range(0, len(Wn), bs):
        x = torch.from_numpy(Wn[s:s + bs]).permute(0, 1, 4, 2, 3).reshape(-1, 4, 17, 13)
        y = F.grid_sample(x, grid.expand(len(x), -1, -1, -1), mode='bilinear', align_corners=True)
        out[s:s + bs] = y.reshape(-1, L, 4, H, W).numpy()
    return out


def static_maps(st):
    """Relieve, pendientes y coordenadas normalizadas: (5, 70, 35)."""
    dem = st['dem'].astype(np.float32)
    dy, dx = np.gradient(dem)
    LAT, LON = np.meshgrid(st['wrf_lats'], st['wrf_lons'], indexing='ij')
    maps = [dem, dx, dy, LAT, LON]
    return np.stack([(m - m.mean()) / (m.std() + 1e-6) for m in maps]).astype(np.float32)


def scalars(t, use_doy):
    """Predictores no espaciales: hora UTC (y dia del ano si se pide)."""
    ts = pd.to_datetime(t, format='%Y%m%d%H')
    ang = 2 * np.pi * ts.hour.values / 24
    s = [np.sin(ang), np.cos(ang)]
    if use_doy:
        d = 2 * np.pi * ts.dayofyear.values / 365.25
        s += [np.sin(d), np.cos(d)]
    return np.stack(s, 1).astype(np.float32)


def load():
    tr, te, st = (np.load(DATA / f) for f in ('train.npz', 'test.npz', 'static.npz'))
    return tr['X'], tr['Y'], tr['times'].astype(str), te['X'], te['times'].astype(str), st


# ----------------------------------------------------------------------------- modelos

def block(i, o, p=0.0):
    """p > 0 agrega Dropout2d (apaga canales enteros) entre las dos convoluciones."""
    drop = [nn.Dropout2d(p)] if p > 0 else []
    return nn.Sequential(
        nn.Conv2d(i, o, 3, padding=1), nn.GroupNorm(8, o), nn.GELU(), *drop,
        nn.Conv2d(o, o, 3, padding=1), nn.GroupNorm(8, o), nn.GELU())


class UNet(nn.Module):
    """U-Net de 3 niveles. Los escalares (hora, dia) entran al cuello de botella via MLP,
    como en el emulador de Doury et al. (2023). aux=True agrega la rama de elevacion de
    UNet-AE (Sha et al., 2020)."""

    def __init__(self, cin, cout, w, n_scalar, aux, depth=3, p=0.0):
        super().__init__()
        ch = [w * 2 ** i for i in range(depth + 1)]
        self.inc = block(cin, ch[0])
        self.downs = nn.ModuleList([block(ch[i], ch[i + 1], p) for i in range(depth)])
        self.mlp = nn.Sequential(nn.Linear(n_scalar, 128), nn.GELU(), nn.Linear(128, ch[-1]))
        self.ups = nn.ModuleList([nn.ConvTranspose2d(ch[i + 1], ch[i], 2, stride=2) for i in reversed(range(depth))])
        self.upb = nn.ModuleList([block(ch[i] * 2, ch[i], p) for i in reversed(range(depth))])
        self.out = nn.Conv2d(ch[0], cout, 1)
        self.aux = nn.Conv2d(ch[0], 1, 1) if aux else None

    def forward(self, x, s, c=None):
        skips = [self.inc(x)]
        for d in self.downs:
            skips.append(d(F.max_pool2d(skips[-1], 2)))
        h = skips.pop() + self.mlp(s)[..., None, None]
        if c is not None:                      # contexto de gran escala (GFS completo)
            h = h + c[..., None, None]
        for up, b in zip(self.ups, self.upb):
            h = b(torch.cat([up(h), skips.pop()], 1))
        return self.out(h), (self.aux(h) if self.aux is not None else None)


class ConvLSTMCell(nn.Module):
    def __init__(self, cin, ch):
        super().__init__()
        self.conv = nn.Conv2d(cin + ch, 4 * ch, 3, padding=1)

    def forward(self, x, state):
        h, c = state
        i, f, o, g = self.conv(torch.cat([x, h], 1)).chunk(4, 1)
        c = torch.sigmoid(f) * c + torch.sigmoid(i) * torch.tanh(g)
        return torch.sigmoid(o) * torch.tanh(c), c


class ConvCtxMap(nn.Module):
    """Contexto espacial: CNN dilatada sobre el GFS completo (17x13, campo receptivo ~13 puntos =
    casi todo el dominio) y luego se muestrea en la posicion de cada pixel WRF. A diferencia de
    --ctx (un vector global), cada pixel recibe el contexto de SU ubicacion."""

    def __init__(self, n_in, grid, out=16, d=64):
        super().__init__()
        self.register_buffer('grid', grid)                                 # (1, 70, 35, 2)
        self.net = nn.Sequential(
            nn.Conv2d(n_in, d, 3, padding=1), nn.GELU(),
            nn.Conv2d(d, d, 3, padding=2, dilation=2), nn.GELU(),
            nn.Conv2d(d, d, 3, padding=4, dilation=4), nn.GELU(),
            nn.Conv2d(d, out, 1))

    def forward(self, g, dyn):
        f = self.net(g)
        return F.grid_sample(f, self.grid.expand(len(g), -1, -1, -1), mode='bilinear', align_corners=True)


class XAttnCtx(nn.Module):
    """Atencion cruzada tipo grafo bipartito: cada pixel WRF (query: su GFS interpolado + posicion)
    atiende a los 221 puntos GFS (tokens: valores + posicion). Al logit se suma un sesgo aprendido
    de la posicion RELATIVA (dx, dy) pixel->punto, para que pueda aprender p.ej. 'viento arriba'."""

    def __init__(self, n_in, grid, out=16, d=64, heads=4):
        super().__init__()
        qpos = grid[0].reshape(-1, 2)                                      # (P, 2) en coords [-1, 1]
        gy, gx = torch.meshgrid(torch.linspace(-1, 1, 17), torch.linspace(-1, 1, 13), indexing='ij')
        kpos = torch.stack([gx, gy], -1).reshape(-1, 2)                    # (N, 2), mismo orden que g
        self.register_buffer('qpos', qpos)
        self.register_buffer('kpos', kpos)
        self.register_buffer('rel', qpos[:, None] - kpos[None])            # (P, N, 2)
        self.h, self.dk = heads, d // heads
        self.bias = nn.Sequential(nn.Linear(2, 32), nn.GELU(), nn.Linear(32, heads))
        self.tok = nn.Sequential(nn.Linear(n_in + 2, d), nn.GELU(), nn.LayerNorm(d))
        self.qin = nn.Sequential(nn.Linear(n_in + 2, d), nn.GELU(), nn.LayerNorm(d))
        self.k, self.v, self.q = nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d)
        self.o = nn.Linear(d, out)

    def forward(self, g, dyn):
        B = len(g)
        t = torch.cat([g.flatten(2).transpose(1, 2), self.kpos.expand(B, -1, -1)], -1)
        t = self.tok(t)                                                    # (B, N, d)
        qi = torch.cat([dyn.flatten(1, 2).flatten(2).transpose(1, 2), self.qpos.expand(B, -1, -1)], -1)
        qi = self.qin(qi)                                                  # (B, P, d)
        sp = lambda x: x.view(B, -1, self.h, self.dk).transpose(1, 2)     # (B, h, *, dk)
        q, k, v = sp(self.q(qi)), sp(self.k(t)), sp(self.v(t))
        logits = q @ k.transpose(-1, -2) / self.dk ** 0.5 + self.bias(self.rel).permute(2, 0, 1)
        o = (logits.softmax(-1) @ v).transpose(1, 2).reshape(B, -1, self.h * self.dk)
        return self.o(o).transpose(1, 2).reshape(B, -1, H, W)             # (B, out, 70, 35)


class Downscaler(nn.Module):
    """Entrada comun para todos los modelos:
    dyn (B, 3, 4, 70, 35) = GFS normalizado e interpolado, s (B, n_scalar).
    Salida (B, 70, 35, 4) = residuo normalizado respecto de la base (climatologia o GFS)."""

    def __init__(self, kind, static, n_scalar, w, aux, n_learned=8, n_t=3, p=0.0, ctx=False,
                 ctx_map='none', grid=None, n_map=16):
        super().__init__()
        self.kind = kind
        self.cmap = {'none': None,
                     'conv': lambda: ConvCtxMap(4 * n_t, grid, n_map),
                     'attn': lambda: XAttnCtx(4 * n_t, grid, n_map)}[ctx_map]
        self.cmap = self.cmap() if self.cmap else None
        extra = n_map if self.cmap is not None else 0
        # ctx: codificador del GFS COMPLETO (17x13). La interpolacion a la grilla WRF solo usa los
        # 8x4 puntos GFS que caen dentro del dominio; aqui entra el resto (flujo de gran escala).
        self.ctx = nn.Sequential(
            nn.Conv2d(4 * n_t, 32, 3, padding=1), nn.GELU(),
            nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.GELU(),          # 17x13 -> 9x7
            nn.Flatten(), nn.Linear(64 * 9 * 7, 256), nn.GELU(),
            nn.Linear(256, w * 8)) if ctx else None                       # canales del cuello
        self.register_buffer('static', torch.from_numpy(static)[None])
        self.learned = nn.Parameter(torch.zeros(1, n_learned, H, W))      # sesgo espacial aprendido
        ns = static.shape[0] + n_learned
        if kind == 'unet':
            self.core = UNet(4 * n_t + ns + extra, 4, w, n_scalar, aux, p=p)
        elif kind == 'convlstm':
            self.ch = max(16, w // 2)
            self.cell = ConvLSTMCell(4 + ns, self.ch)
            self.core = UNet(self.ch + ns + extra, 4, w, n_scalar, aux, p=p)
        else:
            raise ValueError(kind)

    def forward(self, dyn, s, g=None):
        B = dyn.shape[0]
        cx = self.ctx(g) if self.ctx is not None else None   # ojo: 'c' es el estado de la LSTM
        st = torch.cat([self.static, self.learned], 1).expand(B, -1, -1, -1)
        if self.kind == 'unet':
            x = torch.cat([dyn.flatten(1, 2), st], 1)
        else:
            h = c = dyn.new_zeros(B, self.ch, H, W)
            for k in range(dyn.shape[1]):
                h, c = self.cell(torch.cat([dyn[:, k], st], 1), (h, c))
            x = torch.cat([h, st], 1)
        if self.cmap is not None:
            x = torch.cat([x, self.cmap(g, dyn)], 1)
        x = F.pad(x, (0, PAD_W - W, 0, PAD_H - H), mode='replicate')
        out, aux = self.core(x, s, cx)
        out = out[..., :H, :W].permute(0, 2, 3, 1)
        return out, (aux[..., :H, :W] if aux is not None else None)


# ----------------------------------------------------------------------------- utilidades

def score(pred, true, clim_rmse):
    rmse = np.sqrt(((pred - true) ** 2).mean(axis=(0, 1, 2)))
    return float(1 - (rmse / clim_rmse).mean()), {v: round(float(r), 4) for v, r in zip(VARS, rmse)}


def reference(Ytr, ttr):
    """RMSE de la climatologia en validacion: el denominador de la metrica (fijo para todos)."""
    val = ttr >= VAL_START
    clim = climatology(Ytr[~val], ttr[~val])
    return np.sqrt(((clim[hour(ttr[val])] - Ytr[val]) ** 2).mean(axis=(0, 1, 2)))


def predict(model, D, S, base, r_mu, r_sd, dev, G=None, bs=64):
    model.eval()
    out = []
    with torch.no_grad():
        for s in range(0, len(D), bs):
            g = torch.from_numpy(G[s:s + bs]).to(dev) if G is not None else None
            o, _ = model(torch.from_numpy(D[s:s + bs]).to(dev), torch.from_numpy(S[s:s + bs]).to(dev), g)
            out.append(o.float().cpu().numpy())
    return base + r_mu + np.concatenate(out) * r_sd


def write_submission(P, tte, path):
    sample = pd.read_csv(DATA / 'sample_submission.csv')
    pos = {k: i for i, k in enumerate(tte)}
    parts = sample['id'].str.split('_', expand=True)
    ti = parts[0].map(pos).values
    r, c = parts[1].astype(int).values, parts[2].astype(int).values
    sub = pd.DataFrame({'id': sample['id']})
    for k, v in enumerate(VARS):
        sub[v] = P[ti, r, c, k].round(3)
    sub.to_csv(path, index=False)
    print('Submission:', path, sub.shape)


def set_seed(seed, deterministic):
    torch.manual_seed(seed)
    np.random.seed(seed)
    if deterministic:
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        torch.use_deterministic_algorithms(True, warn_only=True)


def log_result(row):
    RUNS.mkdir(exist_ok=True)
    f = RUNS / 'results.csv'
    if f.exists():                             # si cambiaron las columnas, archiva el csv viejo
        with open(f) as fh:
            header = fh.readline().strip().split(',')
        if header != list(row):
            f.rename(RUNS / f'results_old_{int(time.time())}.csv')
    new = not f.exists()
    with open(f, 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


# ----------------------------------------------------------------------------- entrenamiento

def train(a):
    set_seed(a.seed, not a.no_det)
    rng = np.random.default_rng(a.seed)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    out_dir = RUNS / a.name
    out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    Xtr, Ytr, ttr, Xte, tte, st = load()
    val = ttr >= VAL_START
    fit = np.ones(len(ttr), bool) if a.full else ~val
    if a.fit_from:                             # descarta lo anterior (cambio de estacion)
        fit &= ttr >= a.fit_from
    fit_idx, val_idx = np.where(fit)[0], np.where(val)[0]
    if a.quick:
        fit_idx, val_idx = fit_idx[:96], val_idx[:48]
    # Muestreo por recencia: una hora de hace `recency` dias sale la mitad de veces que la ultima
    p_fit = None
    if a.recency > 0:
        tf = pd.to_datetime(ttr[fit_idx], format='%Y%m%d%H')
        age = (tf.max() - tf).total_seconds().values / 86400
        p_fit = 0.5 ** (age / a.recency)
        p_fit = p_fit / p_fit.sum()
        print(f'recencia {a.recency} d: tamano efectivo {1 / (p_fit ** 2).sum():.0f} de {len(fit_idx)} horas')
    clim_rmse = reference(Ytr, ttr)

    # Normalizacion: SOLO con las horas de entrenamiento (se guarda para el producto)
    mu_x = Xtr[fit].mean((0, 1, 2)).astype(np.float32)
    sd_x = Xtr[fit].std((0, 1, 2)).astype(np.float32)
    grid = make_grid(st)
    lags = [int(v) for v in a.lags.split(',')]
    assert 0 in lags, '--lags debe incluir 0 (la hora t)'
    i0 = lags.index(0)
    Wtr = (windows(Xtr, ttr, lags) - mu_x) / sd_x               # (n, L, 17, 13, 4) normalizado
    Wte = (windows(Xte, tte, lags) - mu_x) / sd_x
    Dtr, Dte = interp(Wtr, grid), interp(Wte, grid)
    # GFS completo para el codificador de contexto: (n, L*4, 17, 13), mismo orden que dyn
    to_g = lambda Wn: np.ascontiguousarray(Wn.transpose(0, 1, 4, 2, 3).reshape(len(Wn), -1, 17, 13))
    use_g = a.ctx or a.ctx_map != 'none'
    Gtr, Gte = (to_g(Wtr), to_g(Wte)) if use_g else (None, None)
    del Wtr, Wte
    Str, Ste = scalars(ttr, a.doy), scalars(tte, a.doy)

    # Base sobre la que el modelo predice el residuo
    if a.target == 'clim':                     # starter: climatologia por hora
        clim_fit = climatology(Ytr[fit], ttr[fit])
        base_tr, base_te = clim_fit[hour(ttr)], clim_fit[hour(tte)]
    else:                                      # GFS interpolado de la hora t
        base_tr = (Dtr[:, i0] * sd_x[:, None, None] + mu_x[:, None, None]).transpose(0, 2, 3, 1)
        base_te = (Dte[:, i0] * sd_x[:, None, None] + mu_x[:, None, None]).transpose(0, 2, 3, 1)
        clim_fit = None
    R = Ytr[fit_idx] - base_tr[fit_idx]
    r_mu = R.mean((0, 1, 2)).astype(np.float32)
    r_sd = R.std((0, 1, 2)).astype(np.float32)
    del R

    # Bolsa de entrenamiento. Con --pseudo se suman horas SIN etiqueta real (las del test y, en
    # modo validacion, tambien las de validacion: simula el escenario final), etiquetadas con
    # las predicciones de un ensemble. Adapta el modelo a la distribucion de esas horas.
    # La validacion se sigue midiendo contra Ytr real (pv usa Dtr/Ytr, no la bolsa).
    Dp, Sp, Bp, Yp, Gp, pool = Dtr, Str, base_tr, Ytr, Gtr, fit_idx
    if a.pseudo:
        assert p_fit is None, '--pseudo no se combina con --recency'
        src = RUNS / a.pseudo
        Yp = Ytr.copy()
        extra = []
        if not a.full:
            Yp[val_idx] = np.load(src / 'val_pred.npy')[:len(val_idx)]   # [:n] por --quick
            extra.append(val_idx)
        n = len(Dtr)
        Dp, Sp = np.concatenate([Dtr, Dte]), np.concatenate([Str, Ste])
        Bp = np.concatenate([base_tr, base_te])
        Gp = np.concatenate([Gtr, Gte]) if use_g else None
        Yp = np.concatenate([Yp, np.load(src / 'test_pred.npy')])
        pool = np.concatenate([fit_idx, *extra, n + np.arange(len(Dte))])
        print(f'pseudo-etiquetas de {a.pseudo}: {len(pool) - len(fit_idx)} horas extra '
              f'sobre {len(fit_idx)} reales')

    # Peso de cada variable en la perdida. 'metric': la metrica divide el RMSE entre el de la
    # climatologia, asi que el error en unidades fisicas se escala por clim_rmse (calculado
    # SOLO con las horas de entrenamiento, para no filtrar la validacion).
    if a.loss_w == 'metric':
        clim_f = climatology(Ytr[fit], ttr[fit])
        crm = np.sqrt(((clim_f[hour(ttr[fit])] - Ytr[fit]) ** 2).mean(axis=(0, 1, 2)))
        lw = (r_sd / crm) ** 2
        lw = lw / lw.mean()
    else:
        lw = np.ones(4)
    print('pesos de la perdida (RH, T, U, V):', np.round(lw, 3))
    LW = torch.tensor(lw, dtype=torch.float32, device=dev)

    static = static_maps(st)
    model = Downscaler(a.model, static, Str.shape[1], a.width, a.aux_dem, n_t=len(lags), p=a.dropout,
                       ctx=a.ctx, ctx_map=a.ctx_map, grid=grid).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f'{a.name} · {a.model} · target={a.target} · {n_params / 1e6:.2f} M params · {dev}')

    dem_t = torch.from_numpy(static[:1]).to(dev)[None]                     # (1, 1, 70, 35)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    steps = a.epochs * int(np.ceil(len(pool) / a.bs))
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=steps)
    # EMA: copia del modelo con el promedio movil de los pesos; es la que se evalua y se guarda
    ema = copy.deepcopy(model).eval() if a.ema > 0 else None
    evm = ema if ema is not None else model

    best, best_ep, best_state, per_var = -9e9, -1, None, {}
    for ep in range(a.epochs):
        model.train()
        t0 = time.time()
        perm = (rng.choice(pool, size=len(pool), p=p_fit) if p_fit is not None
                else rng.permutation(pool))
        for s in range(0, len(perm), a.bs):
            b = np.sort(perm[s:s + a.bs])
            x = torch.from_numpy(Dp[b]).to(dev)
            sc = torch.from_numpy(Sp[b]).to(dev)
            y = torch.from_numpy((Yp[b] - Bp[b] - r_mu) / r_sd).float().to(dev)
            g = torch.from_numpy(Gp[b]).to(dev) if Gp is not None else None
            out, aux = model(x, sc, g)
            loss = (((out - y) ** 2).mean((0, 1, 2)) * LW).mean()
            if aux is not None:
                loss = loss + a.aux_w * F.mse_loss(aux, dem_t.expand_as(aux))
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            if ema is not None:
                with torch.no_grad():
                    for pe, pm in zip(ema.parameters(), model.parameters()):
                        pe.lerp_(pm, 1 - a.ema)
        stop = a.stop_at and ep + 1 >= a.stop_at
        if a.full:
            print(f'epoca {ep + 1:02d} · loss {loss.item():.3f} · {time.time() - t0:.0f}s')
            if stop:
                break
            continue
        pv = predict(evm, Dtr[val_idx], Str[val_idx], base_tr[val_idx], r_mu, r_sd, dev,
                     G=Gtr[val_idx] if Gtr is not None else None)
        sc_val, pvar = score(pv, Ytr[val_idx], clim_rmse)
        if sc_val > best:
            best, best_ep, per_var = sc_val, ep + 1, pvar
            best_state = {k: v.detach().clone() for k, v in evm.state_dict().items()}
            np.save(out_dir / 'val_pred.npy', pv.astype(np.float32))
        print(f'epoca {ep + 1:02d} · loss {loss.item():.3f} · val {sc_val:.4f} · {pvar} · {time.time() - t0:.0f}s')
        if stop:
            break

    if best_state is not None:
        evm.load_state_dict(best_state)
    P = predict(evm, Dte, Ste, base_te, r_mu, r_sd, dev, G=Gte)

    torch.save(evm.state_dict(), out_dir / 'model.pt')
    np.savez(out_dir / 'stats.npz', mu_x=mu_x, sd_x=sd_x, r_mu=r_mu, r_sd=r_sd,
             clim=clim_fit if clim_fit is not None else np.zeros(0), static=static)
    np.save(out_dir / 'test_pred.npy', P.astype(np.float32))
    (out_dir / 'config.json').write_text(json.dumps(vars(a), indent=2))
    metrics = {'val_score': None if a.full else round(best, 4), 'best_epoch': best_ep,
               'rmse': per_var, 'params': n_params, 'minutes': round((time.time() - t_start) / 60, 1)}
    (out_dir / 'metrics.json').write_text(json.dumps(metrics, indent=2))
    if a.submit:
        write_submission(P, tte, out_dir / 'submission.csv')
    if not a.quick:
        log_result({'name': a.name, 'model': a.model, 'target': a.target, 'aux_dem': a.aux_dem,
                    'doy': a.doy, 'width': a.width, 'lags': a.lags.replace(',', ' '), 'recency': a.recency, 'fit_from': a.fit_from, 'dropout': a.dropout, 'pseudo': a.pseudo, 'ctx': a.ctx, 'ctx_map': a.ctx_map, 'epochs': a.epochs, 'stop_at': a.stop_at, 'lr': a.lr, 'wd': a.wd,
                    'bs': a.bs, 'ema': a.ema, 'loss_w': a.loss_w, 'seed': a.seed, 'full': a.full,
                    'best_epoch': best_ep, 'val_score': metrics['val_score'],
                    **{f'rmse_{v}': per_var.get(v) for v in VARS}, 'params': n_params,
                    'minutes': metrics['minutes']})
    print('Listo:', out_dir, metrics)
    return metrics


def run_seeds(a):
    """Corre --seeds semillas seguidas (nombre_s0, nombre_s1, ...) y luego su ensemble."""
    names, scores = [], []
    for k in range(a.seeds):
        b = argparse.Namespace(**vars(a))
        b.seed = a.seed + k
        b.name = f'{a.name}_s{b.seed}'
        m = train(b)
        names.append(b.name)
        scores.append(m['val_score'])
    if not a.full:
        print(f'\n{a.name}: semillas {scores} · media {np.mean(scores):.4f} ± {np.std(scores):.4f}')
    if not a.quick:
        ensemble(names, f'{a.name}_ens')


def ensemble(names, out_name):
    """Promedia test_pred.npy de varias corridas; si todas tienen val_pred.npy, reporta su score."""
    _, Ytr, ttr, _, tte, _ = load()
    val = ttr >= VAL_START
    vals = [RUNS / n / 'val_pred.npy' for n in names]
    out_dir = RUNS / out_name
    out_dir.mkdir(parents=True, exist_ok=True)
    if all(p.exists() for p in vals):
        pv = np.mean([np.load(p) for p in vals], 0)
        if len(pv) == val.sum():
            print('Ensemble val:', score(pv, Ytr[val], reference(Ytr, ttr)))
            np.save(out_dir / 'val_pred.npy', pv.astype(np.float32))   # sirve para --pseudo
    P = np.mean([np.load(RUNS / n / 'test_pred.npy') for n in names], 0)
    np.save(out_dir / 'test_pred.npy', P.astype(np.float32))
    (out_dir / 'members.json').write_text(json.dumps(names))
    write_submission(P, tte, out_dir / 'submission.csv')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--name', default='exp')
    p.add_argument('--model', choices=['unet', 'convlstm'], default='unet')
    p.add_argument('--target', choices=['clim', 'gfs'], default='clim',
                   help='base del residuo: climatologia por hora (starter) o GFS interpolado')
    p.add_argument('--aux-dem', action='store_true', help='rama auxiliar de elevacion (UNet-AE)')
    p.add_argument('--aux-w', type=float, default=0.1)
    p.add_argument('--doy', action='store_true',
                   help='agrega el dia del ano. OJO: el test (jul-ago) cae fuera del rango de train (feb-jun)')
    p.add_argument('--width', type=int, default=48)
    p.add_argument('--epochs', type=int, default=40)
    p.add_argument('--lags', default='2,1,0',
                   help='horas de GFS que entran, como t-lag; negativo = futuro. Ej: 6,3,2,1,0,-1,-2,-3,-6')
    p.add_argument('--dropout', type=float, default=0.0, help='Dropout2d en los bloques de la U-Net')
    p.add_argument('--ctx', action='store_true',
                   help='codificador del GFS completo 17x13 inyectado en el cuello de la U-Net')
    p.add_argument('--ctx-map', default='none', choices=['none', 'conv', 'attn'],
                   help='contexto espacial del GFS completo: conv (CNN dilatada) o attn (atencion cruzada)')
    p.add_argument('--pseudo', default='', help='corrida/ensemble cuyas predicciones sirven de '
                   'pseudo-etiquetas (test_pred.npy; y val_pred.npy si no es --full)')
    p.add_argument('--recency', type=float, default=0,
                   help='vida media en dias del muestreo por recencia (0 = uniforme)')
    p.add_argument('--fit-from', default='', help='entrena solo desde esta fecha, ej. 2024050100')
    p.add_argument('--stop-at', type=int, default=0,
                   help='corta en esa epoca sin cambiar el plan de LR de --epochs (para --full)')
    p.add_argument('--bs', type=int, default=32)
    p.add_argument('--lr', type=float, default=2e-3)
    p.add_argument('--wd', type=float, default=1e-4)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--seeds', type=int, default=1,
                   help='N semillas seguidas desde --seed (nombre_s0, _s1, ...) + su ensemble')
    p.add_argument('--ema', type=float, default=0.0,
                   help='decay del promedio movil de pesos (ej. 0.998); 0 = apagado')
    p.add_argument('--loss-w', choices=['none', 'metric'], default='none',
                   help="'metric' pesa cada variable como lo hace la metrica (RMSE / RMSE climatologia)")
    p.add_argument('--no-det', action='store_true', help='desactiva el modo determinista (mas rapido)')
    p.add_argument('--full', action='store_true', help='entrena con train + val (para la submission final)')
    p.add_argument('--submit', action='store_true', help='escribe submission.csv en runs/<name>/')
    p.add_argument('--quick', action='store_true', help='prueba de humo: pocas muestras')
    p.add_argument('--ensemble', nargs='+', metavar='RUN', help='promedia corridas existentes')
    p.add_argument('--out', default=None, help='nombre de la carpeta del ensemble')
    a = p.parse_args()
    if a.ensemble:
        ensemble(a.ensemble, a.out or 'ens_' + '+'.join(a.ensemble))
    elif a.seeds > 1:
        run_seeds(a)
    else:
        train(a)
