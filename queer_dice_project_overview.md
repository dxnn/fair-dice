# Queer Dice — Project Overview

## One-Line Summary

A machine learning system that discovers fair dice with weird numbers of sides by optimizing shapes in a physics simulator, then 3D-printing the best (weirdest) ones.

---

## The Idea

Classical mathematics says a fair die must be **isohedral** — every face geometrically identical under the shape's symmetry group. This limits fair dice to specific face counts: 4, 6, 8, 12, 20, and certain even numbers via trapezohedra.

But what about a fair d7? d9? d13? Classical geometry says no. We say: **let's ask a physics engine.**

Our approach: parameterize 3D shapes, simulate thousands of rolls, measure the probability distribution, and use evolutionary optimization to search for shapes where each face lands equally often. Fairness-by-symmetry is sufficient but not necessary — we're looking for fairness-by-dynamics.

---

## Goals

1. **Build a computational pipeline** that takes a target number of faces + target probability distribution and outputs an optimized 3D shape
2. **Discover fair dice for "impossible" face counts** (especially odd numbers: 5, 7, 9, 11, 13...)
3. **Explore non-homogeneous materials** — shapes + density distributions that together produce fairness
4. **Generate aesthetically weird dice** that look organic/impossible but are empirically fair
5. **3D print the best specimens** and validate empirically
6. **Write it up for SIGBOVIK** — technically grounded, appropriately absurd

---

## System Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Shape Generator │────▶│ Physics Simulator │────▶│   Fitness Eval  │
│                  │     │                  │     │                 │
│ • Vertex positions│     │ • Random drops    │     │ • KL divergence │
│ • Per-vertex mass │     │ • 10K rolls each  │     │ • Chi-square    │
│ • Convex hull    │     │ • Energy model    │     │ • Regularization│
└─────────────────┘     └──────────────────┘     └────────┬────────┘
        ▲                                                  │
        │              ┌──────────────────┐                │
        └──────────────│    Optimizer     │◀───────────────┘
                       │                  │
                       │ • Diff. evolution│
                       │ • CMA-ES         │
                       │ • 100-500 gens   │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   3D Print &     │
                       │   Validate       │
                       └──────────────────┘
```

---

## The Taxonomy of Queer Dice

### Organic Dice
Shapes that look like riverbed stones or biological growths but are (approximately) fair. The visual punchline: "that CAN'T be fair" + "the chi-square test says otherwise."

### Lagrange Dice
Different faces have different areas, but the distribution is uniform anyway. Some faces may be split into disconnected regions labeled with the same number ("the little bits").

### Weighted Dice (Fair Edition)
Non-homogeneous density (e.g., tungsten insert above a small face) that compensates for geometric asymmetry. Like noise-canceling headphones for probability.

### Hollow / Transparent Dice
You look *through* the die to read the bottom face. Requires transparent or hollow construction. Different physics from solid dice (lower moment of inertia).

### Nested Dice
Two-layer dice with independently rotating inner and outer shells connected by a constrained joint. Gyroscopic settling behavior. Mechanically challenging, aesthetically spectacular.

### Pig Dice
Following the tradition of Pass the Pigs: arbitrarily shaped objects used as randomization devices. Our optimizer can target any probability distribution, not just uniform.

---

## Key Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Shape representation | Convex hull of vertices | Flexible, guarantees well-defined faces |
| Physics model | Energy-based settling | Fast (if inaccurate). Robustness = regularization |
| Optimizer | Differential evolution (scipy) | Gradient-free, handles noise well |
| Fitness metric | KL divergence + shape regularization | Standard; regularization prevents degenerate shapes |
| Rolls per evaluation | 10,000 | Balances statistical power vs. compute |

---

## Why SIGBOVIK?

This project sits in the sweet spot of technically interesting and delightfully absurd:

- **Technically grounded**: real optimization, real physics (sort of), real mathematics
- **Genuinely useful questions**: can non-isohedral dice be empirically fair? What's the relationship between shape and probability distribution?
- **Aesthetically ridiculous**: the outputs will look like nothing anyone has seen before
- **3D-printable**: physical artifacts that embody the research
- **The pig angle**: any paper that seriously discusses pig-based randomization devices belongs at SIGBOVIK

---

## Timeline / Next Steps

### Phase 1: Core System (Done)
- [x] Shape representation (convex hulls, per-vertex mass)
- [x] Simplified physics simulation
- [x] Differential evolution optimizer
- [x] Visualization (3D plots, distribution charts)
- [x] Demo: optimize a d7

### Phase 2: Better Physics
- [ ] Integrate PyBullet or MuJoCo for realistic rolling
- [ ] Validate simulator against real dice (roll a d6 1000 times, compare)
- [ ] Add bouncing, friction, surface properties

### Phase 3: Expanded Design Space
- [ ] Non-homogeneous density optimization
- [ ] Non-convex shapes (concavities, hollows)
- [ ] Aesthetic regularization (smoothness, organic look)
- [ ] Multi-objective optimization (fair + weird-looking)

### Phase 4: Physical Validation
- [ ] 3D print top candidates (resin printer for precision)
- [ ] Roll each 1000+ times, record results
- [ ] Compare simulation predictions to empirical outcomes
- [ ] Iterate on simulation model based on discrepancies

### Phase 5: Paper & Presentation
- [x] SIGBOVIK paper draft
- [ ] Generate figures from actual optimization runs
- [ ] Photo gallery of printed dice
- [ ] Submit to SIGBOVIK 2026/2027

---

## References

### Papers
- Diaconis & Keller (1989). "Fair Dice." *American Mathematical Monthly*
- Ling (2004). "Dungeons, Dragons and Dice." *Mathematical Gazette*
- Kern (2006). "Using Pass the Pigs to teach Bayesian statistics." *J. Statistics Education*
- Storn & Price (1997). "Differential Evolution." *J. Global Optimization*

### Web Resources
- https://skullsinthestars.com/2017/03/09/the-geometry-of-weird-shaped-dice/
- https://skullsinthestars.com/2008/07/03/very-odd-odds-unusual-dice/
- https://www.mathartfun.com/DiceLabDice.html
- https://blog.owlbear.rodeo/are-owlbear-rodeos-dice-fair/

### Inspiration (Commercial Dice)
- https://www.mathartfun.com/d141518.html (d141)
- https://mathartfun.com/d357.html (d357!)
- https://www.thediceshoponline.com/specialist-dice.html
- https://www.etsy.com/shop/KoboldLab
- https://crystalcaste.com/
- https://mythrollarmory.com/

---

## Repository Contents

```
queer_dice_sim/
├── dice_shapes.py      # Shape representation (convex hulls, density)
├── physics_sim.py      # Rolling simulation (energy-based model)
├── optimizer.py        # Evolutionary optimization (scipy DE)
├── visualize.py        # 3D plots and distribution charts
├── main.py             # Full demo with optimization
├── demo_quick.py       # Quick demo (30 seconds)
└── README.md           # Documentation
```
