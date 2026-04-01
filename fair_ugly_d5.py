"""
The hard case: take a random ugly 5-faced convex polytope (no symmetry),
then find vertex displacements (toothpicks) + steel ball position that
make it a fair d5.

Strategy:
1. Generate a random 5-faced polytope (square pyramid with randomized vertices)
2. Show it's unfair at its centroid
3. Optimize over (vertex displacements + ball position) to achieve fairness
"""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import ConvexHull

N_DIRS = 1_000_000
RNG_DIRS = np.random.default_rng(seed=42)
DIRS = RNG_DIRS.standard_normal((N_DIRS, 3))
DIRS /= np.linalg.norm(DIRS, axis=1, keepdims=True)


def compute_face_normals_and_points(vertices, faces):
    """Compute outward normals and centroids for each face."""
    normals = []
    points = []
    body_centroid = vertices.mean(axis=0)
    for face in faces:
        verts = vertices[face]
        pt = verts.mean(axis=0)
        e1 = verts[1] - verts[0]
        e2 = verts[2] - verts[0]
        n = np.cross(e1, e2)
        norm = np.linalg.norm(n)
        if norm < 1e-15:
            normals.append(np.array([0, 0, 1]))
            points.append(pt)
            continue
        n = n / norm
        if np.dot(n, pt - body_centroid) < 0:
            n = -n
        normals.append(n)
        points.append(pt)
    return np.array(normals), np.array(points)


def compute_probs(c, vertices, faces):
    """Stability model: rest probabilities from height comparison."""
    normals, fpts = compute_face_normals_and_points(vertices, faces)
    N = len(faces)
    weights = np.array([np.dot(c - fpts[i], normals[i]) for i in range(N)])
    if np.any(weights >= -1e-10):
        return None  # c not safely interior
    nd = DIRS @ normals.T
    valid = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[valid] = np.broadcast_to(weights, nd.shape)[valid] / nd[valid]
    resting = np.argmax(h, axis=1)
    return np.bincount(resting, minlength=N).astype(float) / N_DIRS


def make_ugly_pyramid(rng):
    """
    Make a random ugly 5-faced polytope.
    Start with a square pyramid and randomly perturb all vertices.
    """
    # Random base: 4 points roughly in the xy-plane, not symmetric
    base = np.array([
        [0.8 + rng.normal(0, 0.3), -0.6 + rng.normal(0, 0.3), rng.normal(0, 0.1)],
        [1.2 + rng.normal(0, 0.3),  0.7 + rng.normal(0, 0.3), rng.normal(0, 0.1)],
        [-0.5 + rng.normal(0, 0.3),  1.0 + rng.normal(0, 0.3), rng.normal(0, 0.1)],
        [-0.9 + rng.normal(0, 0.3), -0.4 + rng.normal(0, 0.3), rng.normal(0, 0.1)],
    ])
    # Random apex well above the base
    apex = np.array([rng.normal(0, 0.3), rng.normal(0, 0.3), 1.5 + rng.normal(0, 0.3)])
    vertices = np.vstack([base, apex])

    # Compute convex hull to get the actual faces
    hull = ConvexHull(vertices)

    # Remap faces
    faces = [list(simplex) for simplex in hull.simplices]
    return vertices, faces


def objective(params, verts_orig, faces, lam=0.8):
    """
    Minimize unfairness.
    params = [ball_center(3), vertex_displacements(n_verts * 3)]
    """
    N = len(faces)
    nv = len(verts_orig)
    s = params[:3]
    deltas = params[3:].reshape(nv, 3)
    verts = verts_orig + deltas
    centroid = verts.mean(axis=0)
    c = (1 - lam) * centroid + lam * s
    probs = compute_probs(c, verts, faces)
    if probs is None:
        return 1e3
    return np.sum((probs - 1.0 / N) ** 2)


def main():
    rng = np.random.default_rng(seed=77)

    print("=" * 60)
    print("  HARD CASE: Fair D5 from an ugly random polytope")
    print("=" * 60)

    # Generate ugly polytope
    vertices, faces = make_ugly_pyramid(rng)
    N = len(faces)
    V = len(vertices)
    print(f"\nGenerated polytope: {N} faces, {V} vertices")
    print(f"Vertices:")
    for i, v in enumerate(vertices):
        print(f"  v{i}: ({v[0]:+.3f}, {v[1]:+.3f}, {v[2]:+.3f})")
    print(f"Faces: {faces}")

    # Check initial fairness at centroid
    centroid = vertices.mean(axis=0)
    p0 = compute_probs(centroid, vertices, faces)
    print(f"\nInitial probabilities at centroid:")
    for i in range(N):
        print(f"  Face {i}: {p0[i]:.4f}  (target: {1/N:.4f}, dev: {p0[i]-1/N:+.4f})")
    print(f"  Max |p_i - 1/{N}|: {max(abs(p0[i] - 1/N) for i in range(N)):.4f}")

    # Optimize: ball position + vertex displacements
    print(f"\nOptimizing over ball position (3 DOF) + vertex displacements ({3*V} DOF)...")
    x0 = np.zeros(3 + V * 3)
    x0[:3] = centroid

    # Run Nelder-Mead (derivative-free, handles the Monte Carlo noise)
    result = minimize(
        objective, x0, args=(vertices, faces, 0.85),
        method='Nelder-Mead',
        options={'maxiter': 100000, 'xatol': 1e-7, 'fatol': 1e-14, 'adaptive': True}
    )

    # Extract solution
    s_opt = result.x[:3]
    deltas = result.x[3:].reshape(V, 3)
    verts_opt = vertices + deltas
    lam = 0.85
    c_opt = (1 - lam) * verts_opt.mean(axis=0) + lam * s_opt
    p_opt = compute_probs(c_opt, verts_opt, faces)

    print(f"\n{'='*60}")
    print(f"  RESULT")
    print(f"{'='*60}")
    print(f"  Optimizer converged: {result.success}")
    print(f"  Objective (sum sq dev): {result.fun:.2e}")
    print(f"\n  Original vertices → Displaced vertices:")
    for i in range(V):
        d = np.linalg.norm(deltas[i])
        print(f"    v{i}: ({vertices[i][0]:+.3f},{vertices[i][1]:+.3f},{vertices[i][2]:+.3f})"
              f" → ({verts_opt[i][0]:+.3f},{verts_opt[i][1]:+.3f},{verts_opt[i][2]:+.3f})"
              f"  |δ|={d:.4f}")
    print(f"\n  Ball center: ({s_opt[0]:+.4f}, {s_opt[1]:+.4f}, {s_opt[2]:+.4f})")
    print(f"  Effective CoM: ({c_opt[0]:+.4f}, {c_opt[1]:+.4f}, {c_opt[2]:+.4f})")

    if p_opt is not None:
        print(f"\n  Final probabilities:")
        for i in range(N):
            print(f"    Face {i}: {p_opt[i]:.6f}  (dev: {p_opt[i]-1/N:+.6f})")
        uf = max(abs(p_opt[i] - 1/N) for i in range(N))
        print(f"\n  Max |p_i - 1/{N}|: {uf:.6f}")
        if uf < 0.005:
            print(f"  *** FAIR D5 ACHIEVED ***")
        elif uf < 0.02:
            print(f"  *** APPROXIMATELY FAIR (within 2%) ***")
        else:
            print(f"  Not fair enough yet.")
    else:
        print(f"\n  CoM ended up outside polytope!")

    # Also try: ball only (no vertex displacement) -- to show it's not enough
    print(f"\n{'='*60}")
    print(f"  COMPARISON: Ball only (no toothpicks)")
    print(f"{'='*60}")
    x0_ball = np.zeros(3 + V * 3)
    x0_ball[:3] = centroid
    # Fix vertex displacements to zero
    def obj_ball_only(params_ball):
        full_params = np.zeros(3 + V * 3)
        full_params[:3] = params_ball
        return objective(full_params, vertices, faces, 0.85)

    result_ball = minimize(
        obj_ball_only, centroid,
        method='Nelder-Mead',
        options={'maxiter': 50000, 'xatol': 1e-7, 'fatol': 1e-14, 'adaptive': True}
    )
    s_ball = result_ball.x
    c_ball = (1 - 0.85) * centroid + 0.85 * s_ball
    p_ball = compute_probs(c_ball, vertices, faces)
    if p_ball is not None:
        print(f"  Best with ball only:")
        for i in range(N):
            print(f"    Face {i}: {p_ball[i]:.6f}  (dev: {p_ball[i]-1/N:+.6f})")
        uf_ball = max(abs(p_ball[i] - 1/N) for i in range(N))
        print(f"  Max |p_i - 1/{N}|: {uf_ball:.6f}")
        print(f"  (Ball alone {'suffices' if uf_ball < 0.005 else 'is NOT enough'})")


if __name__ == "__main__":
    main()
