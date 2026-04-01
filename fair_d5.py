"""
Find a fair 5-sided die: a square pyramid with the right aspect ratio
so that all 5 faces have rest probability 1/5.

By C4v symmetry, the 4 side faces are automatically equal.
We just need p_base = 1/5, which gives p_side = 1/5 each.

Two parameters to tune:
  h = pyramid height (base side = 1)
  z_c = center of mass height above base
"""
import numpy as np

N_DIRS = 2_000_000
RNG = np.random.default_rng(seed=42)
DIRS = RNG.standard_normal((N_DIRS, 3))
DIRS /= np.linalg.norm(DIRS, axis=1, keepdims=True)


def square_pyramid(h):
    """Regular square pyramid: unit square base at z=0, apex at (0,0,h)."""
    s = 0.5  # half-side
    vertices = np.array([
        [-s, -s, 0],
        [ s, -s, 0],
        [ s,  s, 0],
        [-s,  s, 0],
        [ 0,  0, h],
    ])
    # 5 faces: 4 triangular sides + 1 square base
    # Base: vertices 0,1,2,3 (square, outward normal = (0,0,-1))
    # Side 0: vertices 0,1,4 (front)
    # Side 1: vertices 1,2,4 (right)
    # Side 2: vertices 2,3,4 (back)
    # Side 3: vertices 3,0,4 (left)
    faces = [
        [0, 1, 2, 3],  # base (quad)
        [0, 1, 4],     # side 0
        [1, 2, 4],     # side 1
        [2, 3, 4],     # side 2
        [3, 0, 4],     # side 3
    ]
    return vertices, faces


def compute_face_data(vertices, faces):
    """Compute outward normals and supporting plane points for each face."""
    normals = []
    points = []
    centroid = vertices.mean(axis=0)
    for face in faces:
        verts = vertices[face]
        pt = verts.mean(axis=0)
        # Normal from first two edges
        e1 = verts[1] - verts[0]
        e2 = verts[2] - verts[0]
        n = np.cross(e1, e2)
        n = n / np.linalg.norm(n)
        if np.dot(n, pt - centroid) < 0:
            n = -n
        normals.append(n)
        points.append(pt)
    return np.array(normals), np.array(points)


def compute_probs(c, vertices, faces):
    """Compute rest probabilities using the height-comparison stability model."""
    normals, fpts = compute_face_data(vertices, faces)
    N = len(faces)
    weights = np.array([np.dot(c - fpts[i], normals[i]) for i in range(N)])

    nd = DIRS @ normals.T  # (M, N)
    valid = nd > 1e-12
    h = np.full_like(nd, -np.inf)
    h[valid] = np.broadcast_to(weights, nd.shape)[valid] / nd[valid]
    resting = np.argmax(h, axis=1)
    return np.bincount(resting, minlength=N).astype(float) / N_DIRS


def main():
    print("=== Finding a Fair D5 (Square Pyramid) ===\n")
    print(f"Using {N_DIRS:,} directions on S²\n")

    # Scan over heights to find where p_base = 1/5
    print("Scanning pyramid height h (base side = 1):")
    print(f"{'h':>8s}  {'p_base':>8s}  {'p_side':>8s}  {'fair?':>6s}")
    print("-" * 40)

    heights = np.arange(0.3, 3.01, 0.1)
    p_bases = []
    for h in heights:
        verts, faces = square_pyramid(h)
        # Center of mass at centroid: for pyramid, z_c = h/4
        # (centroid of pyramid = 1/4 of height from base)
        # But actually with non-uniform density (steel ball), z_c is free.
        # First, let's see what happens at the geometric centroid.
        centroid = np.array([0, 0, h/4])  # pyramid centroid
        p = compute_probs(centroid, verts, faces)
        p_bases.append(p[0])
        fair = "<<" if abs(p[0] - 0.2) < 0.01 else ""
        print(f"{h:8.2f}  {p[0]:8.4f}  {p[1]:8.4f}  {fair:>6s}")

    # Find the crossing point (p_base = 0.2) by interpolation
    p_bases = np.array(p_bases)
    # Find where p_base crosses 0.2
    for i in range(len(p_bases) - 1):
        if (p_bases[i] - 0.2) * (p_bases[i+1] - 0.2) <= 0:
            # Linear interpolation
            t = (0.2 - p_bases[i]) / (p_bases[i+1] - p_bases[i])
            h_fair = heights[i] + t * (heights[i+1] - heights[i])
            print(f"\n*** Crossing at h ≈ {h_fair:.4f} ***")

    # Now refine with bisection
    print("\nRefining with bisection...")
    h_lo, h_hi = 0.3, 3.0

    # Verify bracket
    def p_base_at(h, z_c=None):
        verts, faces = square_pyramid(h)
        if z_c is None:
            z_c = h / 4
        c = np.array([0, 0, z_c])
        return compute_probs(c, verts, faces)[0]

    for _ in range(30):
        h_mid = (h_lo + h_hi) / 2
        pb = p_base_at(h_mid)
        if pb > 0.2:
            h_lo = h_mid
        else:
            h_hi = h_mid

    h_fair = (h_lo + h_hi) / 2
    print(f"  Fair height: h = {h_fair:.6f}")

    # Now also try adjusting the center of mass height
    # (use steel ball to shift CoM up or down from the geometric centroid)
    print(f"\nAt h = {h_fair:.6f}, scanning center-of-mass height z_c:")
    verts, faces = square_pyramid(h_fair)
    print(f"{'z_c':>8s}  {'p_base':>8s}  {'p_side':>8s}  {'max|p-1/5|':>12s}")
    print("-" * 48)

    best_unfairness = 1.0
    best_zc = h_fair / 4
    for z_c in np.linspace(0.05, h_fair * 0.9, 40):
        c = np.array([0, 0, z_c])
        p = compute_probs(c, verts, faces)
        uf = max(abs(p[i] - 0.2) for i in range(5))
        if uf < best_unfairness:
            best_unfairness = uf
            best_zc = z_c
        marker = " <<" if uf < 0.005 else ""
        print(f"{z_c:8.4f}  {p[0]:8.4f}  {p[1]:8.4f}  {uf:12.6f}{marker}")

    print(f"\nBest: z_c = {best_zc:.4f}, max unfairness = {best_unfairness:.6f}")

    # Final result
    print(f"\n{'='*50}")
    print(f"  FAIR D5 CANDIDATE")
    print(f"{'='*50}")
    verts, faces = square_pyramid(h_fair)
    c = np.array([0, 0, best_zc])
    p = compute_probs(c, verts, faces)
    print(f"  Square pyramid: base side = 1, height = {h_fair:.6f}")
    print(f"  Center of mass at z = {best_zc:.6f}")
    print(f"  Face probabilities:")
    labels = ['base', 'side 1', 'side 2', 'side 3', 'side 4']
    for i in range(5):
        diff = p[i] - 0.2
        print(f"    {labels[i]:>8s}: {p[i]:.6f}  (deviation: {diff:+.6f})")
    print(f"  Max |p_i - 1/5|: {max(abs(p[i] - 0.2) for i in range(5)):.6f}")


if __name__ == "__main__":
    main()
