"""
Hard case: make a random ugly 5-faced polytope fair with toothpicks + ball.
Uses a triangular prism (always 5 faces) with randomized vertices.
"""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import ConvexHull


def sample_dirs(n, seed=42):
    rng = np.random.default_rng(seed)
    d = rng.standard_normal((n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def face_data(verts, faces):
    ns, ps = [], []
    bc = verts.mean(0)
    for f in faces:
        v = verts[f]
        p = v.mean(0)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        n = n / np.linalg.norm(n)
        if np.dot(n, p - bc) < 0:
            n = -n
        ns.append(n)
        ps.append(p)
    return np.array(ns), np.array(ps)


def probs(c, verts, faces, dirs):
    ns, ps = face_data(verts, faces)
    N = len(faces)
    w = np.array([np.dot(c - ps[i], ns[i]) for i in range(N)])
    if np.any(w >= -1e-10):
        return None
    nd = dirs @ ns.T
    ok = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[ok] = np.broadcast_to(w, nd.shape)[ok] / nd[ok]
    return np.bincount(np.argmax(h, axis=1), minlength=N).astype(float) / len(dirs)


def make_ugly_prism(seed=13):
    """Random deformed triangular prism. Always gives some number of faces."""
    rng = np.random.default_rng(seed)
    bot = np.array([[1.1, -0.3, 0], [-0.7, 0.9, 0], [-0.4, -0.8, 0]])
    bot += rng.normal(0, 0.15, bot.shape)
    top = bot + [0, 0, 1.0]
    top += rng.normal(0, 0.2, top.shape)
    V = np.vstack([bot, top])
    hull = ConvexHull(V)
    faces = [list(s) for s in hull.simplices]
    return V, faces


def solve(verts, faces, dirs, lam=0.85, use_toothpicks=True, maxiter=5000):
    N = len(faces)
    nv = len(verts)
    ndof = 3 + (nv * 3 if use_toothpicks else 0)

    def obj(x):
        s = x[:3]
        if use_toothpicks:
            vv = verts + x[3:].reshape(nv, 3)
        else:
            vv = verts
        c = (1 - lam) * vv.mean(0) + lam * s
        p = probs(c, vv, faces, dirs)
        if p is None:
            return 1e3
        return np.sum((p - 1.0 / N) ** 2)

    x0 = np.zeros(ndof)
    x0[:3] = verts.mean(0)
    res = minimize(obj, x0, method='Nelder-Mead',
                   options={'maxiter': maxiter, 'fatol': 1e-14, 'adaptive': True})
    return res


def main():
    # Start small
    n_dirs = 50_000
    dirs = sample_dirs(n_dirs)

    V, faces = make_ugly_prism(seed=13)
    N = len(faces)
    nv = len(V)
    print(f"Polytope: {N} faces, {nv} verts")
    print(f"Directions: {n_dirs:,}")

    cen = V.mean(0)
    p0 = probs(cen, V, faces, dirs)
    print(f"\nInitial probs at centroid: {np.round(p0, 4)}")
    print(f"Max unfairness: {max(abs(p0[i] - 1/N) for i in range(N)):.4f}")

    # Ball only
    print(f"\n--- Ball only (3 DOF, {N-1} constraints) ---")
    r1 = solve(V, faces, dirs, use_toothpicks=False, maxiter=5000)
    lam = 0.85
    c1 = (1 - lam) * cen + lam * r1.x[:3]
    p1 = probs(c1, V, faces, dirs)
    uf1 = max(abs(p1[i] - 1/N) for i in range(N))
    print(f"Probs: {np.round(p1, 4)}")
    print(f"Unfairness: {uf1:.4f}")

    # Ball + toothpicks
    print(f"\n--- Ball + toothpicks ({3 + 3*nv} DOF, {N-1} constraints) ---")
    r2 = solve(V, faces, dirs, use_toothpicks=True, maxiter=20000)
    s2 = r2.x[:3]
    d2 = r2.x[3:].reshape(nv, 3)
    V2 = V + d2
    c2 = (1 - lam) * V2.mean(0) + lam * s2
    p2 = probs(c2, V2, faces, dirs)
    if p2 is not None:
        uf2 = max(abs(p2[i] - 1/N) for i in range(N))
        print(f"Probs: {np.round(p2, 4)}")
        print(f"Unfairness: {uf2:.4f}")
        print(f"Max vertex displacement: {max(np.linalg.norm(d2[i]) for i in range(nv)):.3f}")
        print(f"\nBall only: {uf1:.4f}  vs  Ball+picks: {uf2:.4f}")
    else:
        print("CoM outside polytope")


if __name__ == "__main__":
    main()
