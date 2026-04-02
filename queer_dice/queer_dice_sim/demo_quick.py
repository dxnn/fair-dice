#!/usr/bin/env python3
"""
Quick Demo - Tests dice functionality without slow optimization.
Perfect for verifying everything works!
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dice_shapes import (
    create_cube, create_tetrahedron, create_octahedron,
    create_icosahedron, create_random_polytope
)
from physics_sim import quick_fairness_test, FancyPhysicsRoller
from visualize import plot_3d_dice, plot_fairness, plot_comparison


def main():
    print("\n" + "="*70)
    print("QUEER DICE - QUICK DEMO")
    print("Testing dice shapes and physics simulation")
    print("="*70)

    results_dir = "demo_quick_results"
    os.makedirs(results_dir, exist_ok=True)

    # Test 1: Basic shapes
    print("\n" + "="*70)
    print("PART 1: Testing Basic Dice Shapes")
    print("="*70)

    shapes = [
        create_cube(),
        create_tetrahedron(),
        create_octahedron(),
        create_icosahedron(),
    ]

    shape_results = {}
    for dice in shapes:
        print(f"\nTesting {dice.name.upper()}...")
        results = quick_fairness_test(dice, num_rolls=300)

        shape_results[dice.name] = {
            'dice': dice,
            'results': results
        }

        print(f"  Vertices: {dice.num_vertices}")
        print(f"  Faces: {dice.num_faces}")
        print(f"  Max deviation: {results['max_deviation']:.4f}")
        print(f"  Chi-squared: {results['chi_squared']:.6f}")
        print(f"  First 4 face probs: {results['probabilities'][:4]}")

        # Save visualizations
        dice_3d_path = os.path.join(results_dir, f"{dice.name}_3d.png")
        dice_fair_path = os.path.join(results_dir, f"{dice.name}_fairness.png")

        print(f"  Saving 3D plot to {dice_3d_path}...")
        plot_3d_dice(dice, title=f"{dice.name.upper()}", save_path=dice_3d_path)

        print(f"  Saving fairness plot to {dice_fair_path}...")
        plot_fairness(dice, num_rolls=300, save_path=dice_fair_path)

    # Test 2: Random polytopes
    print("\n" + "="*70)
    print("PART 2: Random Polytopes")
    print("="*70)

    random_dice = []
    for num_verts in [5, 7, 10]:
        print(f"\nGenerating random polytope with {num_verts} vertices...")
        dice = create_random_polytope(num_verts, seed=42 + num_verts)
        results = quick_fairness_test(dice, num_rolls=300)

        print(f"  Faces generated: {dice.num_faces}")
        print(f"  Max deviation: {results['max_deviation']:.4f}")

        random_dice.append(dice)

    # Test 3: Comparison
    print("\n" + "="*70)
    print("PART 3: Creating Comparison Plot")
    print("="*70)

    all_dice = [
        create_cube(),
        create_tetrahedron(),
        create_icosahedron(),
        create_random_polytope(6, seed=123)
    ]

    labels = ["Cube (d6)", "Tetrahedron (d4)", "Icosahedron (d20)", "Random (d6)"]

    comparison_path = os.path.join(results_dir, "comparison.png")
    print(f"Creating comparison plot...")
    plot_comparison(all_dice, labels, num_rolls=300, save_path=comparison_path)

    print("\n" + "="*70)
    print("DEMO COMPLETE!")
    print("="*70)
    print(f"\nResults saved to: {results_dir}/")
    print("\nGenerated files:")
    for f in sorted(os.listdir(results_dir)):
        print(f"  - {f}")

    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("\nTo run full optimization demo (slower):")
    print("  python main.py")
    print("\nTo test physics simulation directly:")
    print("  python -c \"from physics_sim import FancyPhysicsRoller; \"")
    print("  python -c \"from dice_shapes import create_cube; \"")
    print("  python -c \"roller = FancyPhysicsRoller(); \"")
    print("  python -c \"probs, _ = roller.simulate_rolls(create_cube(), 100)\"")
    print("\nTo use optimizer module:")
    print("  from optimizer import optimize_fair_die")
    print("  dice, history = optimize_fair_die(num_faces=7, max_iterations=10)")
    print("")


if __name__ == "__main__":
    main()
