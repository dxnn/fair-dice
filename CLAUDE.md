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

### fair-dice3.tex
- **Status:** Vertex gap closed (2026-04-01). Compiles clean (27 pages).
- **Key fixes (this session):**
  - Corrected exclusive cone solid angle: was claimed |E_k| = pi (wrong normal convention), actual value is 3*arccos(1/3) - pi ~ 0.551 sr. The old remark confused the exclusive cone (outward normals, ~0.55 sr) with the "anti-exclusive cone" (inward normals, area pi).
  - Fixed gradient direction in Step 2: nabla p_i points toward F_i (outward normal -n_hat_i), not toward v_i (inward normal n_hat_i). Jacobian determinant changes from 4 to -4 but nonsingularity unchanged.
  - Replaced vertex gap remark with proper Case 3 proof: exclusive cone analysis shows p_k -> |E_k|/(4pi) ~ 0.044, far from 1/4, giving ||f|| > 0 near vertices when |E_k| != pi.
  - Rewrote homotopy argument (Step 3): replaced Brouwer degree on fixed domain with "S is open and closed" argument, avoiding the technical issue of f not extending continuously to edges/vertices of partial T. S = {t : T_t has fair center} is open (IFT at nondegenerate zeros), closed (boundary nonvanishing prevents fair centers from escaping to partial T).
  - Remaining subtlety: vertex nonvanishing for |E_k| = pi case acknowledged in footnotes; face/edge nonvanishing suffices for closedness argument in most cases.

## What's Next
- Review `banana/banananalysis.tex` (haven't looked at it yet)
- Consider adding figures to either paper
- 3D print candidates and test empirically
