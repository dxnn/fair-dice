import FairDice.Basic

/-!
# Fair Dice via Inhomogeneous Density Distributions — Theorems

Formal statements and (partial) proofs of the main results.

## Proved
- Proposition 8 (dimensional analysis): arithmetic facts about equation counting

## Stated with `sorry`
- Lemma 4 (nonvanishing on boundary): case analysis on tetrahedron boundary
- Theorem 5 (approximate reachability): center of mass displacement → 0
- Theorem 6 (generic exact reachability): requires Sard's theorem
- Theorem 10 (fair tetrahedra exist): requires Brouwer degree theory
- Corollary 11 (two-material fair tetrahedra): composition of Theorems 5 + 10
-/

noncomputable section

open scoped BigOperators
open Set Filter Topology

variable {N : ℕ}

/-! ## The Fairness Deviation Map

For a 4-faced polytope, the fairness deviation is the map
`f(c) = (p₁(c) - 1/4, p₂(c) - 1/4, p₃(c) - 1/4)`.
Since `∑ pᵢ = 1`, the fourth component `p₄ - 1/4 = -(f₁ + f₂ + f₃)` is
determined. Hence `f = 0` iff all four `pᵢ = 1/4`. -/

def fairnessDeviation {P : ConvexPolytope 4} (M : StabilityModel P)
    (c : V3) : Fin 3 → ℝ :=
  fun i => M.prob c ⟨i.val, by omega⟩ - 1 / 4

/-! ## Lemma 4: Nonvanishing on Boundary [Section 4.1]

The fairness deviation does not vanish on `∂T` for tetrahedra. The paper's
proof proceeds by three cases:

- **Face interiors**: `p_i → 1/2 > 1/4` by the boundary limit (Lemma 3).
- **Edges**: The two adjacent faces dominate (`p_i + p_j → 1`), so
  `max(p_i, p_j) ≥ 1/2 > 1/4`, and at least one index lies in `{1,2,3}`.
- **Vertices**: Three adjacent faces dominate. At vertex opposite face `k`:
  if `k ∈ {1,2,3}` then `p_k → 0 ≠ 1/4`;
  if `k = 4` then `p_1 + p_2 + p_3 → 1` but `3 × (1/4) = 3/4 ≠ 1`. -/

theorem nonvanishing_on_boundary (T : NonDegTetrahedron)
    (M : StabilityModel T.toPolytope) :
    ∀ c ∈ frontier T.toPolytope.body,
      fairnessDeviation M c ≠ 0 := by
  sorry

/-! ## Theorem 5: Approximate Reachability [Section 3.2]

For any target `c* ∈ int(P)` and tolerance `δ > 0`, a two-material partition
with sufficiently large density ratio achieves `‖c - c*‖ < δ`.

**Proof**: Choose `ε > 0` with `B_ε(c*) ⊆ P`. Set `Σ_H = B_ε(c*)`, so
`x̄_H = c*`. The displacement formula [Eq. 6] gives:

  `c(r) - c* = (1-α)(x̄_L - c*) / (rα + 1-α)`

where `α = |B_ε| / |P| > 0`. The numerator is bounded and the denominator
grows with `r`, so `‖c(r) - c*‖ → 0` as `r → ∞`. -/

theorem approx_reachability (P : ConvexPolytope N) [HasCenterOfMass P]
    (c_star : V3) (hc : c_star ∈ interior P.body)
    (δ : ℝ) (hδ : 0 < δ) :
    ∃ r_star : ℝ, 1 < r_star ∧
      ∀ r, r_star < r →
        ∃ part : TwoMaterialPartition P,
          part.densityRatio = r ∧
          ‖HasCenterOfMass.com part - c_star‖ < δ := by
  sorry

/-! ## Theorem 6: Generic Exact Reachability [Section 3.2]

The set of exactly reachable centers of mass is dense in `int(P)`.

**Proof**: The map `Ψ: (n, t, r) ↦ c(n, t, r)` from cutting-plane parameters
to center of mass is continuous with 4 parameters mapping to V3. For large `r`,
`Ψ_r` approximates the cap-centroid map. By Sard's theorem, almost every
interior point is a regular value, and the topological degree is locally nonzero.

**Blocked on**: Sard's theorem is not in Mathlib. -/

theorem exact_reachability_dense (P : ConvexPolytope N) [HasCenterOfMass P]
    (c : V3) (hc : c ∈ interior P.body) (ε : ℝ) (hε : 0 < ε) :
    ∃ c' ∈ interior P.body,
      ‖c' - c‖ < ε ∧
      ∃ part : TwoMaterialPartition P, HasCenterOfMass.com part = c' := by
  sorry

/-! ## Approximate Suffices [Remark after Theorem 6]

Since rest probabilities depend continuously on `c`, if `c*` is exactly fair
then nearby points are approximately fair. Combined with Theorem 5, this means
approximate reachability suffices for constructing approximately fair dice. -/

theorem approx_suffices (P : ConvexPolytope N) (M : StabilityModel P)
    (c_star : V3) (hc : c_star ∈ interior P.body)
    (hfair : ∀ i, M.prob c_star i = 1 / (N : ℝ))
    (ε : ℝ) (hε : 0 < ε) :
    ∃ δ : ℝ, 0 < δ ∧
      ∀ c ∈ interior P.body, ‖c - c_star‖ < δ →
        ∀ i, |M.prob c i - 1 / (N : ℝ)| < ε := by
  -- Each prob · i is continuous at c_star (ContinuousOn on open set → ContinuousAt)
  have h_cont : ∀ i, ContinuousAt (fun c => M.prob c i) c_star :=
    fun i => (M.prob_continuous i).continuousAt (isOpen_interior.mem_nhds hc)
  -- For each i, |prob c i - 1/N| < ε holds eventually near c_star
  have h_nhds : ∀ i, ∀ᶠ c in 𝓝 c_star, |M.prob c i - 1 / (N : ℝ)| < ε := by
    intro i
    filter_upwards [(h_cont i).preimage_mem_nhds (Metric.ball_mem_nhds _ hε)] with c hc
    simp only [Set.mem_preimage, Metric.mem_ball, Real.dist_eq, hfair i] at hc
    exact hc
  -- Finite conjunction of Eventually's (Fin N is Finite)
  have h_all : ∀ᶠ c in 𝓝 c_star, ∀ i, |M.prob c i - 1 / (N : ℝ)| < ε :=
    eventually_all.mpr h_nhds
  -- Extract δ from the metric characterization of neighborhoods
  rw [Metric.eventually_nhds_iff] at h_all
  obtain ⟨δ, hδ_pos, hδ⟩ := h_all
  exact ⟨δ, hδ_pos, fun c _ hc i => hδ (by rwa [dist_eq_norm]) i⟩

/-! ## Proposition 8: Dimensional Analysis [Section 4]

The fairness condition imposes `N-1` independent equations on 3 unknowns (the
coordinates of `c`). By the preimage theorem, the fairness locus has expected
dimension `3 - (N-1) = 4 - N`.

- `N = 4`: dimension 0, generically a discrete set of points.
- `N > 4`: dimension negative, generically empty.
- `N ≤ 4` with face grouping into `K ≤ 4` classes: `K-1 ≤ 3` equations,
  generically solvable. -/

theorem fairness_locus_expected_dim (_hN : N ≥ 4) :
    (3 : ℤ) - ((N : ℤ) - 1) = 4 - (N : ℤ) := by ring

theorem dim_tetrahedron : (3 : ℤ) - ((4 : ℤ) - 1) = 0 := by norm_num

theorem dim_overdetermined (hN : N > 4) : (3 : ℤ) - ((N : ℤ) - 1) < 0 := by omega

/-! ### Inertia Tensor Extension [Remark 8]

The inertia tensor `I ∈ Sym₃⁺` has 6 independent components. Combined with
center of mass (3 DOF), a density distribution provides 9 design variables.
Under a physics model sensitive to both `c` and `I`, the `N-1` fairness
equations are generically solvable for `N ≤ 10`. -/

theorem inertia_dof : (3 : ℤ) + 6 = 9 := by norm_num

theorem inertia_fairness_bound (hN : N ≤ 10) : (N : ℤ) - 1 ≤ 9 := by omega

/-! ## Theorem 10: Fair Tetrahedra Exist [Section 5.1]

For any non-degenerate tetrahedron, the fairness locus is nonempty.

**Proof outline** (Brouwer degree argument):

1. **Regular tetrahedron**: vertices at `(1,1,1), (1,-1,-1), (-1,1,-1), (-1,-1,1)`.
   By tetrahedral symmetry `T_d`, the centroid `0` is fair: all `pᵢ(0) = 1/4`.

2. **Nonsingular Jacobian**: the gradient `∇pᵢ(0)` is proportional to the inward
   normal `n̂ᵢ`. The Jacobian `Df(0)` has rows `(1,1,1), (1,-1,-1), (-1,1,-1)`
   with determinant 4 ≠ 0. Hence `deg(f, T₀, 0) = ±1`.

3. **Path-connectedness**: The space of non-degenerate positively-oriented
   tetrahedra is homeomorphic to `GL⁺(3,ℝ) × V3`, which is connected.

4. **Homotopy**: Define `gₜ(x) = fₜ(φₜ(x))` on the fixed domain `T₀`, where
   `φₜ` is the affine pullback. By Lemma 4, `gₜ ≠ 0` on `∂T₀` for all `t`.

5. **Degree invariance**: `deg(g₁, T₀, 0) = deg(g₀, T₀, 0) ≠ 0`.

6. **Existence**: Nonzero degree implies `g₁` has a zero in `int(T₀)`.

**Blocked on**: Brouwer degree theory is not in Mathlib. -/

theorem fair_tetrahedra_exist (T : NonDegTetrahedron)
    (M : StabilityModel T.toPolytope) :
    (FairnessLocus T.toPolytope M).Nonempty := by
  sorry

/-! ## Corollary 11: Two-Material Fair Tetrahedra [Section 5.1]

For any non-degenerate tetrahedron and `ε > 0`, there exists a two-material
distribution such that all face probabilities are within `ε` of `1/4`.

**Proof**: Compose Theorems 5 and 10.
1. Theorem 10 ⟹ ∃ `c* ∈ F(T)` with all `pᵢ(c*) = 1/4`.
2. Continuity ⟹ ∃ `δ > 0` with `‖c - c*‖ < δ ⟹ |pᵢ(c) - 1/4| < ε`.
3. Theorem 5 ⟹ ∃ partition with `‖com - c*‖ < δ` for large enough `r`. -/

theorem two_material_approx_fair_tet (T : NonDegTetrahedron)
    (M : StabilityModel T.toPolytope) [HasCenterOfMass T.toPolytope]
    (ε : ℝ) (hε : 0 < ε) :
    ∃ part : TwoMaterialPartition T.toPolytope,
      ∀ i : Fin 4, |M.prob (HasCenterOfMass.com part) i - 1 / 4| < ε := by
  sorry

/-! ## Conjecture 12: Face Grouping [Section 5.2]

For any convex polytope with `N ≥ 4` faces and any `K ≤ 4`, there generically
exists a grouping of faces into `K` classes and a center-of-mass position such
that each class has rest probability `1/K`.

The dimensional count supports this: `K-1 ≤ 3` equations in 3 unknowns.
Theorem 10 proves the case `K = N = 4`. The general case requires establishing
boundary non-vanishing for grouped probabilities — left as an open problem. -/

theorem grouping_not_overdetermined (hK : K ≤ 4) : (K : ℤ) - 1 ≤ 3 := by omega
