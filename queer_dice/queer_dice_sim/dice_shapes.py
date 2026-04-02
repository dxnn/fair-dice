"""
Dice Shapes Module
Represents dice as convex hulls with optional non-homogeneous density.
Where math meets chaos, and geometry is destiny.
"""

import numpy as np
from scipy.spatial import ConvexHull, geometric_slerp
from typing import Optional, Tuple, List


class DiceShape:
    """
    Represents a die as a convex polyhedron.
    This is what happens when you let topology dictate fairness.
    """

    def __init__(
        self,
        vertices: np.ndarray,
        face_weights: Optional[np.ndarray] = None,
        name: str = "unnamed_die"
    ):
        """
        Initialize a dice shape.

        Args:
            vertices: (N, 3) array of vertex coordinates
            face_weights: (M,) array of weights per face, or None for uniform
            name: Name for this magnificent geometric object
        """
        self.vertices = np.array(vertices, dtype=float)
        self.name = name

        # Compute convex hull (the hard part of geometry)
        try:
            self.hull = ConvexHull(self.vertices)
        except Exception as e:
            raise ValueError(f"Could not construct convex hull: {e}")

        self.faces = self.hull.simplices  # (M, 3) array of vertex indices
        self.face_normals = self.hull.equations[:, :3]  # Already normalized by scipy

        # Compute face areas
        self.face_areas = self._compute_face_areas()

        # Initialize face weights (default: uniform)
        if face_weights is None:
            self.face_weights = np.ones(len(self.faces))
        else:
            self.face_weights = np.array(face_weights, dtype=float)
            assert len(self.face_weights) == len(self.faces), \
                f"Expected {len(self.faces)} face weights, got {len(self.face_weights)}"

        # Compute center of mass
        self.center_of_mass = self._compute_center_of_mass()

        # Some basic stats
        self.num_vertices = len(self.vertices)
        self.num_faces = len(self.faces)

    def _compute_face_areas(self) -> np.ndarray:
        """
        Compute area of each triangular face.
        Uses the cross product method (tried and true since 1957).
        """
        areas = np.zeros(len(self.faces))
        for i, face in enumerate(self.faces):
            v0 = self.vertices[face[0]]
            v1 = self.vertices[face[1]]
            v2 = self.vertices[face[2]]

            # Area = 0.5 * ||(v1-v0) x (v2-v0)||
            edge1 = v1 - v0
            edge2 = v2 - v0
            cross = np.cross(edge1, edge2)
            areas[i] = 0.5 * np.linalg.norm(cross)

        return areas

    def _compute_center_of_mass(self) -> np.ndarray:
        """
        Compute center of mass assuming uniform density.
        Very boring, but mathematically sound.
        """
        return np.mean(self.vertices, axis=0)

    def get_face_normal(self, face_idx: int) -> np.ndarray:
        """Get outward normal for a face."""
        return self.face_normals[face_idx]

    def get_face_center(self, face_idx: int) -> np.ndarray:
        """Get center of a triangular face."""
        face = self.faces[face_idx]
        return np.mean(self.vertices[face], axis=0)

    def translate(self, offset: np.ndarray) -> 'DiceShape':
        """Translate the die. Boring but useful."""
        new_vertices = self.vertices + offset
        return DiceShape(new_vertices, face_weights=self.face_weights, name=self.name)

    def scale(self, factor: float) -> 'DiceShape':
        """Scale the die uniformly."""
        new_vertices = self.vertices * factor
        return DiceShape(new_vertices, face_weights=self.face_weights, name=self.name)

    def rotate(self, rotation_matrix: np.ndarray) -> 'DiceShape':
        """Apply rotation matrix to vertices."""
        new_vertices = (rotation_matrix @ self.vertices.T).T
        return DiceShape(new_vertices, face_weights=self.face_weights, name=self.name)

    def __repr__(self) -> str:
        return (f"DiceShape({self.name}, vertices={self.num_vertices}, "
                f"faces={self.num_faces})")


def create_cube() -> DiceShape:
    """
    Create a cube (d6).
    The baseline for fairness. Everything is measured against the cube.
    """
    vertices = np.array([
        [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],  # bottom
        [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],      # top
    ], dtype=float)
    return DiceShape(vertices, name="cube")


def create_tetrahedron() -> DiceShape:
    """
    Create a regular tetrahedron (d4).
    The simplest 3D shape that isn't a triangle.
    """
    a = 1.0 / np.sqrt(3)
    vertices = np.array([
        [a, a, a],
        [a, -a, -a],
        [-a, a, -a],
        [-a, -a, a],
    ], dtype=float)
    return DiceShape(vertices, name="tetrahedron")


def create_octahedron() -> DiceShape:
    """
    Create a regular octahedron (d8).
    Like two square pyramids fighting over the same base.
    """
    vertices = np.array([
        [1, 0, 0], [-1, 0, 0],  # x-axis
        [0, 1, 0], [0, -1, 0],  # y-axis
        [0, 0, 1], [0, 0, -1],  # z-axis
    ], dtype=float)
    return DiceShape(vertices, name="octahedron")


def create_pentagonal_dipyramid() -> DiceShape:
    """
    Create a pentagonal dipyramid (approximately d10-ish).
    Two pentagonal pyramids fused at their bases.
    Not a Platonic solid, but who cares - neither are we.
    """
    # Regular pentagon in xy-plane
    angles = np.linspace(0, 2*np.pi, 6)[:-1]  # 5 points
    pentagon_radius = 1.0

    vertices = []
    for angle in angles:
        x = pentagon_radius * np.cos(angle)
        y = pentagon_radius * np.sin(angle)
        vertices.append([x, y, 0])

    # Add top and bottom apexes
    vertices.append([0, 0, 1.5])  # top
    vertices.append([0, 0, -1.5])  # bottom

    return DiceShape(np.array(vertices), name="pentagonal_dipyramid")


def create_icosahedron() -> DiceShape:
    """
    Create a regular icosahedron (d20).
    The mathematician's favorite die. 20 faces, infinite possibilities.
    """
    # Golden ratio
    phi = (1 + np.sqrt(5)) / 2

    vertices = np.array([
        [-1,  phi, 0],
        [1,  phi, 0],
        [-1, -phi, 0],
        [1, -phi, 0],

        [0, -1,  phi],
        [0,  1,  phi],
        [0, -1, -phi],
        [0,  1, -phi],

        [phi,  0, -1],
        [phi,  0,  1],
        [-phi, 0, -1],
        [-phi, 0,  1],
    ], dtype=float)

    return DiceShape(vertices, name="icosahedron")


def create_random_polytope(num_vertices: int, seed: Optional[int] = None) -> DiceShape:
    """
    Create a random convex polytope by sampling points on a sphere.
    Useful for evolutionary optimization. Chaos incarnate.
    """
    if seed is not None:
        np.random.seed(seed)

    # Sample points on unit sphere using normal distribution
    vertices = np.random.randn(num_vertices, 3)
    vertices = vertices / np.linalg.norm(vertices, axis=1, keepdims=True)

    return DiceShape(vertices, name=f"random_polytope_{num_vertices}")


def create_ellipsoid_polytope(num_vertices: int, ellipsoid_axes: Tuple[float, float, float],
                             seed: Optional[int] = None) -> DiceShape:
    """
    Create a polytope by sampling points on an ellipsoid.
    Non-uniform sampling = unfair die. The dream.
    """
    if seed is not None:
        np.random.seed(seed)

    # Sample points on unit sphere
    vertices = np.random.randn(num_vertices, 3)
    vertices = vertices / np.linalg.norm(vertices, axis=1, keepdims=True)

    # Scale by ellipsoid axes
    vertices[:, 0] *= ellipsoid_axes[0]
    vertices[:, 1] *= ellipsoid_axes[1]
    vertices[:, 2] *= ellipsoid_axes[2]

    return DiceShape(vertices, name=f"ellipsoid_polytope_{num_vertices}")
