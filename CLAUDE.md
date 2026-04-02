# Queer Dice — SIGBOVIK 2026

## Project Structure
- `queer_dice_sim/` — Python simulation codebase (dice shapes, physics sim, optimizer, visualizer)
- `generate_paper.py` — Original reportlab PDF generator (bugfixed but superseded by LaTeX)
- `queer_dice_sigbovik.tex` — SIGBOVIK paper: "Queer Dice" (brute-force search for fair odd-sided dice)
- `banana/fair-dice.tex` — Math paper: "Fair Dice via Inhomogeneous Density Distributions" (theorems on density-based fairness)
- `fair-dice3.tex` — **Main submission paper**: "Anything can be Fair with Toothpicks and a Tungsten Ball. Maybe." (27 pages, 6 fruit photos, comedic intro + serious math)

## Current State (2026-04-02)

### fair-dice3.tex (main submission)
- **Status:** Ready for submission. Compiles clean (27 pages, no warnings). No page numbers.
- **Structure:** Comedic intro (banana dice, toothpicks, fruit) → construction (vertex displacement + sphere) → speculative extensions (materials, concavity) → d5 demo → stability model → two-material theory → fairness locus → existence results (fair tetrahedra) → optimization → discussion.
- **Images:** IMG_1309 (banana tet), IMG_1310 (banana+balls), IMG_1316 (strawberry d5), IMG_1320 (fruit collection), IMG_1321 (apple d7), IMG_1324 (toothpick construction).
- **Session work (2026-04-01 to 2026-04-02):**
  - Added concave dice section (scoops as passive velocity correction, Conjecture: fair d5 via concavity)
  - Added non-Newtonian materials section (velocity-sensitive coatings)
  - Restructured paper: ideas-first, math-last (was math-first)
  - Wrote comedic intro with banana/fruit problem-solution cascade, Schrödinger proof framing
  - Added 6 fruit photos with captions
  - Triaged 3 rounds of reviewer feedback (8 + 10 + 10 issues), accepted ~20, rejected ~5 (structural complaints about intentional ordering)
  - Fixed proof gaps: edge case (p_i+p_j→1 was false), exact reachability (degree argument was wrong), corollary (claimed exact fairness, only proves approximate), triangulation claim (false), boundary lemma domain issues
  - Closed vertex gap: discovered reviewer's |E_k|=π claim was wrong normal convention; actual exclusive cone ~0.551 sr, giving p_k→0.044 at vertices (not 1/4). Rewrote Case 3 with correct analysis.
  - Rewrote homotopy argument: "S is open and closed" replaces Brouwer degree on closure (which required continuity on ∂T that doesn't exist)
  - Fixed gradient sign (outward not inward normal), Jacobian det 4→-4
  - Fixed Hausdorff→measure convergence, V→V_P volume notation, d5 not simplicial remark
  - Final consistency pass: typos, citation gaps, tungsten vs tungsten carbide, λ limit error, label conventions
  - Removed page numbers

### queer_dice_sigbovik.tex
- **Status:** Done. Compiles clean (5 pages). 3 review rounds + LGTM.

### banana/fair-dice.tex
- **Status:** Done. Compiles clean (13 pages). 5 review rounds + LGTM.

## What's Next
- Submit fair-dice3.tex to SIGBOVIK
- Review `banana/banananalysis.tex` (haven't looked at it yet)
- 3D print candidates and test empirically
- Consider: should the three papers be merged or submitted separately?
