# Queer Dice: Research Deep Dive

## The Mathematics and Physics of Fair Dice with Weird Numbers of Sides

---

## Executive Summary

A fair die requires each face to have equal landing probability. Mathematically this is achieved through **isohedrality** — geometric equivalence of all faces under the polyhedron's symmetry group. While the five Platonic solids are the most familiar fair dice, fair dice can exist with many other face counts through careful geometric design. The "Queer Dice" project proposes going further: using physics simulation and optimization to discover shapes that are empirically fair without being isohedral at all.

---

## 1. What Makes a Die "Fair"

### 1.1 Isohedrality and Symmetry

A **fair die** requires each face to have identical probability of landing face-up. The mathematical guarantee comes from **isohedrality**:

- Every face has the same geometric relationship to all other faces
- The symmetry group acts transitively on the faces (for any two faces A and B, there exists a symmetry transformation mapping A to B)
- Each face has the same relationship to the center of gravity

### 1.2 The Platonic Solids

| Die | Faces | Symmetry Group | Historical Element |
|-----|-------|----------------|-------------------|
| d4 (Tetrahedron) | 4 | Tetrahedral (Td) | Fire |
| d6 (Cube) | 6 | Octahedral (Oh) | Earth |
| d8 (Octahedron) | 8 | Octahedral (Oh) | Air |
| d12 (Dodecahedron) | 12 | Icosahedral (Ih) | Cosmos |
| d20 (Icosahedron) | 20 | Icosahedral (Ih) | Water |

These are the only convex polyhedra where every face, edge, and vertex is identical.

### 1.3 Diaconis and Keller (1989)

The foundational paper establishing that fair dice need not be Platonic solids — they only need **isohedrality** (face-equivalence), without requiring all vertices or edges to be equivalent. This opened the door to 30 known isohedral polyhedra suitable for fair dice.

**Key insight**: Fairness requires face-equivalence but tolerates differences in edge and vertex properties.

---

## 2. Beyond the Platonic Solids

### 2.1 Trapezohedra (Bipyramids)

Two identical n-sided pyramids joined base-to-base. These enable fair dice with **any even number of faces**.

- Construction: dual of an antiprism
- Fairness guaranteed by two-fold rotational symmetry
- For odd-sided pyramids, faces must be offset to ensure faces (not edges) rest upward
- Example: the standard d10 is a pentagonal trapezohedron

### 2.2 Catalan Solids

By "pyramiding" each face of a Platonic solid outward:

- **d24** — tetrakis hexahedron (pyramids on cube faces)
- **d30** — rhombic triacontahedron (from icosahedron)
- **d48** — disdyakis dodecahedron
- **d60** — pentakis dodecahedron
- **d120** — disdyakis triacontahedron (the big one)

### 2.3 The Odd-Sided Problem

This is where things get interesting for our project:

- **d5 (pentagonal prism)**: Requires precise height-to-width ratio so side faces are equiprobable with top/bottom. Not isohedral — relies on empirical tuning.
- **d7 (heptagonal prism)**: Same approach, same problems. Empirical testing found dramatic bias: face 4 appeared 113/500 times (expected ~71), face 7 only 39 times.
- **The Jack Die**: Star-shaped, not isohedral, yet passes empirical fairness tests. Demonstrates that theoretical and empirical fairness can diverge.

**This is the gap our project fills.** Classical geometry can't guarantee fair odd-sided dice, but computation might find them anyway.

### 2.4 Theoretical Limits

- **30 isohedral polyhedra classes** exist (including infinite families)
- Trapezohedra cover any even count
- Catalan solids add specific counts: 24, 30, 48, 60, 120
- The upper limit approaches infinity (a sphere is the limit)
- The lower limit: d2 (coin), d1 (philosophically interesting)

---

## 3. Physics of Dice Fairness

### 3.1 Empirical Testing

Standard protocol: roll hundreds to thousands of times, apply statistical tests:
- **Chi-square test**: deviation from expected uniform distribution
- **Kolmogorov-Smirnov test**: distribution shape analysis
- Threshold: p > 0.05 typically

### 3.2 Physics Simulation Approaches

Technologies used in existing work:
- **Rapier physics engine** (Owlbear Rodeo) — deterministic, reproducible
- **PyBullet** — lightweight, good for research
- **AmmoJS / BabylonJS** — browser-based
- **Godot** — game engine implementations

Simulation methodology: random initial position/velocity/spin → simulate bouncing/friction → record final face → repeat thousands of times → statistical analysis.

**Key finding**: Properly configured simulations produce statistically fairer results than physical dice, which wear and change over time.

### 3.3 Critical Variables

- Starting position and velocity (randomized)
- Angular momentum
- Surface friction coefficients
- Bounce characteristics
- Air resistance (usually neglected)

---

## 4. Non-Homogeneous Materials

### 4.1 Density and Center of Gravity

A critical insight for our project: **the material doesn't need to be homogeneous.**

- Denser material toward one face → that face less likely to land up (heavy side sinks)
- Air bubbles create localized low-density regions
- This can be a bug (cheap dice) or a feature (our optimization)

### 4.2 Intentional Weighting for Fairness

The key idea: a geometrically asymmetric shape + strategic density distribution = fair die.

Like noise-canceling headphones for probability: the weight compensates for the geometric bias.

Optimization can jointly search over shape AND density to find fair dice that would be impossible with homogeneous material.

---

## 5. Pass the Pigs and Non-Polyhedral "Dice"

### 5.1 The Porcine Precedent

Pass the Pigs (1977) uses pig-shaped figurines as dice. Empirically measured probabilities from 6,000 rolls:

| Position | Probability |
|----------|------------|
| Side, dot down | 34.9% |
| Side, dot up | 30.2% |
| Back | 22.4% |
| Feet | 8.8% |
| Snout | 3.0% |
| Jowler (ear) | 0.7% |

### 5.2 Why Pigs Matter for Our Project

- Proves that **any shape** can serve as a randomization device
- The shape→probability mapping is rich, high-dimensional, and non-obvious
- Non-uniform distributions are useful for game design
- Bayesian inference studies have used pig data to refine probability estimates

---

## 6. Interesting Commercial Dice

### 6.1 The Dice Lab (Segerman & Fathauer)

- **d14**: heptagonal trapezohedron
- **d141**: 141 faces, nearly spherical, takes forever to settle
- **d357**: exists. Someone made this.
- Philosophy: making mathematical curiosities into playable objects

### 6.2 Notable Designs

- **Round dice**: Spherical with internal weights. Violate all geometric intuition.
- **Double dice**: Transparent die containing a smaller die inside.
- **Crystal/gem dice**: Beveled, faceted appearance (aesthetic, not mathematical)
- **Dragon/skull/steampunk dice**: Sculptural elements with embedded faces. Fairness questionable.
- **Unicorn horn dice**: Conical, read from the pointed top. Novel reading convention.

### 6.3 Sicherman Dice

Two dice with non-standard numbering (1,3,4,5,6,8 and 1,2,2,3,3,4) that produce **identical sum distributions** to standard 2d6. Exploits prime factorization of generating polynomials.

### 6.4 Non-Transitive Dice

Sets where die A beats B, B beats C, C beats D, and D beats A. No single "best" die. Demonstrates that fairness is deeply contextual.

---

## 7. Key References

### Foundational
- Diaconis & Keller (1989). "Fair Dice." *The American Mathematical Monthly*, 96(4):337–339.
- Grünbaum & Shephard (1982). "Isohedral polyhedra."

### Dice Geometry
- [The Geometry of Weird-Shaped Dice](https://skullsinthestars.com/2017/03/09/the-geometry-of-weird-shaped-dice/) — Skulls in the Stars
- [Very Odd Odds: Unusual Dice](https://skullsinthestars.com/2008/07/03/very-odd-odds-unusual-dice/) — Skulls in the Stars
- [Dungeons, Dragons and Dice](https://www.cambridge.org/core/journals/mathematical-gazette/article/abs/dungeons-dragons-and-dice/1E6B3D425274D9BA700A16A1CDC2FF90) — Mathematical Gazette

### Physics & Simulation
- [Owlbear Rodeo Dice Fairness](https://blog.owlbear.rodeo/are-owlbear-rodeos-dice-fair/)
- [DiceSim on GitHub](https://github.com/StaticHex/dicesim)

### Pass the Pigs
- Kern (2006). "Using Pass the Pigs to teach Bayesian statistics." *J. Statistics Education*
- [Pass the Pigs Probability](https://passpigs.tripod.com/prob.html)

### Commercial & 3D Printing
- [The Dice Lab](https://www.mathartfun.com/DiceLabDice.html)
- [DiceMaker](https://ankhe.itch.io/dicemaker) — parametric dice generator
- [Hoffman Engineering Dice Guide](https://hoffman.engineering/tutorial/how-to-design-and-polish-custom-3d-printed-dice/)
