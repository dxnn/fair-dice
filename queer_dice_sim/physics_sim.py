"""
Physics Simulation Module
Rolling dice with the precision of a drunk physicist.
If it's good enough for SIGBOVIK, it's good enough for us.
"""

import numpy as np
from typing import Tuple, List
from dice_shapes import DiceShape


class DiceRoller:
    """
    Simulates rolling a die by computing which face is "closest" to the ground
    after applying random initial conditions.

    This is intentionally simplified. Real rolling requires:
    - Friction models
    - Contact resolution
    - Time integration
    - A 4-year degree

    We don't have time for that.
    """

    def __init__(self, gravity: np.ndarray = np.array([0, 0, -9.81])):
        """
        Initialize the roller.

        Args:
            gravity: Direction of gravity (default: negative z)
        """
        self.gravity = gravity / np.linalg.norm(gravity)  # Normalize

    def simulate_roll(self, dice: DiceShape, num_iterations: int = 100) -> int:
        """
        Simulate one roll of the die.

        Strategy: Apply a random rotation and some angular velocity,
        then see which face ends up "lowest" (most aligned with gravity).

        Args:
            dice: The DiceShape to roll
            num_iterations: Number of integration steps (mostly aesthetic)

        Returns:
            Index of the face that lands "down"
        """
        # Random rotation: apply a random unit quaternion
        # (We're not actually using quaternions formally, but the spirit is there)
        axis = np.random.randn(3)
        axis = axis / np.linalg.norm(axis)
        angle = np.random.uniform(0, 2*np.pi)

        # Rodrigues' rotation formula (because we're fancy)
        K = np.array([
            [0, -axis[2], axis[1]],
            [axis[2], 0, -axis[0]],
            [-axis[1], axis[0], 0]
        ])
        R = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)

        # Rotate the die
        rotated_dice = dice.rotate(R)

        # "Roll" for a few iterations (simulate settling)
        current_dice = rotated_dice
        for _ in range(num_iterations):
            # Apply a tiny rotation in random direction (physics, kind of)
            # This represents the die settling under gravity and friction
            tiny_axis = np.random.randn(3)
            tiny_axis = tiny_axis / (np.linalg.norm(tiny_axis) + 1e-8)
            tiny_angle = np.random.uniform(0, 0.01)  # Very small rotation

            tiny_K = np.array([
                [0, -tiny_axis[2], tiny_axis[1]],
                [tiny_axis[2], 0, -tiny_axis[0]],
                [-tiny_axis[1], tiny_axis[0], 0]
            ])
            tiny_R = np.eye(3) + np.sin(tiny_angle) * tiny_K + (1 - np.cos(tiny_angle)) * (tiny_K @ tiny_K)

            current_dice = current_dice.rotate(tiny_R)

        # Find which face points most opposite to gravity
        # (i.e., is "on the bottom")
        best_face = self._find_resting_face(current_dice)
        return best_face

    def _find_resting_face(self, dice: DiceShape) -> int:
        """
        Find which face is resting on the ground.

        Logic: The face that points most "downward" (most opposite to gravity)
        is the one in contact with the table.

        The genius of this approach: it's simple and hilariously wrong.
        """
        # Compute dot product of each face normal with negative gravity
        # (negative because we want the face pointing down)
        down = -self.gravity

        face_alignments = []
        for i in range(dice.num_faces):
            normal = dice.get_face_normal(i)
            # Normalize in case scipy didn't
            normal = normal / (np.linalg.norm(normal) + 1e-8)
            alignment = np.dot(normal, down)
            face_alignments.append(alignment)

        # Return face with highest alignment (pointing most downward)
        best_face = np.argmax(face_alignments)
        return best_face

    def simulate_rolls(self, dice: DiceShape, num_rolls: int) -> Tuple[np.ndarray, List[int]]:
        """
        Simulate multiple rolls and return the empirical distribution.

        Args:
            dice: The DiceShape to roll
            num_rolls: Number of rolls to simulate

        Returns:
            Tuple of:
            - probability distribution array (normalized)
            - list of individual roll results
        """
        results = []
        for _ in range(num_rolls):
            face = self.simulate_roll(dice)
            results.append(face)

        # Compute empirical distribution
        counts = np.zeros(dice.num_faces)
        for face in results:
            counts[face] += 1

        probability = counts / num_rolls

        return probability, results


class FancyPhysicsRoller(DiceRoller):
    """
    An even more complicated rolling simulator.
    Incorporates face weights, stability analysis, and other nonsense.

    The idea: faces with higher weight (center of mass offset) are more stable
    when pointing down, so they have higher probability.
    """

    def _find_resting_face(self, dice: DiceShape) -> int:
        """
        Find resting face with "stability" weighting.

        A face is more stable if:
        1. It points downward
        2. Its center of mass projection is over the face
        3. It has high weight

        None of this is physics. All of it is vibes.
        """
        down = -self.gravity

        face_scores = []
        for i in range(dice.num_faces):
            # Alignment with gravity (0 to 1, higher is better)
            normal = dice.get_face_normal(i)
            normal = normal / (np.linalg.norm(normal) + 1e-8)
            alignment = np.dot(normal, down)
            alignment = max(0, alignment)  # Only positive

            # Stability based on face weight
            weight = dice.face_weights[i]

            # Combined score: alignment and weight
            score = alignment * weight

            face_scores.append(score)

        # Add some noise so deterministic ties break randomly
        noise = np.random.normal(0, 0.01, len(face_scores))
        face_scores = np.array(face_scores) + noise

        return np.argmax(face_scores)


class EnergyBasedRoller(DiceRoller):
    """
    Another variant: use "gravitational potential energy" as a proxy for stability.

    A face at the bottom has lower potential energy, so it's more stable.
    This is more physical but still completely made up.
    """

    def _find_resting_face(self, dice: DiceShape) -> int:
        """
        Find the face with the lowest center of mass when pointing down.
        """
        face_energies = []
        for i in range(dice.num_faces):
            face_center = dice.get_face_center(i)
            # Project onto gravity direction
            # Lower value = lower gravitational potential energy
            energy = np.dot(face_center, self.gravity)
            face_energies.append(energy)

        return np.argmin(face_energies)


def quick_fairness_test(dice: DiceShape, num_rolls: int = 1000) -> dict:
    """
    Quick test of die fairness.

    Returns a dict with statistics about the roll distribution.
    """
    roller = FancyPhysicsRoller()
    probs, results = roller.simulate_rolls(dice, num_rolls)

    return {
        'probabilities': probs,
        'rolls': results,
        'num_faces': dice.num_faces,
        'uniform_expected': 1.0 / dice.num_faces,
        'max_deviation': np.max(np.abs(probs - 1.0 / dice.num_faces)),
        'chi_squared': np.sum((probs - 1.0 / dice.num_faces)**2 / (1.0 / dice.num_faces)),
    }
