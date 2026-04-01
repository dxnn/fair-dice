"""
Fair D5: take a random square pyramid (5 faces), make it fair.
Manual face definitions (no ConvexHull triangulation).
Radial toothpicks (1 DOF per vertex) + ball position (3 DOF) = 8 params.
"""
import numpy as np
from scipy.optimize import minimize


def sample_dirs(n, seed=42):
    rng = np.random.default_rng(seed)
    d = rng.standard_normal((n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def face_normal(verts, face_idx, body_centroid):
    """Outward normal for a face (works for triangles and quads)."""
    v = verts[face_idx]
    n = np.cross(v[1] - v[0], v[2] - v[0])
    n = n / np.linalg.norm(n)
    if np.dot(n, v.mean(0) - body_centroid) < 0:
        n = -n
    return n, v.mean(0)


def probs(c, verts, faces, dirs):
    """Rest probabilities via height comparison."""
    N = len(faces)
    bc = verts.mean(0)
    normals, points = [], []
    for f in faces:
        n, p = face_normal(verts, f, bc)
        normals.append(n)
        points.append(p)
    normals = np.array(normals)
    points = np.array(points)

    w = np.array([np.dot(c - points[i], normals[i]) for i in range(N)])
    if np.any(w >= -1e-10):
        return None

    nd = dirs @ normals.T
    ok = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[ok] = np.broadcast_to(w, nd.shape)[ok] / nd[ok]
    counts = np.bincount(np.argmax(h, axis=1), minlength=N).astype(float)
    return counts / len(dirs)


def make_random_pyramid(seed=7):
    """Random square pyramid with 5 faces. Base stays in z=0 plane."""
    rng = np.random.default_rng(seed)
    # Random base quad in z=0 (coplanar guaranteed)
    base = np.array([
        [0.8 + rng.normal(0, 0.3), -0.5 + rng.normal(0, 0.3), 0],
        [1.0 + rng.normal(0, 0.3),  0.8 + rng.normal(0, 0.3), 0],
        [-0.6 + rng.normal(0, 0.3), 0.9 + rng.normal(0, 0.3), 0],
        [-0.8 + rng.normal(0, 0.3), -0.6 + rng.normal(0, 0.3), 0],
    ])
    # Random apex
    apex = np.array([rng.normal(0, 0.3), rng.normal(0, 0.3), 1.3 + rng.normal(0, 0.3)])
    verts = np.vstack([base, apex])  # indices 0-3 = base, 4 = apex

    # 5 faces (manual, no triangulation)
    faces = [
        [0, 1, 2, 3],  # base quad
        [0, 1, 4],      # side triangles
        [1, 2, 4],
        [2, 3, 4],
        [3, 0, 4],
    ]
    return verts, faces


def radial_displace(verts, magnitudes):
    """Push each vertex outward from centroid by given magnitude."""
    c = verts.mean(0)
    dirs = verts - c
    norms = np.linalg.norm(dirs, axis=1, keepdims=True)
    norms = np.maximum(norms, 1e-10)
    return verts + (magnitudes[:, np.newaxis] * dirs / norms)


def main():
    n_dirs = 200_000
    dirs = sample_dirs(n_dirs)

    V, faces = make_random_pyramid(seed=7)
    N = len(faces)
    nv = len(V)
    print(f"Polytope: {N} faces, {nv} verts, {n_dirs:,} dirs")

    cen = V.mean(0)
    p0 = probs(cen, V, faces, dirs)
    print(f"Initial probs: {np.round(p0, 4)}")
    print(f"Unfairness: {max(abs(p0[i] - 1/N) for i in range(N)):.4f}")

    lam = 0.85

    # --- Ball only (3 DOF for 4 constraints — overdetermined) ---
    def obj_ball(x):
        c = (1 - lam) * cen + lam * x
        p = probs(c, V, faces, dirs)
        return np.sum((p - 1/N)**2) if p is not None else 1e3

    print(f"\n--- Ball only (3 DOF, {N-1} constraints) ---")
    r1 = minimize(obj_ball, cen, method='Nelder-Mead',
                  options={'maxiter': 15000, 'fatol': 1e-14, 'adaptive': True})
    c1 = (1 - lam) * cen + lam * r1.x
    p1 = probs(c1, V, faces, dirs)
    uf1 = max(abs(p1[i] - 1/N) for i in range(N))
    print(f"Probs: {np.round(p1, 4)}")
    print(f"Unfairness: {uf1:.4f}")

    # --- Ball + ONE toothpick (4 DOF for 4 constraints — square!) ---
    # Try each vertex as the toothpick site, pick the best
    print(f"\n--- Ball + one toothpick (4 DOF, {N-1} constraints) ---")
    best_uf = 1.0
    best_vi = -1
    for vi in range(nv):
        def obj_one(x, _vi=vi):
            s = x[:3]
            mag = x[3]
            mags = np.zeros(nv)
            mags[_vi] = mag
            vv = radial_displace(V, mags)
            c = (1 - lam) * vv.mean(0) + lam * s
            p = probs(c, vv, faces, dirs)
            return np.sum((p - 1/N)**2) if p is not None else 1e3

        x0 = np.zeros(4)
        x0[:3] = cen
        r = minimize(obj_one, x0, method='Nelder-Mead',
                     options={'maxiter': 15000, 'fatol': 1e-14, 'adaptive': True})
        s = r.x[:3]
        mag = r.x[3]
        mags = np.zeros(nv)
        mags[vi] = mag
        vv = radial_displace(V, mags)
        c = (1 - lam) * vv.mean(0) + lam * s
        p = probs(c, vv, faces, dirs)
        if p is not None:
            uf = max(abs(p[i] - 1/N) for i in range(N))
            status = " ***" if uf < 0.005 else ""
            print(f"  Toothpick at v{vi}: mag={mag:+.4f}, unfairness={uf:.4f}{status}")
            if uf < best_uf:
                best_uf = uf
                best_vi = vi
                best_p = p
                best_mag = mag

    print(f"\nBest: toothpick at v{best_vi} (mag={best_mag:+.4f})")
    print(f"  Probs: {np.round(best_p, 4)}")
    print(f"  Ball only: {uf1:.4f}  vs  Ball+1pick: {best_uf:.4f}")
    if best_uf < 0.005:
        print("  *** FAIR D5 ACHIEVED ***")


if __name__ == "__main__":
    main()
