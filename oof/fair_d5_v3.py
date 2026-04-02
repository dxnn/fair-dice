"""
Fair D5 hard case: scan toothpick magnitude, optimize ball for each.
1D outer scan × 3D inner optimization = finds the sweet spot.
"""
import numpy as np
from scipy.optimize import minimize


def sample_dirs(n, seed=42):
    rng = np.random.default_rng(seed)
    d = rng.standard_normal((n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)

DIRS = sample_dirs(200_000)


def face_normal(verts, face_idx, body_centroid):
    v = verts[face_idx]
    n = np.cross(v[1] - v[0], v[2] - v[0])
    n = n / np.linalg.norm(n)
    if np.dot(n, v.mean(0) - body_centroid) < 0:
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
    counts = np.bincount(np.argmax(h, axis=1), minlength=N)
    return counts.astype(float) / len(DIRS)


def radial_displace(verts, vi, mag):
    """Push vertex vi outward from centroid by mag."""
    out = verts.copy()
    c = verts.mean(0)
    d = verts[vi] - c
    d = d / max(np.linalg.norm(d), 1e-10)
    out[vi] = verts[vi] + mag * d
    return out


def make_random_pyramid(seed=7):
    rng = np.random.default_rng(seed)
    base = np.array([
        [0.8 + rng.normal(0, 0.3), -0.5 + rng.normal(0, 0.3), 0],
        [1.0 + rng.normal(0, 0.3),  0.8 + rng.normal(0, 0.3), 0],
        [-0.6 + rng.normal(0, 0.3), 0.9 + rng.normal(0, 0.3), 0],
        [-0.8 + rng.normal(0, 0.3), -0.6 + rng.normal(0, 0.3), 0],
    ])
    apex = np.array([rng.normal(0, 0.3), rng.normal(0, 0.3), 1.3 + rng.normal(0, 0.3)])
    verts = np.vstack([base, apex])
    faces = [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    return verts, faces


def optimize_ball(verts, faces, lam=0.85):
    """Optimize ball position for fixed shape. Returns best unfairness and probs."""
    N = len(faces)
    cen = verts.mean(0)

    def obj(s):
        c = (1 - lam) * cen + lam * s
        p = probs(c, verts, faces)
        return np.sum((p - 1/N)**2) if p is not None else 1e3

    r = minimize(obj, cen, method='Nelder-Mead',
                 options={'maxiter': 10000, 'fatol': 1e-14, 'adaptive': True})
    s = r.x
    c = (1 - lam) * cen + lam * s
    p = probs(c, verts, faces)
    if p is None:
        return 1.0, None
    return max(abs(p[i] - 1/N) for i in range(N)), p


def main():
    V, faces = make_random_pyramid(seed=7)
    N = len(faces)
    print(f"Random ugly pyramid: {N} faces, {len(V)} verts")

    uf0, p0 = optimize_ball(V, faces)
    print(f"\nBall only: unfairness = {uf0:.4f}")
    print(f"  Probs: {np.round(p0, 4)}")

    # For each vertex, scan toothpick magnitude and optimize ball
    print(f"\n{'='*60}")
    print(f"Scanning: for each vertex, try toothpick mags -0.5 to +0.5")
    print(f"{'='*60}")

    global_best_uf = uf0
    global_best = None

    for vi in range(len(V)):
        best_uf_vi = 1.0
        best_mag_vi = 0
        best_p_vi = None
        for mag in np.arange(-0.5, 0.51, 0.05):
            vv = radial_displace(V, vi, mag)
            uf, p = optimize_ball(vv, faces)
            if uf < best_uf_vi:
                best_uf_vi = uf
                best_mag_vi = mag
                best_p_vi = p

        marker = " ***" if best_uf_vi < 0.01 else ""
        print(f"  v{vi}: best mag={best_mag_vi:+.2f}, unfairness={best_uf_vi:.4f}{marker}")
        if best_p_vi is not None:
            print(f"       probs={np.round(best_p_vi, 4)}")

        if best_uf_vi < global_best_uf:
            global_best_uf = best_uf_vi
            global_best = (vi, best_mag_vi, best_p_vi)

    print(f"\n{'='*60}")
    if global_best:
        vi, mag, p = global_best
        print(f"BEST: toothpick at v{vi}, mag={mag:+.2f}")
        print(f"  Probs: {np.round(p, 4)}")
        print(f"  Unfairness: {global_best_uf:.4f}")
        print(f"  Ball only was: {uf0:.4f}")
        if global_best_uf < 0.005:
            print(f"  *** FAIR D5 ***")
        else:
            improvement = (1 - global_best_uf / uf0) * 100
            print(f"  Improvement: {improvement:.1f}%")


if __name__ == "__main__":
    main()
