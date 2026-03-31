# Anything Can Be A Fair Die If You Believe In It (And Also Put Tungsten In The Right Places)

### Inverse Density Optimization for Arbitrary Fair Dice

*A SIGBOVIK 2027 Paper Proposal*

---

## The One-Sentence Pitch

Take any object — a banana, a rubber duck, a Stanford bunny — compute the internal density distribution that makes it a provably fair die, 3D-print it with tungsten inserts, and empirically validate that yes, you can roll a banana for initiative.

---

## The Insight

Here is everything you need to know about dice fairness, reduced to its essence:

A die's resting face is determined by **two things**: the geometry of its convex hull, and the position of its center of mass. Traditional fair dice solve this by making the geometry perfectly symmetric, which forces the center of mass to be equidistant from all faces. Problem solved, but boringly.

The unexplored move: **leave the geometry arbitrary and solve for the density field instead.**

A banana has a convex hull. That hull has faces (in the polygonal mesh sense). When you drop a banana, it lands on one of several stable resting configurations. The probability of each configuration depends on where the center of mass sits inside the hull. If the center of mass is closer to one face, that face is more likely to end up on the bottom.

So the question becomes: **for a given shape, is there a center-of-mass position that makes all resting faces equally probable?** And if so: **what density distribution achieves that center of mass, subject to the constraint that all densities are physically realizable?**

This is a well-posed optimization problem. It has a closed-form geometric structure. And it produces dice that look like they couldn't possibly be fair.

---

## Why This Is New

Keenan Crane's group at CMU published a beautiful SIGGRAPH 2025 paper ("Resting Bodies") that analytically computes rest probabilities for arbitrary convex shapes — but only for **uniform density**. Their approach: map the convex hull faces onto the unit sphere via the Gauss map, compute spherical Voronoi regions from the center of mass, and read off probabilities as solid angles. They 3D-printed a fair dragon (d3), a single die equivalent to 2d6, and other shapes. Seven shapes, 1000 tosses each, predictions within 4%.

Our proposed work uses their analytical framework but adds **density as a free parameter**. This is a fundamentally different problem:

- **Crane et al.**: Given a shape with uniform density → predict the probability distribution.
- **This work**: Given a shape and a *desired* probability distribution → find the density field.

The forward problem is analysis. The inverse problem is design.

---

## The Math (Just Enough)

For a convex body with faces $F_1, \ldots, F_N$ and center of mass at position $\mathbf{c}$, the rest probability of face $i$ under the "uniform random final angular velocity" model is:

$$p_i(\mathbf{c}) = \frac{\Omega_i(\mathbf{c})}{4\pi}$$

where $\Omega_i(\mathbf{c})$ is the solid angle subtended by the "basin of attraction" of face $i$ as seen from $\mathbf{c}$. These basins tile the unit sphere — they're the spherical Voronoi cells with generators determined by the face normals and distances from $\mathbf{c}$.

Now, the center of mass is a linear function of the density field:

$$\mathbf{c} = \frac{\int \rho(\mathbf{x}) \, \mathbf{x} \, dV}{\int \rho(\mathbf{x}) \, dV}$$

Discretize the interior into $K$ voxels with densities $\rho_1, \ldots, \rho_K$. The optimization problem is:

$$\min_{\rho_1, \ldots, \rho_K} \sum_{i=1}^{N} \left(p_i(\mathbf{c}(\boldsymbol{\rho})) - \frac{1}{N}\right)^2$$

subject to $\rho_{\min} \leq \rho_k \leq \rho_{\max}$ (physically realizable densities, e.g., resin at 1.2 g/cm³ to tungsten at 19.3 g/cm³).

This is a nonlinear but smooth optimization problem in a few hundred variables. Gradient descent works. So does evolutionary search, if you want to explore the space more wildly.

---

## The Fairness Locus

Here's where it gets mathematically interesting.

For a given convex hull, define the **fairness locus** as the set of center-of-mass positions $\mathbf{c}$ such that all resting faces have equal probability:

$$\mathcal{F} = \{\mathbf{c} \in \text{interior}(H) \mid p_1(\mathbf{c}) = p_2(\mathbf{c}) = \cdots = p_N(\mathbf{c})\}$$

For a Platonic solid, $\mathcal{F}$ includes the centroid (by symmetry). But what does $\mathcal{F}$ look like for a banana?

Three possibilities for any given shape:

1. **$\mathcal{F}$ is non-empty and inside the achievable center-of-mass region** → The shape CAN be made into a fair die via density optimization. Print it.
2. **$\mathcal{F}$ is non-empty but outside the achievable region** → Fairness requires a center of mass that no physical density distribution can achieve (e.g., it would need negative mass somewhere). Physically impossible.
3. **$\mathcal{F}$ is empty** → No center of mass, no matter where, can make this shape fair. The shape is **inherently unfair**.

Characterizing which shapes fall into which category is a genuine open problem in computational geometry.

---

## The Two Showpieces

### 1. The Impossible Fair Die Gallery

Take objects that look maximally unfair — a banana, a shoe, a rubber duck, a model of Harry Q. Bovik's head — and compute their density fields for fairness. 3D-print them using multi-material printing: resin body with precisely placed tungsten inserts. Roll them 1000 times each. Present the chi-squared test results alongside photos of the dice.

The visual: a cross-section of a rubber duck showing the internal tungsten distribution. Dense knot of metal in the tail to counterbalance the head. It looks like a medical scan of a very sick duck.

### 2. The Deceptive Die

This is the magic trick.

Take a perfectly normal-looking d12 (regular dodecahedron), numbered 2 through 12. Internally, distribute density so it produces **exactly the 2d6 probability distribution**: 7 comes up 6/36 of the time, 2 and 12 come up 1/36 each, etc.

Hand it to someone. "This single die is statistically equivalent to rolling two six-sided dice." They won't believe you. They'll roll it 100 times and slowly realize you're right.

The variant: a d6 that rolls a **Zipf distribution** (1 appears ~41% of the time, 6 appears ~2.4%). Or a d20 that follows a **Poisson distribution** centered on 10. Designer probability from a single throw.

---

## The Physics Validation Stack

Don't trust the analytical model alone. The spherical Voronoi model assumes the final angular velocity direction is uniformly random, which is approximate. So:

1. **Analytical model** (Crane et al. framework) — fast, differentiable, good for optimization
2. **Rigid body physics simulation** (PyBullet or MuJoCo) — simulate 100K drops with realistic bounce/friction, non-uniform density as inertia tensor
3. **Empirical validation** — 3D-print the top candidates, build a mechanical dropper for consistency, roll 5000 times, chi-squared goodness-of-fit test

Disagreements between layers are themselves interesting results. Where does the analytical model break down? Probably for shapes with faces at very shallow angles, where bouncing dynamics matter more than the final-velocity model predicts.

---

## The Evolutionary Variant (For Maximum Weirdness)

The optimization above fixes a shape and solves for density. But for SIGBOVIK, we should also try the unhinged version: **evolve both shape and density simultaneously**, with the fitness function being:

$$\text{fitness} = \text{fairness} - \lambda \cdot \text{symmetry}$$

Maximize fairness (uniform distribution) while **minimizing** symmetry (measured as, e.g., the volume of the symmetry group orbit, or more practically, the Hausdorff distance from the object to its nearest symmetric approximation).

The result: the most asymmetric, organic, alien-looking objects that happen to be perfectly fair dice. Shapes that evolution discovered, that no human would design, that look like tumors or deep-sea creatures — but roll fair.

These are the "organic dice" from your brainstorm. They emerge from the search, not from design intent. That's the beauty.

---

## The Pig Dice Connection

Pass the Pigs works because a pig figurine has multiple stable resting positions with different probabilities. The game IS the non-uniform distribution.

Our framework generalizes this completely: **design a figurine with any desired resting distribution.** Want a fair d6 pig? Compute the density field. Want a pig that produces the 2d6 distribution across its 11 stable resting positions? Compute a different density field for the same pig shape.

You could sell a "Pass the Fair Pigs" variant where the pigs have been density-optimized so every position is equally likely. The game would be unrecognizable. That's the joke. That's also the product.

---

## What You'd Need to Build It

**Software:**
- Convex hull computation (CGAL or similar)
- Spherical Voronoi cell computation and solid angle calculation
- Gradient-based optimizer (JAX or PyTorch for autodiff through the geometry)
- PyBullet for physics validation (supports custom inertia tensors)
- Evolutionary framework (DEAP or CMA-ES) for the shape+density co-optimization
- Mesh parameterization for the evolutionary shape representation (e.g., spherical harmonics deformation of a base sphere)

**Hardware:**
- Multi-material 3D printer (Formlabs for resin body)
- Tungsten powder or tungsten cubes for inserts (available from Amazon, amusingly)
- Precision scale for mass verification
- Mechanical dice dropper (a tube with a randomized release mechanism) for consistent empirical testing

**Timeline for a SIGBOVIK paper:** 3-4 months of evenings. The analytical optimization is maybe a week of coding. The physics sim validation is another week. The evolutionary variant is the long pole — but also the most fun. 3D printing and empirical testing is the satisfying conclusion.

---

## The Title Options

In descending order of SIGBOVIK energy:

1. **"Anything Can Be A Fair Die If You Believe In It (And Also Put Tungsten In The Right Places)"**
2. **"The Fairness Locus: Or, How I Learned to Stop Worrying and Roll the Banana"**
3. **"Descended Dice: Gradient Descent on the Space of All Objects to Find Dice That Shouldn't Work But Do"**
4. **"Against Symmetry: Evolutionary Discovery of Maximally Ugly Fair Dice"**
5. **"Pass the Fair Pigs: Density Optimization for Arbitrary Figurine Dice"**

---

## Why This Is Good

It's good because it sits at the intersection of three things that rarely meet:

1. **A genuine open problem in computational geometry** (the fairness locus, the achievability question, the inherent unfairness characterization)
2. **A physical artifact you can hold in your hand** (the 3D-printed banana you actually roll for initiative)
3. **A visual gag that works in a talk** (slide: cross-section of a rubber duck showing its tungsten skeleton)

The best SIGBOVIK papers are real papers wearing a funny hat. This one has real math (spherical Voronoi optimization, density field inverse problems), real engineering (multi-material 3D printing, empirical validation), and a result that makes people laugh and then think. A banana that rolls fair. A normal-looking d12 that secretly contains the soul of two d6es. An evolved blob-creature that is the least symmetric fair d7 in existence.

That's the gem.
