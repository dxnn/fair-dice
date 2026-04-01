"""
Numerically verify the Jacobian rank for the regular octahedron fair dice problem.

We check that the map (c, v_1, ..., v_6) -> (p_1, ..., p_7) has full rank 7,
confirming generic solvability of the fair dice equations for the octahedron.
"""

import numpy as np


def make_octahedron_vertices():
    """Return the 6 vertices of a regular octahedron."""
    return np.array([
        [1, 0, 0],   # v0
        [-1, 0, 0],  # v1
        [0, 1, 0],   # v2
        [0, -1, 0],  # v3
        [0, 0, 1],   # v4
        [0, 0, -1],  # v5
    ], dtype=float)


# Face definitions: each face is a triple of vertex indices.
# The 8 faces of the octahedron correspond to the 8 octants.
FACE_INDICES = [
    (0, 2, 4),  # Face 0: v0, v2, v4 (+++)
    (0, 2, 5),  # Face 1: v0, v2, v5 (++-)
    (0, 3, 4),  # Face 2: v0, v3, v4 (+-+)
    (0, 3, 5),  # Face 3: v0, v3, v5 (+--)
    (1, 2, 4),  # Face 4: v1, v2, v4 (-++)
    (1, 2, 5),  # Face 5: v1, v2, v5 (-+-)
    (1, 3, 4),  # Face 6: v1, v3, v4 (--+)
    (1, 3, 5),  # Face 7: v1, v3, v5 (---)
]


def compute_face_data(vertices):
    """
    Compute outward normals and a point on each face plane.

    Returns:
        normals: (8, 3) array of unit outward normals
        points: (8, 3) array of a point on each face (centroid of the triangle)
    """
    normals = np.zeros((8, 3))
    points = np.zeros((8, 3))

    for i, (a, b, c) in enumerate(FACE_INDICES):
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        # Face centroid
        centroid = (va + vb + vc) / 3.0
        points[i] = centroid
        # Normal from cross product of two edges
        edge1 = vb - va
        edge2 = vc - va
        n = np.cross(edge1, edge2)
        n = n / np.linalg.norm(n)
        # Ensure outward-pointing: normal should point away from origin
        # For a regular octahedron centered at origin, the centroid of each face
        # points outward, so n . centroid > 0
        if np.dot(n, centroid) < 0:
            n = -n
        normals[i] = n

    return normals, points


def compute_probabilities(c, vertices, directions):
    """
    Compute rest probabilities for each face given center of mass c and vertices.

    For each gravity direction d, the resting face maximizes
        h_i(c, d) = w_i(c) / (n_i . d)
    among faces with n_i . d > 0, where w_i(c) = (c - q_i) . n_i.

    Args:
        c: (3,) center of mass
        vertices: (6, 3) vertex positions
        directions: (N, 3) unit direction vectors on S^2

    Returns:
        probs: (8,) array of rest probabilities
    """
    normals, face_points = compute_face_data(vertices)
    N = 8

    # Compute power weights: w_i = (c - q_i) . n_i for each face
    # For interior c, these are negative (distance from c to face plane)
    weights = np.array([np.dot(c - face_points[i], normals[i]) for i in range(N)])

    # For each direction d, compute n_i . d for all faces
    # directions: (M, 3), normals: (8, 3)
    # nd: (M, 8)
    nd = directions @ normals.T

    # h_i = w_i / (n_i . d), only valid where n_i . d > 0
    # We want to find argmax_i h_i for each direction
    # Note: w_i < 0 for interior c, nd > 0 for visible faces
    # So h_i < 0. We want the maximum (least negative).

    # Mask out faces where n_i . d <= 0
    valid = nd > 1e-12  # (M, 8)

    # Compute h_i = w_i / (n_i . d) where valid, -inf elsewhere
    h = np.full_like(nd, -np.inf)
    h[valid] = weights[np.newaxis, :].repeat(nd.shape[0], axis=0)[valid] / nd[valid]

    # Find resting face for each direction
    resting = np.argmax(h, axis=1)  # (M,)

    # Count
    counts = np.bincount(resting, minlength=N).astype(float)
    probs = counts / directions.shape[0]

    return probs


def sample_sphere(n, rng):
    """Sample n points uniformly on S^2."""
    z = rng.standard_normal((n, 3))
    norms = np.linalg.norm(z, axis=1, keepdims=True)
    return z / norms


def compute_jacobian(c, vertices, directions, eps=1e-5):
    """
    Compute the 7x21 Jacobian of (p_1, ..., p_7) with respect to
    (c_1, c_2, c_3, v_1x, v_1y, v_1z, ..., v_6x, v_6y, v_6z)
    via central finite differences.

    We use N-1 = 7 probabilities (drop p_8 since they sum to 1).

    Returns:
        J: (7, 21) Jacobian matrix
    """
    p0 = compute_probabilities(c, vertices, directions)[:7]

    J = np.zeros((7, 21))

    # Perturb center of mass (3 parameters)
    for j in range(3):
        c_plus = c.copy()
        c_minus = c.copy()
        c_plus[j] += eps
        c_minus[j] -= eps
        p_plus = compute_probabilities(c_plus, vertices, directions)[:7]
        p_minus = compute_probabilities(c_minus, vertices, directions)[:7]
        J[:, j] = (p_plus - p_minus) / (2 * eps)

    # Perturb vertex positions (6 vertices x 3 coordinates = 18 parameters)
    for v_idx in range(6):
        for coord in range(3):
            col = 3 + v_idx * 3 + coord
            verts_plus = vertices.copy()
            verts_minus = vertices.copy()
            verts_plus[v_idx, coord] += eps
            verts_minus[v_idx, coord] -= eps
            p_plus = compute_probabilities(c, verts_plus, directions)[:7]
            p_minus = compute_probabilities(c, verts_minus, directions)[:7]
            J[:, col] = (p_plus - p_minus) / (2 * eps)

    return J


def main():
    rng = np.random.default_rng(seed=42)

    n_samples = 200_000
    print(f"Sampling {n_samples:,} directions on S^2...")
    directions = sample_sphere(n_samples, rng)

    vertices = make_octahedron_vertices()
    c = np.array([0.0, 0.0, 0.0])  # centroid

    # Verify symmetry: all probabilities should be 1/8
    p0 = compute_probabilities(c, vertices, directions)
    print("\n=== Baseline probabilities at c = (0,0,0) ===")
    for i in range(8):
        print(f"  Face {i}: p = {p0[i]:.6f}  (expected {1/8:.6f})")
    print(f"  Sum: {p0.sum():.6f}")
    print(f"  Max deviation from 1/8: {np.max(np.abs(p0 - 1/8)):.6f}")

    # Perturb c slightly off-center so we're at a generic point
    # (at the centroid, symmetry may cause degeneracies in the Jacobian)
    c_generic = np.array([0.01, -0.02, 0.015])

    # Also perturb vertex positions slightly for genericity
    vertex_perturbation = rng.standard_normal(vertices.shape) * 0.02
    vertices_generic = vertices + vertex_perturbation

    print(f"\n=== Computing Jacobian at generic point ===")
    print(f"  c = {c_generic}")
    print(f"  Vertex perturbation scale: 0.02")

    p_generic = compute_probabilities(c_generic, vertices_generic, directions)
    print(f"\n  Probabilities at generic point:")
    for i in range(8):
        print(f"    Face {i}: p = {p_generic[i]:.6f}")
    print(f"    Sum: {p_generic.sum():.6f}")

    # Compute Jacobian
    print(f"\n  Computing 7x21 Jacobian via central finite differences (eps=1e-5)...")
    J = compute_jacobian(c_generic, vertices_generic, directions, eps=1e-5)

    # SVD
    U, sigma, Vt = np.linalg.svd(J)

    print(f"\n=== Singular values of 7x21 Jacobian ===")
    for i, s in enumerate(sigma):
        print(f"  sigma_{i+1} = {s:.8e}")

    rank_threshold = 1e-8
    rank = np.sum(sigma > rank_threshold)
    print(f"\n  Rank (threshold {rank_threshold}): {rank}")
    print(f"  Expected rank: 7 (= N-1 for N=8 faces)")
    if rank == 7:
        print(f"  CONFIRMED: Full rank 7 -- system is generically solvable!")
    else:
        print(f"  WARNING: Rank is {rank}, not 7")

    cond = sigma[0] / sigma[-1] if sigma[-1] > 0 else np.inf
    print(f"  Condition number: {cond:.2e}")

    # Check center-of-mass submatrix (7x3)
    J_com = J[:, :3]
    _, sigma_com, _ = np.linalg.svd(J_com)

    print(f"\n=== Singular values of center-of-mass submatrix (7x3) ===")
    for i, s in enumerate(sigma_com):
        print(f"  sigma_{i+1} = {s:.8e}")

    rank_com = np.sum(sigma_com > rank_threshold)
    print(f"\n  Rank: {rank_com}")
    print(f"  Expected: 3")

    # Check vertex-displacement submatrix (7x18)
    J_vert = J[:, 3:]
    _, sigma_vert, _ = np.linalg.svd(J_vert)

    print(f"\n=== Singular values of vertex-displacement submatrix (7x18) ===")
    for i, s in enumerate(sigma_vert):
        print(f"  sigma_{i+1} = {s:.8e}")

    rank_vert = np.sum(sigma_vert > rank_threshold)
    print(f"\n  Rank: {rank_vert}")

    # Check: project out center-of-mass directions, see if vertex part adds rank
    # Project J_vert onto the orthogonal complement of the column space of J_com
    Q_com, _ = np.linalg.qr(J_com, mode='reduced')  # (7, 3) orthonormal basis for col(J_com)
    # Project J_vert columns onto orthogonal complement
    J_vert_proj = J_vert - Q_com @ (Q_com.T @ J_vert)
    _, sigma_proj, _ = np.linalg.svd(J_vert_proj)

    print(f"\n=== Vertex contribution after projecting out center-of-mass directions ===")
    print(f"  Singular values of projected vertex Jacobian:")
    for i, s in enumerate(sigma_proj):
        print(f"    sigma_{i+1} = {s:.8e}")

    rank_proj = np.sum(sigma_proj > rank_threshold)
    print(f"\n  Additional rank from vertex perturbations: {rank_proj}")
    print(f"  Total rank: {rank_com} (from c) + {rank_proj} (from vertices) = {rank_com + rank_proj}")
    print(f"  Expected: 3 + 4 = 7")

    # Also verify at the exact centroid (symmetric point)
    print(f"\n\n{'='*60}")
    print(f"=== Verification at symmetric point c = (0,0,0) ===")
    print(f"{'='*60}")

    J_sym = compute_jacobian(np.zeros(3), vertices, directions, eps=1e-5)
    _, sigma_sym, _ = np.linalg.svd(J_sym)

    print(f"\n  Singular values of 7x21 Jacobian at symmetric point:")
    for i, s in enumerate(sigma_sym):
        print(f"    sigma_{i+1} = {s:.8e}")

    rank_sym = np.sum(sigma_sym > rank_threshold)
    print(f"\n  Rank at symmetric point: {rank_sym}")
    print(f"  (May be lower due to symmetry -- this is expected)")


if __name__ == "__main__":
    main()
