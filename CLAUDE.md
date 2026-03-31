# Queer Dice — SIGBOVIK 2026

## Project Structure
- `queer_dice_sim/` — Python simulation codebase (dice shapes, physics sim, optimizer, visualizer)
- `generate_paper.py` — Original reportlab PDF generator (bugfixed but superseded by LaTeX)
- `queer_dice_sigbovik.tex` — SIGBOVIK paper: "Queer Dice" (brute-force search for fair odd-sided dice)
- `banana/fair-dice.tex` — Math paper: "Fair Dice via Inhomogeneous Density Distributions" (theorems on density-based fairness)

## Current State (2026-03-21)

### queer_dice_sigbovik.tex
- **Status:** Done. Compiles clean (5 pages). Went through 3 review rounds + LGTM.
- **Key fixes:** Diaconis-Keller theorem corrected (sufficient not iff), dodecahedron omission acknowledged, non-Haar rotation honestly described, prism face counts fixed, FancyPhysicsRoller documented, chi-squared formula clarified, Table 1 p-values corrected.

### banana/fair-dice.tex
- **Status:** Done. Compiles clean (13 pages). Went through 5 review rounds + LGTM.
- **Key fixes:** Power diagram formulation rewritten (was c-independent!), homotopy argument fixed (affine pullback for fixed domain), Reachability split into approximate + generic exact, Lemma 3 boundary cases corrected with height-based argument, normal sign conventions fixed, face grouping downgraded to conjecture.

### generate_paper.py
- **Status:** Bugfixed (output path, FrameBreak detection). Superseded by LaTeX.

## What's Next
- Review `banana/banananalysis.tex` (haven't looked at it yet)
- Consider adding figures to either paper
- 3D print candidates and test empirically
- Initialize git repo for this project
