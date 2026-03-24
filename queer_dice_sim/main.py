#!/usr/bin/env python3
"""
Queer Dice - Main Demo
Let's find the perfect biased die.

This script demonstrates the Queer Dice system:
1. Creating various dice shapes
2. Testing their fairness
3. Optimizing for specific probability distributions
4. Visualizing results
"""

import os
import sys
import numpy as np

# Make sure we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dice_shapes import (
    create_cube, create_tetrahedron, create_octahedron,
    create_pentagonal_dipyramid, create_icosahedron,
    create_random_polytope
)
from physics_sim import quick_fairness_test, FancyPhysicsRoller
from optimizer import optimize_fair_die, optimize_biased_die
from visualize import plot_3d_dice, plot_fairness, plot_comparison


def demo_basic_shapes():
    """Test some built-in dice shapes."""
    print("\n" + "="*70)
    print("DEMO 1: Testing Built-in Dice Shapes")
    print("="*70)

    shapes = [
        create_cube(),
        create_tetrahedron(),
        create_octahedron(),
        create_icosahedron(),
    ]

    results_dir = "demo_shapes"
    os.makedirs(results_dir, exist_ok=True)

    for dice in shapes:
        print(f"\n{dice.name.upper()}")
        print("-" * 40)

        results = quick_fairness_test(dice, num_rolls=500)

        print(f"  Vertices: {dice.num_vertices}")
        print(f"  Faces: {dice.num_faces}")
        print(f"  Max deviation from fair: {results['max_deviation']:.4f}")
        print(f"  Chi-squared: {results['chi_squared']:.6f}")
        print(f"  Probabilities: {results['probabilities'][:6]}...")

        # Save visualizations
        dice_3d_path = os.path.join(results_dir, f"{dice.name}_3d.png")
        dice_fair_path = os.path.join(results_dir, f"{dice.name}_fairness.png")

        plot_3d_dice(dice, title=f"{dice.name.upper()}", save_path=dice_3d_path)
        plot_fairness(dice, num_rolls=500, save_path=dice_fair_path)

    print("\nDemo 1 complete! Check 'demo_shapes/' for visualizations.")


def demo_fair_7sided():
    """Try to evolve a fair 7-sided die."""
    print("\n" + "="*70)
    print("DEMO 2: Evolving a Fair 7-Sided Die")
    print("="*70)
    print("\nThis is the main event. We'll use differential evolution to find")
    print("a random polytope that rolls each of its 7 faces with equal probability.")
    print("(Spoiler: physics is chaotic, so perfect fairness is impossible.)")

    results_dir = "demo_evolution"
    os.makedirs(results_dir, exist_ok=True)

    evolved_die, history = optimize_fair_die(num_faces=7, num_rolls=200, max_iterations=10)

    print(f"\nEvolved die: {evolved_die}")
    print(f"  Vertices: {evolved_die.num_vertices}")
    print(f"  Faces: {evolved_die.num_faces}")
    print(f"Optimization took {history['num_evaluations']} function evaluations")

    # Test the evolved die
    results = quick_fairness_test(evolved_die, num_rolls=1000)
    print(f"\nFairness test (1000 rolls):")
    print(f"  Max deviation: {results['max_deviation']:.4f}")
    print(f"  Chi-squared: {results['chi_squared']:.6f}")
    print(f"  Probabilities: {results['probabilities']}")

    # Visualize
    dice_3d_path = os.path.join(results_dir, "evolved_7sided_3d.png")
    dice_fair_path = os.path.join(results_dir, "evolved_7sided_fairness.png")

    plot_3d_dice(evolved_die, title="Evolved Fair 7-Sided Die (HAHAHAHA)", save_path=dice_3d_path)
    plot_fairness(evolved_die, num_rolls=1000, save_path=dice_fair_path)

    print(f"\nVisualizations saved to '{results_dir}/'")


def demo_biased_dice():
    """Evolve a biased die (weighted toward one face)."""
    print("\n" + "="*70)
    print("DEMO 3: Evolving a Biased Die")
    print("="*70)
    print("\nSometimes you don't want fair. Sometimes you want a die that")
    print("rolls a 6 40% of the time. This is for your cheating friends.")

    results_dir = "demo_biased"
    os.makedirs(results_dir, exist_ok=True)

    # Target: face 0 should appear 40% of the time, others uniform
    target_probs = [0.40, 0.12, 0.12, 0.12, 0.12, 0.12]

    evolved_die, history = optimize_biased_die(
        num_faces=6,
        target_probs=target_probs,
        num_rolls=200,
        max_iterations=10
    )

    print(f"\nEvolved die: {evolved_die}")
    print(f"  Vertices: {evolved_die.num_vertices}")
    print(f"  Faces: {evolved_die.num_faces}")

    # Test the evolved die
    results = quick_fairness_test(evolved_die, num_rolls=1000)
    print(f"\nBias test (1000 rolls):")
    print(f"  Target: {target_probs}")
    print(f"  Actual:  {results['probabilities']}")
    print(f"  Chi-squared: {results['chi_squared']:.6f}")

    # Visualize
    dice_3d_path = os.path.join(results_dir, "biased_6sided_3d.png")
    dice_fair_path = os.path.join(results_dir, "biased_6sided_fairness.png")

    plot_3d_dice(evolved_die, title="Biased 6-Sided Die", save_path=dice_3d_path)
    plot_fairness(evolved_die, num_rolls=1000, save_path=dice_fair_path)

    print(f"\nVisualizations saved to '{results_dir}/'")


def demo_comparison():
    """Compare several dice shapes."""
    print("\n" + "="*70)
    print("DEMO 4: Comparing Multiple Dice")
    print("="*70)

    results_dir = "demo_comparison"
    os.makedirs(results_dir, exist_ok=True)

    # Create a few reference shapes
    cube = create_cube()
    tetra = create_tetrahedron()
    icosa = create_icosahedron()
    random_poly = create_random_polytope(6, seed=123)

    dice_list = [cube, tetra, icosa, random_poly]
    labels = ["Cube (d6)", "Tetrahedron (d4)", "Icosahedron (d20)", "Random Poly (d6)"]

    print("\nTesting each die with 1000 rolls...")
    comparison_path = os.path.join(results_dir, "comparison.png")
    plot_comparison(dice_list, labels, num_rolls=1000, save_path=comparison_path)

    print(f"Comparison plot saved to '{results_dir}/'")


def main():
    """Run all demos."""
    print("\n")
    print("  " + "="*60)
    print("  " + " " * 10 + "QUEER DICE - SIMULATION PROTOTYPE")
    print("  " + " " * 8 + "Finding Fair (and Unfair) Dice Through Evolution")
    print("  " + "="*60)

    try:
        demo_basic_shapes()
    except Exception as e:
        print(f"\nDemo 1 failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        demo_fair_7sided()
    except Exception as e:
        print(f"\nDemo 2 failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        demo_biased_dice()
    except Exception as e:
        print(f"\nDemo 3 failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        demo_comparison()
    except Exception as e:
        print(f"\nDemo 4 failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "="*70)
    print("ALL DEMOS COMPLETE")
    print("="*70)
    print("\nCheck the following directories for results:")
    print("  - demo_shapes/")
    print("  - demo_evolution/")
    print("  - demo_biased/")
    print("  - demo_comparison/")
    print("\nFeel free to modify the parameters and re-run!")
    print("")


if __name__ == "__main__":
    main()
