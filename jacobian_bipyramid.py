"""
Test Jacobian rank for a triangular bipyramid (N=6, V=5, E=9).
Not centrally symmetric -- does the rank deficiency persist?
"""
import numpy as np

FACE_INDICES = [
    (0, 1, 3),  # top-front-left
    (1, 2, 3),  # top-front-right
    (0, 2, 3),  # top-back
    (0, 1, 4),  # bot-front-left
    (1, 2, 4),  # bot-front-right
    (0, 2, 4),  # bot-back
]

def make_bipyramid_vertices():
    """Triangular bipyramid: equilateral triangle in xy-plane + top/bottom apex."""
    return np.array([
        [1.0, 0.0, 0.0],
        [-0.5, np.sqrt(3)/2, 0.0],
        [-0.5, -np.sqrt(3)/2, 0.0],
        [0.0, 0.0, 1.2],   # top apex
        [0.0, 0.0, -1.2],  # bottom apex
    ], dtype=float)

def compute_face_data(vertices):
    normals = np.zeros((6, 3))
    points = np.zeros((6, 3))
    centroid = vertices.mean(axis=0)
    for i, (a, b, c) in enumerate(FACE_INDICES):
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        points[i] = (va + vb + vc) / 3.0
        n = np.cross(vb - va, vc - va)
        n = n / np.linalg.norm(n)
        if np.dot(n, points[i] - centroid) < 0:
            n = -n
        normals[i] = n
    return normals, points

def compute_probabilities(c, vertices, directions):
    normals, face_points = compute_face_data(vertices)
    N = 6
    weights = np.array([np.dot(c - face_points[i], normals[i]) for i in range(N)])
    nd = directions @ normals.T
    valid = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[valid] = weights[np.newaxis, :].repeat(nd.shape[0], axis=0)[valid] / nd[valid]
    resting = np.argmax(h, axis=1)
    counts = np.bincount(resting, minlength=N).astype(float)
    return counts / directions.shape[0]

def sample_sphere(n, rng):
    z = rng.standard_normal((n, 3))
    return z / np.linalg.norm(z, axis=1, keepdims=True)

def compute_jacobian(c, vertices, directions, eps=1e-5):
    N_faces = 6
    N_verts = 5
    p0 = compute_probabilities(c, vertices, directions)[:N_faces-1]
    J = np.zeros((N_faces-1, 3 + N_verts*3))
    for j in range(3):
        c_p, c_m = c.copy(), c.copy()
        c_p[j] += eps; c_m[j] -= eps
        J[:, j] = (compute_probabilities(c_p, vertices, directions)[:N_faces-1]
                    - compute_probabilities(c_m, vertices, directions)[:N_faces-1]) / (2*eps)
    for vi in range(N_verts):
        for coord in range(3):
            col = 3 + vi*3 + coord
            vp, vm = vertices.copy(), vertices.copy()
            vp[vi, coord] += eps; vm[vi, coord] -= eps
            J[:, col] = (compute_probabilities(c, vp, directions)[:N_faces-1]
                         - compute_probabilities(c, vm, directions)[:N_faces-1]) / (2*eps)
    return J

def main():
    rng = np.random.default_rng(seed=42)
    directions = sample_sphere(500_000, rng)
    vertices = make_bipyramid_vertices()

    # Generic point
    c = np.array([0.01, -0.015, 0.02])
    verts_g = vertices + rng.standard_normal(vertices.shape) * 0.02

    p = compute_probabilities(c, verts_g, directions)
    print("=== Triangular Bipyramid (N=6, V=5) ===")
    print(f"Probabilities: {np.round(p, 5)}")
    print(f"Sum: {p.sum():.6f}")

    J = compute_jacobian(c, verts_g, directions, eps=1e-5)
    U, sigma, Vt = np.linalg.svd(J)
    print(f"\nSingular values of {J.shape[0]}x{J.shape[1]} Jacobian:")
    for i, s in enumerate(sigma):
        print(f"  sigma_{i+1} = {s:.8e}")
    rank = np.sum(sigma > 1e-6)
    print(f"\nRank: {rank}  (need {J.shape[0]} = N-1 for full rank)")

    # COM submatrix
    J_com = J[:, :3]
    _, s_com, _ = np.linalg.svd(J_com)
    print(f"\nCOM submatrix rank: {np.sum(s_com > 1e-6)}")

    # Vertex contribution beyond COM
    Q, _ = np.linalg.qr(J_com, mode='reduced')
    J_vert_proj = J[:, 3:] - Q @ (Q.T @ J[:, 3:])
    _, s_proj, _ = np.linalg.svd(J_vert_proj)
    rank_proj = np.sum(s_proj > 1e-6)
    print(f"Additional rank from vertices: {rank_proj}")
    print(f"Total: 3 + {rank_proj} = {3 + rank_proj}")

if __name__ == "__main__":
    main()
