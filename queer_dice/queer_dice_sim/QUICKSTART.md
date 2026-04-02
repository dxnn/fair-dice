# Queer Dice - Quick Start Guide

## Installation

```bash
pip install numpy scipy matplotlib
```

## Running the Demo

### Option 1: Quick Demo (Fast, 30 seconds)
```bash
python demo_quick.py
```
Generates visualization PNGs in `demo_quick_results/` showing:
- 3D renderings of cube, tetrahedron, octahedron, icosahedron
- Fairness analysis for each shape
- Side-by-side comparison chart

### Option 2: Full Demo (Slow, 5+ minutes)
```bash
python main.py
```
Runs 4 comprehensive demos including optimization to find fair 7-sided die.

## Quick Code Examples

### Test a Die's Fairness
```python
from dice_shapes import create_cube
from physics_sim import quick_fairness_test

cube = create_cube()
results = quick_fairness_test(cube, num_rolls=1000)

print(f"Probability distribution: {results['probabilities']}")
print(f"Max deviation: {results['max_deviation']:.4f}")
print(f"Chi-squared: {results['chi_squared']:.6f}")
```

### Roll a Die
```python
from dice_shapes import create_icosahedron
from physics_sim import FancyPhysicsRoller

d20 = create_icosahedron()
roller = FancyPhysicsRoller()

# Simulate 1000 rolls
probs, individual_rolls = roller.simulate_rolls(d20, num_rolls=1000)
print(f"Face probabilities: {probs}")
print(f"First 10 rolls: {individual_rolls[:10]}")
```

### Visualize a Die
```python
from dice_shapes import create_cube
from visualize import plot_3d_dice, plot_fairness

cube = create_cube()

# 3D visualization
plot_3d_dice(cube, title="My Cube", save_path="cube.png")

# Fairness analysis
plot_fairness(cube, num_rolls=1000, save_path="fairness.png")
```

### Create a Custom Die
```python
import numpy as np
from dice_shapes import DiceShape

# Define vertices (must form a convex polytope)
vertices = np.array([
    [1, 0, 0], [0, 1, 0], [0, 0, 1],
    [-1, -1, -1]
])

die = DiceShape(vertices, name="my_tetrahedron")
print(f"Created die with {die.num_faces} faces")
```

### Optimize a Fair Die (Fast version)
```python
from optimizer import optimize_fair_die
from visualize import plot_fairness

# Find a fair 7-sided die
dice, history = optimize_fair_die(
    num_faces=7,
    num_rolls=200,  # Keep low for speed
    max_iterations=5  # Keep low for speed
)

print(f"Optimization took {history['num_evaluations']} evaluations")
print(f"Final fitness: {history['final_fitness']:.6f}")

# Visualize the result
plot_fairness(dice, num_rolls=1000, save_path="fair_7sided.png")
```

### Optimize a Biased Die
```python
from optimizer import optimize_biased_die
import numpy as np

# Create a die that rolls 6 way more often
target_probs = np.array([0.5, 0.1, 0.1, 0.1, 0.1, 0.1])

biased, history = optimize_biased_die(
    num_faces=6,
    target_probs=target_probs,
    num_rolls=200,
    max_iterations=5
)
```

## File Descriptions

| File | Purpose |
|------|---------|
| `dice_shapes.py` | Define dice as geometric objects |
| `physics_sim.py` | Simulate rolling and probability |
| `optimizer.py` | Evolutionary optimization |
| `visualize.py` | Create plots and 3D renderings |
| `main.py` | Comprehensive demo script |
| `demo_quick.py` | Fast demo (recommended first run) |
| `README.md` | Full documentation |
| `IMPLEMENTATION_NOTES.md` | Technical details |

## Built-in Dice Shapes

```python
from dice_shapes import (
    create_cube,           # d6 (6 faces)
    create_tetrahedron,    # d4 (4 faces)
    create_octahedron,     # d8 (8 faces)
    create_icosahedron,    # d20 (20 faces)
    create_pentagonal_dipyramid,  # ~d10 (10 faces)
    create_random_polytope,       # N vertices → ? faces
)
```

## Key Concepts

### Physics Simulation
The physics here is hilariously bad but surprisingly functional:
1. Apply random 3D rotation
2. Settle under gravity (tiny random perturbations)
3. Find which face points downward
4. That's the result!

Not realistic, but fast and captures chaos.

### Optimization
Uses differential evolution to find dice shapes that achieve target probability distributions:
- Mutates vertex positions
- Simulates rolling to evaluate fitness
- Uses KL divergence as fitness metric
- Runs for N iterations or until convergence

### Fairness Metrics
- **Max Deviation**: Maximum difference from uniform probability
- **Chi-squared**: Standard statistical test (lower = fairer)
- Both are computed by simulating many rolls

## Troubleshooting

### Optimization is slow
This is normal! Optimization evaluates the fitness function 1000+ times, each involving 200+ roll simulations. To speed up:
- Reduce `num_rolls` (200 instead of 500)
- Reduce `max_iterations` (5 instead of 50)
- Reduce population size in `optimize_de()`

### Dice shapes don't look right
ConvexHull triangulates faces, so:
- Cube (6 faces) becomes 12 triangular faces
- Icosahedron (20 faces) becomes 20 triangular faces
This is fine - the physics simulation works correctly anyway.

### Optimization doesn't improve fitness
This can happen with:
- Wrong target distribution (impossible to achieve)
- Random seed effects
- Too few iterations
Try running again with different random seeds or more iterations.

## Next Steps

1. Run `python demo_quick.py` to see what's possible
2. Read `README.md` for comprehensive documentation
3. Look at `IMPLEMENTATION_NOTES.md` for technical details
4. Modify parameters and experiment!
5. Try to find a die that satisfies your specific probability distribution

## FAQ

**Q: Why is physics simulation so bad?**
A: Because it's funny. Also because proper physics requires solving contact dynamics, which is complex and slow.

**Q: Can you actually 3D print these dice?**
A: Yes! Export vertices as STL format. Add weights to make unfair ones. Science!

**Q: Will this help me cheat at D&D?**
A: Absolutely. Good luck explaining your 7-sided die though.

**Q: Is this actually useful?**
A: Not really. It's SIGBOVIK material.

## Contact & Questions

See README.md and IMPLEMENTATION_NOTES.md for more information.

Enjoy your impossible dice! 🎲
