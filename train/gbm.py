"""LightGBM por pixel: otra familia de modelos para mezclar con la U-Net.

Cada fila = (hora, pixel WRF). Predice el residuo Y - GFS interpolado (como --target gfs),
un modelo por variable. Usa los mismos datos, split y metrica que experimentos.py y guarda
val_pred.npy / test_pred.npy con la misma forma (n, 70, 35, 4), asi el ensemble los mezcla.

  python train/gbm.py --name gbm                       # con validacion (early stopping)
  python train/gbm.py --name full_gbm --full --rounds-from gbm   # toda la data, mismas rondas
  python train/gbm.py --blend w96_s0 w96_s1 w96_s2 --with gbm --out blend_w96_gbm
  python train/gbm.py --blend full_w96_s0 ... --with full_gbm --w 0.3 --out full_blend
"""
import argparse
import json
import time

import numpy as np

import experimentos as ex

FEATS = (['gfs_' + v for v in ex.VARS] + ['d1_' + v for v in ex.VARS] + ['d2_' + v for v in ex.VARS]
         + ['mean_' + v for v in ex.VARS] + ['dem', 'dx', 'dy', 'lat', 'lon', 'row', 'col', 'h_sin', 'h_cos'])


def features(X, t, grid, static):
    """X (n, 17, 13, 4) -> filas (n*70*35, F) float32 y base GFS interpolado (n, 70, 35, 4)."""
    D = ex.interp(ex.windows(X, t, (2, 1, 0)), grid)          # (n, 3, 4, 70, 35), sin normalizar
    n = len(D)
    g = D[:, 2]
    mean = np.broadcast_to(X.mean((1, 2))[:, :, None, None], g.shape)   # estado de gran escala
    s = ex.scalars(t, False)
    rc = np.stack(np.meshgrid(np.arange(ex.H), np.arange(ex.W), indexing='ij')).astype(np.float32)
    per_t = np.concatenate([g, g - D[:, 1], g - D[:, 0], mean,
                            np.broadcast_to(s[:, :, None, None], (n, 2, ex.H, ex.W))], 1)
    fixed = np.broadcast_to(np.concatenate([static, rc])[None], (n, 7, ex.H, ex.W))
    F = np.concatenate([per_t[:, :16], fixed, per_t[:, 16:]], 1)    # orden de FEATS
    rows = F.transpose(0, 2, 3, 1).reshape(-1, F.shape[1]).astype(np.float32)
    return rows, g.transpose(0, 2, 3, 1)


def train(a):
    import lightgbm as lgb
    t0 = time.time()
    rng = np.random.default_rng(a.seed)
    Xtr, Ytr, ttr, Xte, tte, st = ex.load()
    val = ttr >= ex.VAL_START
    fit = np.ones(len(ttr), bool) if a.full else ~val
    grid, static = ex.make_grid(st), ex.static_maps(st)

    Ftr, Btr = features(Xtr, ttr, grid, static)
    Fte, Bte = features(Xte, tte, grid, static)
    R = (Ytr - Btr).reshape(-1, 4)                              # residuo por fila
    npix = ex.H * ex.W
    row_fit = np.repeat(fit, npix)
    fit_rows = np.where(row_fit)[0]
    fit_rows = rng.choice(fit_rows, int(len(fit_rows) * a.row_frac), replace=False)
    val_rows = np.where(~row_fit)[0]
    es_rows = rng.choice(val_rows, min(len(val_rows), 400_000), replace=False) if len(val_rows) else None
    print(f'{a.name}: {len(fit_rows):,} filas de entrenamiento, {len(FEATS)} features')

    rounds = None
    if a.rounds_from:
        rounds = json.loads((ex.RUNS / a.rounds_from / 'metrics.json').read_text())['best_iter']
    params = dict(objective='regression', learning_rate=a.lr, num_leaves=a.leaves, min_data_in_leaf=200,
                  feature_fraction=0.8, bagging_fraction=0.7, bagging_freq=1, lambda_l2=1.0,
                  num_threads=a.threads, seed=a.seed, verbose=-1)
    Pv = np.zeros((int((~fit).sum()), ex.H, ex.W, 4), np.float32) if not a.full else None
    Pt = np.zeros((len(tte), ex.H, ex.W, 4), np.float32)
    best_iter = {}
    for k, v in enumerate(ex.VARS):
        dtr = lgb.Dataset(Ftr[fit_rows], R[fit_rows, k], feature_name=FEATS, free_raw_data=False)
        if a.full:
            n_it = rounds[v] if rounds else a.rounds
            m = lgb.train(params, dtr, num_boost_round=n_it)
        else:
            dva = lgb.Dataset(Ftr[es_rows], R[es_rows, k], reference=dtr)
            m = lgb.train(params, dtr, num_boost_round=a.rounds, valid_sets=[dva],
                          callbacks=[lgb.early_stopping(100, verbose=False), lgb.log_evaluation(200)])
            n_it = m.best_iteration
            Pv[..., k] = m.predict(Ftr[val_rows], num_iteration=n_it).reshape(-1, ex.H, ex.W)
        best_iter[v] = int(n_it)
        Pt[..., k] = m.predict(Fte, num_iteration=n_it).reshape(-1, ex.H, ex.W)
        print(f'  {v}: {n_it} arboles · {(time.time() - t0) / 60:.1f} min')

    out = ex.RUNS / a.name
    out.mkdir(parents=True, exist_ok=True)
    Pt = Bte + Pt
    np.save(out / 'test_pred.npy', Pt.astype(np.float32))
    metrics = {'best_iter': best_iter, 'minutes': round((time.time() - t0) / 60, 1), 'val_score': None}
    if not a.full:
        Pv = Btr[~fit] + Pv
        np.save(out / 'val_pred.npy', Pv.astype(np.float32))
        sc, per_var = ex.score(Pv, Ytr[val], ex.reference(Ytr, ttr))
        metrics.update(val_score=round(sc, 4), rmse=per_var)
    (out / 'config.json').write_text(json.dumps(vars(a), indent=2))
    (out / 'metrics.json').write_text(json.dumps(metrics, indent=2))
    print('Listo:', out, metrics)
    if a.submit:
        ex.write_submission(Pt, tte, out / 'submission.csv')


def blend(a):
    """Mezcla (1-w)*promedio(--blend) + w*(--with). Sin --w, elige w en validacion."""
    _, Ytr, ttr, _, tte, _ = ex.load()
    val = ttr >= ex.VAL_START
    A = lambda f: np.mean([np.load(ex.RUNS / n / f) for n in a.blend], 0)
    B = lambda f: np.load(ex.RUNS / a.with_ / f)
    w = a.w
    if w is None:
        ref = ex.reference(Ytr, ttr)
        va, vb = A('val_pred.npy'), B('val_pred.npy')
        res = {round(x, 2): ex.score((1 - x) * va + x * vb, Ytr[val], ref)[0] for x in np.arange(0, 1.01, 0.1)}
        for x, s in res.items():
            print(f'  w={x:.1f} · val {s:.4f}')
        w = max(res, key=res.get)
        print(f'mejor w={w} · val {res[w]:.4f} (solo U-Net: {res[0.0]:.4f})')
    P = (1 - w) * A('test_pred.npy') + w * B('test_pred.npy')
    out = ex.RUNS / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / 'members.json').write_text(json.dumps({'base': a.blend, 'with': a.with_, 'w': float(w)}))
    ex.write_submission(P, tte, out / 'submission.csv')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--name', default='gbm')
    p.add_argument('--full', action='store_true')
    p.add_argument('--submit', action='store_true')
    p.add_argument('--rounds', type=int, default=3000, help='maximo de arboles (o fijo con --full)')
    p.add_argument('--rounds-from', default='', help='usa los arboles optimos de esta corrida con val')
    p.add_argument('--lr', type=float, default=0.05)
    p.add_argument('--leaves', type=int, default=255)
    p.add_argument('--row-frac', type=float, default=0.3, help='fraccion de filas (hora, pixel) a usar')
    p.add_argument('--threads', type=int, default=16)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--blend', nargs='+')
    p.add_argument('--with', dest='with_')
    p.add_argument('--w', type=float, default=None)
    p.add_argument('--out', default='blend')
    a = p.parse_args()
    blend(a) if a.blend else train(a)
