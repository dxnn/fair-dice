"""
Fair D5: free-direction toothpicks (3 DOF each) + ball.
Total: 3 + 15 = 18 DOF for 4 constraints.
Uses differential_evolution with 100K dirs (faster iterations).
"""
import numpy as np
from scipy.optimize import differential_evolution


def sample_dirs(n, seed=42):
    rng = np.random.default_rng(seed)
    d = rng.standard_normal((n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)

DIRS = sample_dirs(100_000)


def probs(c, verts, faces):
    N = len(faces)
    bc = verts.mean(0)
    normals, points = np.zeros((N, 3)), np.zeros((N, 3))
    for i, f in enumerate(faces):
        v = verts[f]
        points[i] = v.mean(0)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        n = n / np.linalg.norm(n)
        if np.dot(n, points[i] - bc) < 0:
            n = -n
        normals[i] = n
    w = np.einsum('ij,ij->i', c - points, normals)
    if np.any(w >= -1e-10):
        return None
    nd = DIRS @ normals.T
    ok = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[ok] = np.broadcast_to(w, nd.shape)[ok] / nd[ok]
    return np.bincount(np.argmax(h, axis=1), minlength=N).astype(float) / len(DIRS)


def make_random_pyramid(seed=7):
    rng = np.random.default_rng(seed)
    base = np.array([
        [0.8 + rng.normal(0, 0.3), -0.5 + rng.normal(0, 0.3), 0],
        [1.0 + rng.normal(0, 0.3),  0.8 + rng.normal(0, 0.3), 0],
        [-0.6 + rng.normal(0, 0.3), 0.9 + rng.normal(0, 0.3), 0],
        [-0.8 + rng.normal(0, 0.3), -0.6 + rng.normal(0, 0.3), 0],
    ])
    apex = np.array([rng.normal(0, 0.3), rng.normal(0, 0.3), 1.3 + rng.normal(0, 0.3)])
    return np.vstack([base, apex]), [[0,1,2,3], [0,1,4], [1,2,4], [2,3,4], [3,0,4]]


V, FACES = make_random_pyramid(seed=7)
NV, NF = len(V), len(FACES)


def objective(x):
    s = x[:3]
    deltas = x[3:].reshape(NV, 3)
    vv = V + deltas
    c = 0.15 * vv.mean(0) + 0.85 * s
    p = probs(c, vv, FACES)
    if p is None:
        return 1.0
    return np.sum((p - 1.0 / NF) ** 2)


def main():
    p0 = probs(V.mean(0), V, FACES)
    print(f"Ugly pyramid: {NF} faces, {NV} verts, {len(DIRS):,} dirs")
    print(f"Initial: {np.round(p0, 4)}, unfairness={max(abs(p0[i]-1/NF) for i in range(NF)):.4f}")

    bounds = [(-2, 2)] * 3 + [(-1.5, 1.5)] * (NV * 3)

    print(f"Running DE: 18 DOF, maxiter=300, popsize=30...")
    result = differential_evolution(
        objective, bounds, seed=42,
        maxiter=300, popsize=30, tol=1e-14,
        mutation=(0.5, 1.5), recombination=0.9,
    )

    s = result.x[:3]
    deltas = result.x[3:].reshape(NV, 3)
    vv = V + deltas
    c = 0.15 * vv.mean(0) + 0.85 * s
    p = probs(c, vv, FACES)
    uf = max(abs(p[i] - 1/NF) for i in range(NF))
    print(f"\nResult (obj={result.fun:.2e}):")
    print(f"  Probs: {np.round(p, 4)}")
    print(f"  Unfairness: {uf:.4f}")
    print(f"  Max vertex displacement: {max(np.linalg.norm(deltas[i]) for i in range(NV)):.3f}")
    if uf < 0.01:
        print(f"  *** FAIR D5! ***")
    elif uf < 0.03:
        print(f"  Almost fair (within 3%)")


if __name__ == "__main__":
    main()
