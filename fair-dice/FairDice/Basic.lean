import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Convex.Hull
import Mathlib.Analysis.Convex.Topology
import Mathlib.LinearAlgebra.LinearIndependent.Defs

/-!
# Fair Dice via Inhomogeneous Density Distributions — Definitions

Lean 4 formalization of the core mathematical objects from:
"Fair Dice via Inhomogeneous Density Distributions" (2026)

## Formalization strategy

The spherical stability model (rest probabilities as normalized solid angles)
requires measure theory on S² beyond current Mathlib. We axiomatize the model
as a structure with the properties used in the paper's proofs. Brouwer degree
theory (Theorem 10) and Sard's theorem (Theorem 6) are also not in Mathlib,
so those results are stated but not proved.
-/

noncomputable section

open scoped BigOperators
open Set Filter Topology

/-- Three-dimensional Euclidean space. -/
-- Note: V3 would be natural but superscript digits aren't valid Lean identifiers.
abbrev V3 := EuclideanSpace ℝ (Fin 3)

/-! ## Convex Polytope [Section 2.1]

A convex polytope in V3 with `N` labeled faces, each specified by an outward
unit normal and a reference point on the supporting plane. This is a simplified
axiomatization; we do not derive the face structure from a vertex or halfspace
representation. -/

structure ConvexPolytope (N : ℕ) where
  /-- The body of the polytope as a subset of V3 -/
  body : Set V3
  convex : Convex ℝ body
  isCompact : IsCompact body
  interior_nonempty : (interior body).Nonempty
  /-- Outward unit normal for face `i` -/
  normal : Fin N → V3
  normal_unit : ∀ i, ‖normal i‖ = 1
  /-- A reference point on the supporting plane of face `i` -/
  facePt : Fin N → V3
  facePt_on_boundary : ∀ i, facePt i ∈ frontier body
  /-- A 3D polytope has at least 4 faces -/
  faces_ge_four : N ≥ 4

namespace ConvexPolytope
variable {N : ℕ} (P : ConvexPolytope N)

/-- Power weight `w_i(c)`: signed perpendicular distance from `c` to the
    supporting plane of face `i`. Strictly negative when `c` is interior to the
    polytope. [Eq. 5] -/
def powerWeight (c : V3) (i : Fin N) : ℝ :=
  inner ℝ (c - P.facePt i) (P.normal i)

end ConvexPolytope

/-! ## General Position [Definition 1]

A center of mass `c` is in general position if it lies in the interior and all
power weights are strictly negative. (The paper's full definition also requires
stability boundaries to be in general position on S²; we omit that here.) -/

def InGeneralPosition {N : ℕ} (P : ConvexPolytope N) (c : V3) : Prop :=
  c ∈ interior P.body ∧ ∀ i, P.powerWeight c i < 0

/-! ## Stability Model [Section 2.2]

The rest probability `p_i(c) = |S_i(c)| / 4π` depends on the solid angle of
the stability region on S². We axiomatize this as a structure carrying the
properties relied on in the paper's proofs. -/

/-- The stability model: an assignment of rest probabilities to faces as a
    function of the center of mass, satisfying the physical axioms from the
    paper's model. -/
structure StabilityModel {N : ℕ} (P : ConvexPolytope N) where
  /-- Rest probability of face `i` given center of mass at `c` [Eq. 1] -/
  prob : V3 → Fin N → ℝ
  /-- Non-negativity -/
  prob_nonneg : ∀ c ∈ interior P.body, ∀ i, 0 ≤ prob c i
  /-- Stability regions partition S²: probabilities sum to 1 -/
  prob_sum_one : ∀ c ∈ interior P.body, ∑ i : Fin N, prob c i = 1
  /-- Continuity in `c` -/
  prob_continuous : ∀ i, ContinuousOn (fun c => prob c i) (interior P.body)
  /-- Boundary behavior [Lemma 3]: as `c → facePt i` from the interior,
      `p_i(c) → 1/2` (the stability region converges to a hemisphere). -/
  prob_boundary_half : ∀ i,
    Tendsto (fun c => prob c i)
      (nhdsWithin (P.facePt i) (interior P.body))
      (nhds (1 / 2 : ℝ))

/-! ## Fairness Locus [Definition 7, Section 4] -/

/-- The fairness locus `F(P)`: the set of center-of-mass positions yielding
    equiprobable faces. The die lands on each face with probability `1/N`. -/
def FairnessLocus {N : ℕ} (P : ConvexPolytope N) (M : StabilityModel P) : Set V3 :=
  {c ∈ interior P.body | ∀ i : Fin N, M.prob c i = 1 / (N : ℝ)}

/-! ## Two-Material Density Model [Section 3]

The interior of `P` is partitioned into a high-density region `Σ_H` (e.g.
tungsten) and a low-density complement `Σ_L = P \ Σ_H` (e.g. resin), with
density ratio `r = ρ_H / ρ_L > 1`. -/

/-- A two-material partition of a convex polytope. -/
structure TwoMaterialPartition {N : ℕ} (P : ConvexPolytope N) where
  /-- The high-density region `Σ_H ⊆ P` -/
  heavyRegion : Set V3
  heavy_subset : heavyRegion ⊆ P.body
  /-- Density ratio `r = ρ_H / ρ_L > 1` -/
  densityRatio : ℝ
  ratio_gt_one : 1 < densityRatio

/-- Center of mass computation for two-material partitions. Axiomatized because
    the formula [Eq. 6] requires Lebesgue integration over the partition. -/
class HasCenterOfMass {N : ℕ} (P : ConvexPolytope N) where
  /-- Center of mass of a two-material partition -/
  com : TwoMaterialPartition P → V3
  /-- The center of mass lies in the interior of P -/
  com_interior : ∀ part, com part ∈ interior P.body

/-! ## Non-degenerate Tetrahedron [Definition 9]

A tetrahedron is non-degenerate if its four vertices are not coplanar, i.e.,
the three edge vectors from one vertex are linearly independent. -/

structure NonDegTetrahedron where
  /-- The four vertices -/
  vertex : Fin 4 → V3
  /-- Non-degeneracy: edge vectors from vertex 0 are linearly independent -/
  linearIndep : LinearIndependent ℝ (fun i : Fin 3 => vertex i.succ - vertex 0)

namespace NonDegTetrahedron
variable (T : NonDegTetrahedron)

/-- The body of a tetrahedron: convex hull of its four vertices. -/
def body : Set V3 := convexHull ℝ (range T.vertex)

/-- Every non-degenerate tetrahedron yields a `ConvexPolytope 4`. The face
    normals and face points are computable from the vertices via cross products;
    we defer this construction. -/
def toPolytope : ConvexPolytope 4 where
  body := T.body
  convex := convex_convexHull ℝ _
  isCompact := (Set.finite_range T.vertex).isCompact_convexHull ℝ
  interior_nonempty := sorry -- linear independence ⟹ positive volume
  normal := sorry -- computed from vertex cross products
  normal_unit := sorry
  facePt := sorry -- one vertex from each face
  facePt_on_boundary := sorry
  faces_ge_four := le_refl 4

end NonDegTetrahedron

/-! ## Face Grouping [Section 5.2]

For polytopes with `N > 4` faces, exact fairness via center-of-mass alone is
overdetermined. Face grouping reduces the number of distinct outcomes. -/

/-- A face grouping assigns each of `N` faces to one of `K` outcome classes. -/
def FaceGrouping (N K : ℕ) := Fin N → Fin K

/-- Grouped fairness: each outcome class has total probability `1/K`. -/
def GroupedFair {N : ℕ} (P : ConvexPolytope N) (M : StabilityModel P)
    (K : ℕ) (g : FaceGrouping N K) (c : V3) : Prop :=
  c ∈ interior P.body ∧
    ∀ k : Fin K,
      (∑ i : Fin N, if g i = k then M.prob c i else 0) = 1 / (K : ℝ)
