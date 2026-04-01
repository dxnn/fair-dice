"""
Attempt to FIND a fair configuration for random simplicial polytopes.
For a given combinatorial type, optimize vertex positions + sphere center
to minimize unfairness. If the optimizer converges to zero, we have
numerical proof of existence.
"""
import numpy as np
from scipy.optimize import minimize

# Fixed directions for consistent probability evaluation
RNG = np.random.default_rng(seed=42)
N_DIRS = 500_000
DIRS = RNG.standard_normal((N_DIRS, 3))
DIRS /= np.linalg.norm(DIRS, axis=1, keepdims=True)


def compute_face_data(vertices, face_indices):
    N = len(face_indices)
    normals = np.zeros((N, 3))
    points = np.zeros((N, 3))
    centroid = vertices.mean(axis=0)
    for i, (a, b, c) in enumerate(face_indices):
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        points[i] = (va + vb + vc) / 3.0
        n = np.cross(vb - va, vc - va)
        norm = np.linalg.norm(n)
        if norm < 1e-15:
            n = np.array([0, 0, 1])
        else:
            n = n / norm
        if np.dot(n, points[i] - centroid) < 0:
            n = -n
        normals[i] = n
    return normals, points


def compute_probs(c, vertices, face_indices):
    normals, fpts = compute_face_data(vertices, face_indices)
    N = len(face_indices)
    weights = np.array([np.dot(c - fpts[i], normals[i]) for i in range(N)])
    # Check c is inside (all weights negative)
    if np.any(weights >= 0):
        return None  # c is not interior
    nd = DIRS @ normals.T
    valid = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[valid] = np.broadcast_to(weights, nd.shape)[valid] / nd[valid]
    resting = np.argmax(h, axis=1)
    return np.bincount(resting, minlength=N).astype(float) / N_DIRS


def random_simplicial_polytope(n_faces, rng):
    """
    Generate a random simplicial polytope by taking the convex hull of
    random points on a deformed sphere.
    Returns vertices, face_indices.
    """
    from scipy.spatial import ConvexHull
    # Generate random points with varying radii (asymmetric)
    n_pts = max(n_faces, 20)
    pts = rng.standard_normal((n_pts, 3))
    # Give each point a random radius to break symmetry
    radii = 0.5 + rng.random(n_pts) * 1.5  # radii between 0.5 and 2.0
    pts = pts / np.linalg.norm(pts, axis=1, keepdims=True) * radii[:, np.newaxis]
    hull = ConvexHull(pts)
    verts = pts[hull.vertices]
    # Reindex faces
    old_to_new = {old: new for new, old in enumerate(hull.vertices)}
    faces = []
    for simplex in hull.simplices:
        faces.append(tuple(old_to_new[s] for s in simplex))
    return verts, faces


def unfairness(params, vertices_orig, face_indices, n_verts):
    """
    Objective: sum of squared deviations from 1/N.
    params = [sphere_center(3), vertex_displacements(3*n_verts)]
    """
    N = len(face_indices)
    s = params[:3]  # sphere center
    deltas = params[3:].reshape(n_verts, 3)
    vertices = vertices_orig + deltas

    # Center of mass: c = (1-lam)*centroid + lam*s
    # Use lambda = 0.8 (fixed, high density ratio)
    lam = 0.8
    centroid = vertices.mean(axis=0)
    c = (1 - lam) * centroid + lam * s

    probs = compute_probs(c, vertices, face_indices)
    if probs is None:
        return 1e6  # penalty for c outside polytope

    target = 1.0 / N
    return np.sum((probs - target) ** 2)


def solve_one(n_target_faces, trial, rng):
    """Try to find a fair configuration for a random simplicial polytope."""
    verts, faces = random_simplicial_polytope(n_target_faces, rng)
    N = len(faces)
    V = len(verts)

    # Check initial fairness
    centroid = verts.mean(axis=0)
    p0 = compute_probs(centroid, verts, faces)
    if p0 is None:
        return None
    init_unfairness = np.max(np.abs(p0 - 1/N))

    # Initial params: no displacement, sphere at centroid
    x0 = np.zeros(3 + V * 3)
    x0[:3] = centroid  # sphere center at centroid

    result = minimize(
        unfairness, x0, args=(verts, faces, V),
        method='Nelder-Mead',
        options={'maxiter': 50000, 'xatol': 1e-8, 'fatol': 1e-12, 'adaptive': True}
    )

    # Extract solution
    s_opt = result.x[:3]
    deltas_opt = result.x[3:].reshape(V, 3)
    verts_opt = verts + deltas_opt
    lam = 0.8
    c_opt = (1 - lam) * verts_opt.mean(axis=0) + lam * s_opt
    p_opt = compute_probs(c_opt, verts_opt, faces)
    if p_opt is None:
        final_unfairness = float('inf')
    else:
        final_unfairness = np.max(np.abs(p_opt - 1/N))

    max_disp = np.max(np.linalg.norm(deltas_opt, axis=1))
    avg_radius = np.mean(np.linalg.norm(verts, axis=1))

    print(f"\n  Trial {trial}: N={N} faces, V={V} vertices")
    print(f"    Initial max|p_i - 1/N|: {init_unfairness:.6f}")
    print(f"    Final   max|p_i - 1/N|: {final_unfairness:.6f}")
    print(f"    Max vertex displacement: {max_disp:.4f} (avg radius: {avg_radius:.2f})")
    print(f"    Optimizer converged: {result.success}")
    if p_opt is not None:
        print(f"    Final probs: {np.round(p_opt, 4)}")
    return final_unfairness


def main():
    print("=== Solving for fair configurations of random simplicial polytopes ===")
    print(f"    Using {N_DIRS:,} directions, lambda=0.8\n")

    rng = np.random.default_rng(seed=999)

    for target_N in [6, 8, 12, 20]:
        print(f"\n{'='*60}")
        print(f"  Target: ~{target_N} faces")
        print(f"{'='*60}")
        results = []
        for trial in range(3):
            uf = solve_one(target_N, trial, rng)
            if uf is not None:
                results.append(uf)

        if results:
            print(f"\n  Summary for ~{target_N} faces:")
            print(f"    Best unfairness achieved: {min(results):.6f}")
            print(f"    All within 0.01 of fair: {all(r < 0.01 for r in results)}")


if __name__ == "__main__":
    main()
