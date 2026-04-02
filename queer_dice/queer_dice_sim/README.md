# Queer Dice: A Computational Geometry Adventure

Welcome to the Queer Dice simulator, a system for discovering fair (and intentionally unfair) dice through optimization and physics simulation.

## Overview

This project combines computational geometry, evolutionary optimization, and simplified physics simulation to answer the burning question: **What does a fair 7-sided die actually look like?**

Spoiler: Nobody knows. But we can try to find out!

## Features

- **Dice Representation**: Represent dice as convex hulls of vertices in 3D space
- **Physics Simulation**: Crude but entertaining simulation of rolling dice on a flat surface
- **Evolutionary Optimization**: Use differential evolution to find dice shapes that roll with specific probability distributions
- **Visualization**: 3D plots of dice shapes and fairness analysis charts
- **Multiple Built-in Shapes**: Cube, tetrahedron, octahedron, pentagonal dipyramid, icosahedron

## Installation

```bash
pip install numpy scipy matplotlib
```

## Project Structure

```
queer_dice_sim/
├── dice_shapes.py      # Geometric representation of dice
├── physics_sim.py      # Rolling simulation (hilariously simplified)
├── optimizer.py        # Evolutionary optimization using scipy.optimize
├── visualize.py        # Matplotlib visualization functions
├── main.py             # Demo script
└── README.md           # This file
```

## Usage

### Quick Start

```bash
python main.py
```

This runs several demonstrations:
1. Testing built-in dice shapes (cube, tetrahedron, etc.)
2. Attempting to evolve a fair 7-sided die
3. Creating a biased die (for cheating at board games)
4. Comparing multiple dice shapes

### Module Overview

#### `dice_shapes.py`

Create and manipulate dice:

```python
from dice_shapes import create_cube, DiceShape
import numpy as np

# Use a built-in shape
cube = create_cube()
print(cube.num_faces)  # 6
print(cube.num_vertices)  # 8

# Or create a custom shape
vertices = np.array([
    [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, -1, -1]
])
custom_die = DiceShape(vertices, name="my_tetra")
```

#### `physics_sim.py`

Simulate rolling:

```python
from physics_sim import FancyPhysicsRoller, quick_fairness_test
from dice_shapes import create_cube

cube = create_cube()
roller = FancyPhysicsRoller()

# Simulate many rolls
probs, results = roller.simulate_rolls(cube, num_rolls=1000)
print(f"Probability distribution: {probs}")

# Quick fairness test with statistics
stats = quick_fairness_test(cube, num_rolls=1000)
print(f"Max deviation from fair: {stats['max_deviation']}")
```

#### `optimizer.py`

Evolve dice shapes:

```python
from optimizer import optimize_fair_die, optimize_biased_die
import numpy as np

# Find a fair 7-sided die
fair_7, history = optimize_fair_die(num_faces=7, num_rolls=500, max_iterations=50)

# Find a biased die (face 0: 40%, others: 12% each)
target_probs = [0.40, 0.12, 0.12, 0.12, 0.12, 0.12]
biased_6, history = optimize_biased_die(
    num_faces=6,
    target_probs=target_probs,
    num_rolls=500,
    max_iterations=50
)
```

#### `visualize.py`

Create plots:

```python
from visualize import plot_3d_dice, plot_fairness
from dice_shapes import create_icosahedron

die = create_icosahedron()

# 3D visualization
fig1 = plot_3d_dice(die, title="My Awesome Die", save_path="die.png")

# Fairness analysis
fig2 = plot_fairness(die, num_rolls=2000, save_path="fairness.png")
```

## How It Works

### Physics Simulation (The Hilariously Bad Part)

The "physics" in this simulator is intentionally simplified:

1. **Rolling**: Apply a random rotation and some angular velocity
2. **Settling**: Simulate a few iterations of tiny random rotations
3. **Landing**: Find which face points most "downward" (opposite to gravity)

This is not real physics. Real physics would involve:
- Contact dynamics
- Friction models
- Energy dissipation
- A PhD in mechanics

We don't have those, so we use vibes instead.

### Optimization Strategy

Use **Differential Evolution** from scipy to optimize vertex positions:

1. **Population**: Start with N random polytopes
2. **Mutation**: Create variants by mutating vertex positions
3. **Selection**: Keep variants that better match the target distribution
4. **Fitness**: KL divergence between simulated and target distributions
5. **Repeat**: Until convergence or iteration limit

## Output

Running `main.py` creates several directories with visualizations:

- `demo_shapes/` - Built-in dice shapes and their fairness
- `demo_evolution/` - Results of evolving a fair 7-sided die
- `demo_biased/` - Results of evolving a biased die
- `demo_comparison/` - Side-by-side comparison of multiple dice

## Caveats and Limitations

1. **Physics accuracy**: Very low. The simulation is more "vibe-based" than scientifically rigorous.
2. **Convergence**: Optimization may not find globally optimal solutions.
3. **Face count**: The evolved die might not have exactly the target number of faces.
4. **Stochasticity**: Different runs may give different results due to randomness.

## SIGBOVIK Spirit

This code embraces the SIGBOVIK aesthetic:

- Comments are frequently humorous
- Physics is simplified to the point of abstraction
- Optimization is brute-force evolutionary search
- Success is measured in "did it work?" rather than "is it correct?"
- Results are funny, not necessarily useful

## References

- scipy.spatial.ConvexHull: For computing dice geometry
- scipy.optimize.differential_evolution: For optimization
- Rodrigues' rotation formula: For applying rotations
- Vibes: For everything else

## Future Work

- Better physics simulation (contact dynamics, friction)
- Support for weighted vertices (non-uniform density)
- Constraint optimization (e.g., "must be convex")
- Real validation against physical dice
- Cheating tactics for Vegas

## Author

Written in the spirit of SIGBOVIK: A Conference for Serious Game Innovation through Novel Occult Butterfly Interaction Kinesiology.

Enjoy finding impossible dice!
