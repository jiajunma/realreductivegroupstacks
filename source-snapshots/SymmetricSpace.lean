module

public import RealCoveringGroup.Groups.CartanInvolution
public import RealCoveringGroup.Groups.SymmetricPair

/-!
# Symmetric pairs on real Lie groups and the linear isotropy model

S-symmetricPair, S-signCriterion, S-quotientModel, S-quotientMetric. The linear
quotient is intrinsic to the differential. Identifying it with the tangent of
a quotient manifold also requires a smooth structure on the homogeneous space.
-/

@[expose] public section

noncomputable section

namespace RealCoveringGroup.Groups.RealLieGroup.SmoothInvolution

open Topology

variable {G : RealLieGroup} (Θ : SmoothInvolution G)

/-- A subgroup open in the full fixed group, allowing intermediate components. -/
def IsSymmetricPair (H : Subgroup G.Carrier) : Prop :=
  H ≤ Θ.fixed ∧ IsOpen (H.subgroupOf Θ.fixed : Set Θ.fixed)

/-- Forget the smooth structure while retaining the subgroup and the involution. -/
def quotient {H : Subgroup G.Carrier} (h : Θ.IsSymmetricPair H) :
    InvolutionQuotient G.Carrier := ⟨Θ.aut, Θ.involutive, H, h.1⟩

theorem fixed_isSymmetricPair : Θ.IsSymmetricPair Θ.fixed := by
  refine ⟨le_rfl, ?_⟩
  have e : (Θ.fixed.subgroupOf Θ.fixed : Set Θ.fixed) = Set.univ :=
    Set.eq_univ_of_forall fun x ↦ x.property
  rw [e]
  exact isOpen_univ

/-- The quotient by the full fixed group, with its point symmetries. -/
def fixedQuotient : InvolutionQuotient G.Carrier := Θ.quotient Θ.fixed_isSymmetricPair

theorem cartan_injective : Function.Injective Θ.fixedQuotient.cartan :=
  Θ.fixedQuotient.cartan_injective_iff.mpr rfl

theorem continuous_cartan : Continuous Θ.fixedQuotient.cartan :=
  Θ.fixedQuotient.continuous_cartan Θ.smooth.continuous

variable {H : Subgroup G.Carrier}

theorem hausdorff (h : Θ.IsSymmetricPair H) : T2Space (G.Carrier ⧸ H) :=
  (Θ.quotient h).hausdorff_of_openInFixed Θ.smooth.continuous h.2

theorem continuous_reflection (h : Θ.IsSymmetricPair H) :
    Continuous (fun p : (G.Carrier ⧸ H) × (G.Carrier ⧸ H) ↦
      (Θ.quotient h).reflection p.1 p.2) :=
  (Θ.quotient h).continuous_reflection Θ.smooth.continuous

theorem coverComparison {E : RealLieGroup} (p : G.LieCover E) (h : Θ.IsSymmetricPair H) :
    IsHomeomorph ((Θ.quotient h).coverComparison p.proj) :=
  (Θ.quotient h).coverComparison_homeomorph p.proj (p.covering.isQuotientMap p.onto)

/-- The sign on a vector space quotient detects the whole fixed subspace. -/
theorem sign_iff {W : Submodule ℝ G.Lie} (hW : W ≤ Θ.plus) :
    (∀ X, W.mkQ (Θ.tangent X) = -W.mkQ X) ↔ W = Θ.plus := by
  constructor
  · intro h
    apply le_antisymm hW
    intro X hX
    have he := h X
    rw [(Θ.mem_plus X).mp hX] at he
    have h2 : (2 : ℝ) • W.mkQ X = 0 := by rw [two_smul, add_eq_zero_iff_eq_neg]; exact he
    exact (Submodule.Quotient.mk_eq_zero W).mp
      ((smul_eq_zero.mp h2).resolve_left (by norm_num))
  · rintro rfl X
    rw [← add_eq_zero_iff_eq_neg, ← map_add]
    apply (Submodule.Quotient.mk_eq_zero _).mpr
    rw [mem_plus, map_add, Θ.tangent_involutive, add_comm]

/-- Coordinates on the quotient of the Lie algebra by its fixed subspace. -/
def quotientModel : (G.Lie ⧸ Θ.plus) ≃ₗ[ℝ] Θ.minus :=
  Θ.plus.quotientEquivOfIsCompl Θ.minus Θ.isCompl

@[simp] theorem quotientModel_mk_minus (X : Θ.minus) :
    Θ.quotientModel (Θ.plus.mkQ X) = X :=
  Submodule.quotientEquivOfIsCompl_apply_mk_right Θ.isCompl X

theorem quotientModel_mk (X : G.Lie) :
    (Θ.quotientModel (Θ.plus.mkQ X) : G.Lie) = (2⁻¹ : ℝ) • (X - Θ.tangent X) := by
  obtain ⟨⟨Y, Z⟩, he, _⟩ := Θ.existsUnique_add X
  change (Y : G.Lie) + (Z : G.Lie) = X at he
  have hY : Θ.plus.mkQ Y = 0 := (Submodule.Quotient.mk_eq_zero _).mpr Y.property
  rw [← he, map_add, hY, zero_add, Θ.quotientModel_mk_minus, map_add,
    (Θ.mem_plus _).mp Y.property, (Θ.mem_minus _).mp Z.property, add_sub_add_left_eq_sub,
    sub_neg_eq_add, ← two_smul ℝ, inv_smul_smul₀ (by norm_num : (2 : ℝ) ≠ 0)]

/-- The isotropy representation, defined on every component of the fixed group. -/
def isotropy : Representation ℝ Θ.fixed (G.Lie ⧸ Θ.plus) where
  toFun g := Θ.plus.mapQ Θ.plus (adjoint (g : G.Carrier)).toLinearMap
    (fun _ hX ↦ Θ.adjoint_mem_eigenspace g.property hX)
  map_one' := by
    apply LinearMap.ext
    intro x
    obtain ⟨X, rfl⟩ := Submodule.Quotient.mk_surjective _ x
    change Θ.plus.mkQ (adjoint (1 : G.Carrier) X) = Θ.plus.mkQ X
    rw [adjoint_one]
  map_mul' := by
    intro g h
    apply LinearMap.ext
    intro x
    obtain ⟨X, rfl⟩ := Submodule.Quotient.mk_surjective _ x
    exact congrArg Θ.plus.mkQ (adjoint_mul (g : G.Carrier) (h : G.Carrier) X)

theorem quotientModel_isotropy (g : Θ.fixed) (u : G.Lie ⧸ Θ.plus) :
    (Θ.quotientModel (Θ.isotropy g u) : G.Lie) = adjoint (g : G.Carrier) (Θ.quotientModel u) := by
  obtain ⟨X, rfl⟩ := Submodule.Quotient.mk_surjective _ u
  change (Θ.quotientModel (Θ.plus.mkQ (adjoint (g : G.Carrier) X)) : G.Lie) =
    adjoint (g : G.Carrier) (Θ.quotientModel (Θ.plus.mkQ X))
  rw [Θ.quotientModel_mk, Θ.quotientModel_mk, Θ.tangent_adjoint,
    (Θ.mem_fixed _).mp g.property, map_smul, map_sub]

/-- Pull the restriction to the negative eigenspace back to the linear quotient. -/
def quotientForm (B : LinearMap.BilinForm ℝ G.Lie) :
    LinearMap.BilinForm ℝ (G.Lie ⧸ Θ.plus) :=
  (B.restrict Θ.minus).compl₁₂ Θ.quotientModel.toLinearMap Θ.quotientModel.toLinearMap

theorem quotientForm_apply (B : LinearMap.BilinForm ℝ G.Lie) (u v : G.Lie ⧸ Θ.plus) :
    Θ.quotientForm B u v = B (Θ.quotientModel u) (Θ.quotientModel v) := rfl

variable {Θ} {B : LinearMap.BilinForm ℝ G.Lie} (hB : Θ.CompatibleForm B)

include hB in
theorem quotientForm_symmetric : (Θ.quotientForm B).IsSymm :=
  ⟨fun u v ↦ hB.symmetric.eq (Θ.quotientModel u) (Θ.quotientModel v)⟩

include hB in
theorem quotientForm_positive : (Θ.quotientForm B).toQuadraticMap.PosDef := by
  intro u hu
  refine hB.positive_on_minus (Θ.quotientModel u).property ?_
  intro he
  apply hu
  apply Θ.quotientModel.injective
  rw [map_zero]
  exact Subtype.ext he

include hB in
theorem quotientForm_isotropy (g : Θ.fixed) (u v : G.Lie ⧸ Θ.plus) :
    Θ.quotientForm B (Θ.isotropy g u) (Θ.isotropy g v) = Θ.quotientForm B u v := by
  rw [quotientForm_apply, quotientForm_apply, Θ.quotientModel_isotropy,
    Θ.quotientModel_isotropy, hB.adjoint_invariant]

end RealCoveringGroup.Groups.RealLieGroup.SmoothInvolution
end
