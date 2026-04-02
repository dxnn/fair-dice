"""
Recheck Jacobian rank with better numerical parameters.
Larger eps (1e-3) and more samples (1M) to avoid discretization artifacts.
"""
import numpy as np

OCTA_FACES = [
    (0, 2, 4), (0, 2, 5), (0, 3, 4), (0, 3, 5),
    (1, 2, 4), (1, 2, 5), (1, 3, 4), (1, 3, 5),
]

BIPYR_FACES = [
    (0, 1, 3), (1, 2, 3), (0, 2, 3),
    (0, 1, 4), (1, 2, 4), (0, 2, 4),
]

def make_octahedron():
    return np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]], dtype=float)

def make_bipyramid():
    return np.array([
        [1.0, 0.0, 0.0], [-0.5, np.sqrt(3)/2, 0.0], [-0.5, -np.sqrt(3)/2, 0.0],
        [0.0, 0.0, 1.2], [0.0, 0.0, -1.2],
    ], dtype=float)

def compute_face_data(vertices, face_indices):
    N = len(face_indices)
    normals = np.zeros((N, 3))
    points = np.zeros((N, 3))
    centroid = vertices.mean(axis=0)
    for i, (a, b, c) in enumerate(face_indices):
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        points[i] = (va + vb + vc) / 3.0
        n = np.cross(vb - va, vc - va)
        n = n / np.linalg.norm(n)
        if np.dot(n, points[i] - centroid) < 0:
            n = -n
        normals[i] = n
    return normals, points

def compute_probs(c, vertices, face_indices, directions):
    normals, fpts = compute_face_data(vertices, face_indices)
    N = len(face_indices)
    weights = np.array([np.dot(c - fpts[i], normals[i]) for i in range(N)])
    nd = directions @ normals.T
    valid = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[valid] = np.broadcast_to(weights, nd.shape)[valid] / nd[valid]
    resting = np.argmax(h, axis=1)
    return np.bincount(resting, minlength=N).astype(float) / len(directions)

def compute_jacobian(c, verts, face_indices, dirs, eps=1e-3):
    N = len(face_indices)
    nv = len(verts)
    p0 = compute_probs(c, verts, face_indices, dirs)[:N-1]
    ncols = 3 + nv * 3
    J = np.zeros((N-1, ncols))
    for j in range(3):
        cp, cm = c.copy(), c.copy()
        cp[j] += eps; cm[j] -= eps
        J[:, j] = (compute_probs(cp, verts, face_indices, dirs)[:N-1]
                    - compute_probs(cm, verts, face_indices, dirs)[:N-1]) / (2*eps)
    for vi in range(nv):
        for coord in range(3):
            col = 3 + vi*3 + coord
            vp, vm = verts.copy(), verts.copy()
            vp[vi, coord] += eps; vm[vi, coord] -= eps
            J[:, col] = (compute_probs(c, vp, face_indices, dirs)[:N-1]
                         - compute_probs(c, vm, face_indices, dirs)[:N-1]) / (2*eps)
    return J

def analyze(name, verts, face_indices, dirs, rng):
    N = len(face_indices)
    nv = len(verts)
    c = rng.standard_normal(3) * 0.03
    vg = verts + rng.standard_normal(verts.shape) * 0.03

    print(f"\n{'='*60}")
    print(f"  {name}: N={N}, V={nv}")
    print(f"{'='*60}")

    p = compute_probs(c, vg, face_indices, dirs)
    print(f"Probs: {np.round(p, 4)}")

    J = compute_jacobian(c, vg, face_indices, dirs, eps=1e-3)
    _, sigma, _ = np.linalg.svd(J)
    print(f"\nSingular values of {J.shape[0]}x{J.shape[1]} Jacobian:")
    for i, s in enumerate(sigma):
        marker = " <<<" if s < 1e-4 else ""
        print(f"  sigma_{i+1} = {s:.6e}{marker}")
    rank = np.sum(sigma > 1e-4)
    print(f"\nRank: {rank}  (need {N-1})")
    if rank == N - 1:
        print("FULL RANK -- generically solvable")
    else:
        print(f"RANK DEFICIENT by {N-1-rank}")

    # Decompose: COM vs vertex contribution
    J_com = J[:, :3]
    Q, _ = np.linalg.qr(J_com, mode='reduced')
    J_vp = J[:, 3:] - Q @ (Q.T @ J[:, 3:])
    _, s_vp, _ = np.linalg.svd(J_vp)
    rank_vp = np.sum(s_vp > 1e-4)
    print(f"COM rank: 3, vertex adds: {rank_vp}, total: {3 + rank_vp}")

def main():
    rng = np.random.default_rng(seed=123)
    print("Sampling 1,000,000 directions...")
    dirs = rng.standard_normal((1_000_000, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)

    analyze("Octahedron", make_octahedron(), OCTA_FACES, dirs, rng)
    analyze("Triangular Bipyramid", make_bipyramid(), BIPYR_FACES, dirs, rng)

if __name__ == "__main__":
    main()
