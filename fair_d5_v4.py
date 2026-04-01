"""
Fair D5: global optimization with differential_evolution.
Ball (3 DOF) + 5 radial toothpicks (5 DOF) = 8 DOF for 4 constraints.
"""
import numpy as np
from scipy.optimize import differential_evolution


def sample_dirs(n, seed=42):
    rng = np.random.default_rng(seed)
    d = rng.standard_normal((n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)

DIRS = sample_dirs(500_000)


def face_normal(verts, face_idx, bc):
    v = verts[face_idx]
    n = np.cross(v[1] - v[0], v[2] - v[0])
    n = n / np.linalg.norm(n)
    if np.dot(n, v.mean(0) - bc) < 0:
        n = -n
    return n, v.mean(0)


def probs(c, verts, faces):
    N = len(faces)
    bc = verts.mean(0)
    normals = np.zeros((N, 3))
    points = np.zeros((N, 3))
    for i, f in enumerate(faces):
        normals[i], points[i] = face_normal(verts, f, bc)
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
NV = len(V)
NF = len(FACES)
# Precompute radial directions from centroid
CEN = V.mean(0)
RAD_DIRS = V - CEN
RAD_DIRS = RAD_DIRS / np.linalg.norm(RAD_DIRS, axis=1, keepdims=True)


def objective(x):
    s = x[:3]
    mags = x[3:]
    vv = V + mags[:, np.newaxis] * RAD_DIRS
    c = 0.15 * vv.mean(0) + 0.85 * s
    p = probs(c, vv, FACES)
    if p is None:
        return 1.0
    return np.sum((p - 1/NF)**2)


def main():
    print(f"Polytope: {NF} faces, {NV} verts, {len(DIRS):,} dirs")
    p0 = probs(CEN, V, FACES)
    print(f"Initial probs: {np.round(p0, 4)}")
    print(f"Unfairness: {max(abs(p0[i] - 1/NF) for i in range(NF)):.4f}")

    # Bounds: ball within polytope, toothpicks -1 to +1
    bounds = [(-1.5, 1.5), (-1.5, 1.5), (-0.5, 2.0)]  # ball x, y, z
    bounds += [(-0.8, 0.8)] * NV  # toothpick magnitudes

    print(f"\nRunning differential_evolution (8 DOF)...")
    result = differential_evolution(
        objective, bounds, seed=42,
        maxiter=200, popsize=20, tol=1e-12,
        mutation=(0.5, 1.5), recombination=0.9,
    )

    s = result.x[:3]
    mags = result.x[3:]
    vv = V + mags[:, np.newaxis] * RAD_DIRS
    c = 0.15 * vv.mean(0) + 0.85 * s
    p = probs(c, vv, FACES)

    print(f"\nResult (obj={result.fun:.2e}):")
    print(f"  Probs: {np.round(p, 4)}")
    uf = max(abs(p[i] - 1/NF) for i in range(NF))
    print(f"  Unfairness: {uf:.4f}")
    print(f"  Toothpick mags: {np.round(mags, 3)}")
    print(f"  Ball: ({s[0]:+.3f}, {s[1]:+.3f}, {s[2]:+.3f})")
    if uf < 0.01:
        print(f"  *** FAIR D5! ***")


if __name__ == "__main__":
    main()
