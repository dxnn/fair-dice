"""
Optimizer Module
Uses evolutionary algorithms to find the optimal unfair (or fair) die shape.

This is where the magic happens. Or the tragedy. Probably both.
"""

import numpy as np
from scipy.optimize import differential_evolution, minimize
from scipy.stats import entropy
from typing import Callable, Optional, Tuple
import warnings

from dice_shapes import DiceShape, create_random_polytope
from physics_sim import FancyPhysicsRoller, DiceRoller


class DiceOptimizer:
    """
    Optimizes dice shapes to achieve target probability distributions.

    Target: Either fair (uniform) or intentionally biased.
    Method: Evolutionary algorithms because ¯\_(ツ)_/¯
    """

    def __init__(self, target_faces: int, num_rolls: int = 500,
                 target_distribution: Optional[np.ndarray] = None):
        """
        Initialize optimizer.

        Args:
            target_faces: Number of faces the die should have
            num_rolls: Number of rolls to simulate per evaluation
            target_distribution: Target probability distribution
                                 (default: uniform)
        """
        self.target_faces = target_faces
        self.num_rolls = num_rolls

        if target_distribution is None:
            self.target_distribution = np.ones(target_faces) / target_faces
        else:
            self.target_distribution = np.array(target_distribution)
            assert len(self.target_distribution) == target_faces
            self.target_distribution = self.target_distribution / np.sum(self.target_distribution)

        self.roller = FancyPhysicsRoller()
        self.evaluation_count = 0

    def _vertices_to_dice(self, vertices_flat: np.ndarray) -> DiceShape:
        """Convert flat vertex array to DiceShape."""
        vertices = vertices_flat.reshape(-1, 3)
        try:
            dice = DiceShape(vertices, name="evolved")
            return dice
        except:
            # Return None if hull construction fails
            return None

    def _fitness_function(self, vertices_flat: np.ndarray) -> float:
        """
        Compute fitness (lower is better).

        Returns the KL divergence between simulated and target distribution.
        """
        self.evaluation_count += 1

        # Convert to dice shape
        dice = self._vertices_to_dice(vertices_flat)
        if dice is None:
            return 1e6  # Penalize invalid shapes

        # Check that we have the right number of faces
        if dice.num_faces != self.target_faces:
            # Penalize but don't completely reject
            penalty = 100.0 * abs(dice.num_faces - self.target_faces)
            return 1e6 + penalty

        # Simulate rolls
        try:
            probs, _ = self.roller.simulate_rolls(dice, self.num_rolls)
        except:
            return 1e6

        # Compute KL divergence (more numerically stable than expected)
        # Add small epsilon to avoid log(0)
        eps = 1e-10
        probs = np.clip(probs, eps, 1.0 - eps)
        target = np.clip(self.target_distribution, eps, 1.0 - eps)

        # KL divergence: sum of target * log(target / probs)
        kl_div = np.sum(target * np.log(target / probs))

        # Add penalty for number of faces not matching
        if dice.num_faces != self.target_faces:
            kl_div += 1000.0

        return kl_div

    def optimize_de(self, initial_vertices: Optional[np.ndarray] = None,
                   max_iterations: int = 100,
                   population_size: int = 30) -> Tuple[DiceShape, dict]:
        """
        Optimize using Differential Evolution (scipy).

        This is a global optimization method that works by mutating
        a population of candidate solutions. It's surprisingly effective.

        Args:
            initial_vertices: Initial vertex positions (optional)
            max_iterations: Maximum number of generations
            population_size: Population size

        Returns:
            Tuple of (optimized DiceShape, optimization history)
        """
        if initial_vertices is None:
            # Start with random polytope
            initial_dice = create_random_polytope(self.target_faces, seed=42)
            initial_vertices = initial_dice.vertices
        else:
            initial_vertices = np.array(initial_vertices)

        num_vertices = len(initial_vertices)
        vertices_flat = initial_vertices.flatten()

        # Bounds: vertices can range from -2 to 2
        bounds = [(-2, 2) for _ in range(3 * num_vertices)]

        print(f"Starting optimization with {num_vertices} vertices...")
        print(f"Target: {self.target_faces} faces, distribution: {self.target_distribution}")

        self.evaluation_count = 0

        # Run differential evolution
        result = differential_evolution(
            self._fitness_function,
            bounds,
            maxiter=max_iterations,
            popsize=population_size,
            seed=42,
            workers=1,
            updating='deferred',
            atol=1e-4,
            tol=1e-4,
            mutation=(0.5, 1.5),
            recombination=0.7,
        )

        print(f"Optimization complete after {self.evaluation_count} evaluations")
        print(f"Final fitness: {result.fun:.6f}")

        # Convert to dice shape
        final_dice = self._vertices_to_dice(result.x)

        history = {
            'final_vertices': result.x,
            'final_fitness': result.fun,
            'num_evaluations': self.evaluation_count,
            'success': result.success,
            'message': result.message,
        }

        return final_dice, history

    def optimize_local(self, initial_vertices: np.ndarray,
                      method: str = 'L-BFGS-B',
                      max_iterations: int = 100) -> Tuple[DiceShape, dict]:
        """
        Optimize using local optimization (scipy minimize).

        Much faster but may get stuck in local optima.

        Args:
            initial_vertices: Initial vertex positions
            method: Optimization method ('L-BFGS-B', 'SLSQP', etc.)
            max_iterations: Maximum iterations

        Returns:
            Tuple of (optimized DiceShape, optimization history)
        """
        vertices_flat = initial_vertices.flatten()

        print(f"Starting local optimization with {len(initial_vertices)} vertices...")

        self.evaluation_count = 0

        # Run local optimization
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = minimize(
                self._fitness_function,
                vertices_flat,
                method=method,
                options={'maxiter': max_iterations},
            )

        print(f"Local optimization complete after {self.evaluation_count} evaluations")
        print(f"Final fitness: {result.fun:.6f}")

        final_dice = self._vertices_to_dice(result.x)

        history = {
            'final_vertices': result.x,
            'final_fitness': result.fun,
            'num_evaluations': self.evaluation_count,
            'success': result.success,
            'message': result.message if hasattr(result, 'message') else 'N/A',
        }

        return final_dice, history


def optimize_fair_die(num_faces: int, num_rolls: int = 500,
                     max_iterations: int = 50) -> Tuple[DiceShape, dict]:
    """
    Convenience function: optimize for a fair die with uniform distribution.

    Args:
        num_faces: Number of faces
        num_rolls: Number of rolls per evaluation
        max_iterations: Maximum optimization iterations

    Returns:
        Tuple of (optimized die, history)
    """
    print(f"\n{'='*60}")
    print(f"OPTIMIZING FAIR {num_faces}-SIDED DIE")
    print(f"{'='*60}\n")

    optimizer = DiceOptimizer(num_faces, num_rolls=num_rolls)
    dice, history = optimizer.optimize_de(max_iterations=max_iterations, population_size=20)

    return dice, history


def optimize_biased_die(num_faces: int, target_probs: np.ndarray,
                       num_rolls: int = 500,
                       max_iterations: int = 50) -> Tuple[DiceShape, dict]:
    """
    Optimize for a biased die with specific face probabilities.

    Args:
        num_faces: Number of faces
        target_probs: Target probability distribution (will be normalized)
        num_rolls: Number of rolls per evaluation
        max_iterations: Maximum optimization iterations

    Returns:
        Tuple of (optimized die, history)
    """
    print(f"\n{'='*60}")
    print(f"OPTIMIZING BIASED {num_faces}-SIDED DIE")
    print(f"Target: {target_probs}")
    print(f"{'='*60}\n")

    target_dist = np.array(target_probs) / np.sum(target_probs)

    optimizer = DiceOptimizer(num_faces, num_rolls=num_rolls,
                            target_distribution=target_dist)
    dice, history = optimizer.optimize_de(max_iterations=max_iterations, population_size=20)

    return dice, history
