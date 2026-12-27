module

public import RealCoveringGroup.Groups.CartanInvolution
public import Mathlib.Algebra.Lie.Normalizer
public import Mathlib.Algebra.Lie.Weights.Basic
public import Mathlib.Analysis.InnerProductSpace.JointEigenspace

/-!
# Real restricted weights

S-ordinaryWeights through S-realSpectral. We use ordinary real weight spaces of the
adjoint module, allowing the zero weight and subalgebras that are not maximal. The
simultaneous spectral theorem supplies exhaustion. The bracket rule, independence
and the isomorphism between opposite weight spaces do not require that theorem.
-/

@[expose] public section

noncomputable section

namespace RealCoveringGroup.Groups.RealLieGroup

open scoped Classical

section LieModule

variable {A M : Type*} [LieRing A] [LieAlgebra ℝ A] [AddCommGroup M] [Module ℝ M]
  [LieRingModule A M] [LieModule ℝ A M]

/-- A joint eigenvalue function is linear as soon as its ordinary weight space is nonzero. -/
theorem linear_of_mem_weightSpace {χ : A → ℝ} {X : M} (hX : X ∈ LieModule.weightSpace M χ)
    (hne : X ≠ 0) : ∃ α : A →ₗ[ℝ] ℝ, (α : A → ℝ) = χ := by
  have h := (LieModule.mem_weightSpace χ X).mp hX
  refine ⟨{ toFun := χ, map_add' := ?_, map_smul' := ?_ }, rfl⟩
  · intro Y Z
    apply smul_left_injective ℝ hne
    change χ (Y + Z) • X = (χ Y + χ Z) • X
    rw [← h, add_lie, h, h, add_smul]
  · intro r Y
    apply smul_left_injective ℝ hne
    change χ (r • Y) • X = (r * χ Y) • X
    rw [← h, smul_lie, h, mul_smul]

/-- Give a finite-dimensional real vector space the norm of the specified form only
inside this proof. Neither a norm nor an inner product is installed on the tangent bundle. -/
theorem iSup_weightSpace_eq_top [FiniteDimensional ℝ M] [IsLieAbelian A]
    (B : LinearMap.BilinForm ℝ M) (hs : B.IsSymm) (hp : B.toQuadraticMap.PosDef)
    (hB : ∀ (H : A) (X Y : M), B ⁅H, X⁆ Y = B X ⁅H, Y⁆) :
    (⨆ α : A →ₗ[ℝ] ℝ, (LieModule.weightSpace M α).toSubmodule) = ⊤ := by
  let core : InnerProductSpace.Core ℝ M :=
    { inner := fun X Y ↦ B X Y
      conj_inner_symm := fun X Y ↦ hs.eq Y X
      re_inner_nonneg := hp.nonneg
      add_left := fun X Y Z ↦ by rw [map_add, LinearMap.add_apply]
      smul_left := fun X Y r ↦ by rw [map_smul, LinearMap.smul_apply]; rfl
      definite := hp.anisotropic }
  let : NormedAddCommGroup M := core.toNormedAddCommGroup
  let : InnerProductSpace ℝ M := .ofCore _
  let D := LieModule.toEnd ℝ A M
  have hsym : ∀ H, (D H).IsSymmetric := hB
  have hspan := LinearMap.IsSymmetric.iSup_iInf_eq_top_of_commute hsym
    (fun H K _ ↦ LieModule.commute_toEnd_of_mem_center_left M
      (R := ℝ) (x := H) (fun Y ↦ trivial_lie_zero A A Y H) K)
  apply top_unique
  rw [← hspan]
  refine iSup_le fun χ ↦ ?_
  change (LieModule.weightSpace M χ).toSubmodule ≤ _
  intro X hX
  by_cases hzero : X = 0
  · exact hzero.symm ▸ Submodule.zero_mem _
  obtain ⟨α, rfl⟩ := linear_of_mem_weightSpace (χ := χ) hX hzero
  exact (le_iSup (fun β : A →ₗ[ℝ] ℝ ↦ (LieModule.weightSpace M β).toSubmodule) α) hX

end LieModule

variable {G : RealLieGroup} {A : LieSubalgebra ℝ G.Lie}
  {α β : A →ₗ[ℝ] ℝ} {X Y : G.Lie}

/-- Ordinary real joint eigenspace of the adjoint action. -/
abbrev restrictedWeightSpace (A : LieSubalgebra ℝ G.Lie) (α : A →ₗ[ℝ] ℝ) :
    Submodule ℝ G.Lie :=
  (LieModule.weightSpace G.Lie α).toSubmodule

theorem mem_restrictedWeightSpace :
    X ∈ restrictedWeightSpace A α ↔ ∀ H : A, ⁅(H : G.Lie), X⁆ = α H • X :=
  LieModule.mem_weightSpace α X

theorem mem_zeroWeight :
    X ∈ restrictedWeightSpace A 0 ↔ ∀ H : A, ⁅(H : G.Lie), X⁆ = 0 := by
  simp only [mem_restrictedWeightSpace, LinearMap.zero_apply, zero_smul]

theorem lie_mem_weight_add (hX : X ∈ restrictedWeightSpace A α)
    (hY : Y ∈ restrictedWeightSpace A β) : ⁅X, Y⁆ ∈ restrictedWeightSpace A (α + β) := by
  rw [mem_restrictedWeightSpace] at hX hY ⊢
  intro H
  rw [leibniz_lie, hX, hY, smul_lie, lie_smul, LinearMap.add_apply, add_smul]

/-- Independence holds for any acting Lie subalgebra. -/
theorem restrictedWeightSpace_iSupIndep (A : LieSubalgebra ℝ G.Lie) :
    iSupIndep (restrictedWeightSpace A) := by
  have h := iSupIndep.iInf (κ := fun _ : A ↦ ℝ)
    (fun H : A ↦ (LieModule.toEnd ℝ A G.Lie H).eigenspace)
    (fun _ ↦ Module.End.eigenspaces_iSupIndep _)
  exact h.comp (f := fun α : A →ₗ[ℝ] ℝ ↦ (α : A → ℝ)) DFunLike.coe_injective

theorem finite_restrictedWeights (A : LieSubalgebra ℝ G.Lie) :
    {α : A →ₗ[ℝ] ℝ | restrictedWeightSpace A α ≠ ⊥}.Finite :=
  WellFoundedGT.finite_ne_bot_of_iSupIndep (restrictedWeightSpace_iSupIndep A)

namespace SmoothInvolution

variable (Θ : SmoothInvolution G)

/-- Maximality among Lie subalgebras contained in the negative tangent space.
Each is abelian by the bracket grading. -/
def IsMaximalFlat (A : LieSubalgebra ℝ G.Lie) : Prop :=
  Maximal (fun C : LieSubalgebra ℝ G.Lie ↦ C.toSubmodule ≤ Θ.minus) A

/-- The nonzero weights in the maximal case. This definition imposes no reducedness. -/
def IsRestrictedRoot (A : LieSubalgebra ℝ G.Lie) (α : A →ₗ[ℝ] ℝ) : Prop :=
  Θ.IsMaximalFlat A ∧ α ≠ 0 ∧ restrictedWeightSpace A α ≠ ⊥

theorem exists_isMaximalFlat : ∃ A, Θ.IsMaximalFlat A :=
  exists_maximal_of_wellFoundedGT _ ⟨⊥, by simpa only [LieSubalgebra.bot_toSubmodule] using
    (bot_le : (⊥ : Submodule ℝ G.Lie) ≤ Θ.minus)⟩

theorem abelian_of_le_minus (hA : A.toSubmodule ≤ Θ.minus) : IsLieAbelian A := by
  constructor
  intro H K
  apply Subtype.ext
  exact Θ.lie_eq_zero_of_mem_minus (hA H.2) (hA K.2) (hA (A.lie_mem H.2 K.2))

/-- The negative part of the centralizer is precisely the chosen maximal abelian space. -/
theorem minus_inf_zeroWeight (hA : Θ.IsMaximalFlat A) :
    Θ.minus ⊓ restrictedWeightSpace A 0 = A.toSubmodule := by
  refine le_antisymm ?_ (le_inf hA.1 ?_)
  · rintro X ⟨hX, hX'⟩
    have hN : X ∈ A.normalizer := by
      rw [A.mem_normalizer_iff']
      intro H hH
      rw [mem_zeroWeight.mp hX' ⟨H, hH⟩]
      exact A.zero_mem
    let C : LieSubalgebra ℝ G.Lie :=
      { (Submodule.span ℝ {X} ⊔ A.toSubmodule) with
        lie_mem' := fun hY hZ ↦ LieSubalgebra.lie_mem_sup_of_mem_normalizer hN hY hZ }
    have hC : C.toSubmodule ≤ Θ.minus :=
      sup_le ((Submodule.span_singleton_le_iff_mem _ _).mpr hX) hA.1
    have hac : A ≤ C := (le_sup_right : A.toSubmodule ≤ Submodule.span ℝ {X} ⊔ A.toSubmodule)
    exact hA.2 hC hac (Submodule.mem_sup_left (Submodule.mem_span_singleton_self X))
  · intro X hX
    apply mem_zeroWeight.mpr
    intro H
    exact Θ.lie_eq_zero_of_mem_minus (hA.1 H.2) (hA.1 hX) (hA.1 (A.lie_mem H.2 hX))

theorem tangent_mem_neg_weight (hA : A.toSubmodule ≤ Θ.minus)
    (hX : X ∈ restrictedWeightSpace A α) : Θ.tangent X ∈ restrictedWeightSpace A (-α) := by
  apply mem_restrictedWeightSpace.mpr
  intro H
  have h := congrArg Θ.tangent (mem_restrictedWeightSpace.mp hX H)
  rw [Θ.tangent_lie, (Θ.mem_minus _).mp (hA H.2), neg_lie, map_smul] at h
  rw [LinearMap.neg_apply, neg_smul, ← h, neg_neg]

/-- Restrict the actual differential to the two opposite weight spaces. -/
def oppositeWeightEquiv (hA : A.toSubmodule ≤ Θ.minus) (α : A →ₗ[ℝ] ℝ) :
    restrictedWeightSpace A α ≃ₗ[ℝ] restrictedWeightSpace A (-α) where
  toFun X := ⟨Θ.tangent X, Θ.tangent_mem_neg_weight hA X.2⟩
  invFun X := ⟨Θ.tangent X, by simpa only [neg_neg] using Θ.tangent_mem_neg_weight hA X.2⟩
  left_inv X := Subtype.ext (Θ.tangent_involutive X)
  right_inv X := Subtype.ext (Θ.tangent_involutive X)
  map_add' X Y := Subtype.ext (map_add Θ.tangent _ _)
  map_smul' r X := Subtype.ext (map_smul Θ.tangent r _)

theorem multiplicity_neg (hA : A.toSubmodule ≤ Θ.minus) (α : A →ₗ[ℝ] ℝ) :
    Module.finrank ℝ (restrictedWeightSpace A (-α)) =
      Module.finrank ℝ (restrictedWeightSpace A α) :=
  (Θ.oppositeWeightEquiv hA α).finrank_eq.symm

theorem neg_isRestrictedRoot (hα : Θ.IsRestrictedRoot A α) : Θ.IsRestrictedRoot A (-α) := by
  obtain ⟨X, hX, hne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hα.2.2
  refine ⟨hα.1, neg_ne_zero.mpr hα.2.1, (Submodule.ne_bot_iff _).mpr
    ⟨_, Θ.tangent_mem_neg_weight hα.1.1 hX, ?_⟩⟩
  exact fun h ↦ hne (Θ.tangent_involutive.injective (h.trans (map_zero Θ.tangent).symm))

variable {B : LinearMap.BilinForm ℝ G.Lie}

theorem twist_lie_of_mem_minus (hi : B.lieInvariant G.Lie) {H : G.Lie}
    (hH : H ∈ Θ.minus) (X Y : G.Lie) : Θ.twist B ⁅H, X⁆ Y = Θ.twist B X ⁅H, Y⁆ := by
  rw [Θ.twist_lie hi, (Θ.mem_minus _).mp hH, neg_lie, map_neg, neg_neg]

/-- Orthogonality of distinct weight spaces requires only infinitesimal invariance. -/
theorem twist_weight_orthogonal (hi : B.lieInvariant G.Lie) (hA : A.toSubmodule ≤ Θ.minus)
    (hne : α ≠ β) (hX : X ∈ restrictedWeightSpace A α) (hY : Y ∈ restrictedWeightSpace A β) :
    Θ.twist B X Y = 0 := by
  obtain ⟨H, hH⟩ := Function.ne_iff.mp (show (α : A → ℝ) ≠ β from
    fun h ↦ hne (DFunLike.coe_injective h))
  have he := Θ.twist_lie_of_mem_minus hi (hA H.2) X Y
  rw [mem_restrictedWeightSpace.mp hX H, mem_restrictedWeightSpace.mp hY H, map_smul,
    LinearMap.smul_apply, map_smul, smul_eq_mul, smul_eq_mul] at he
  exact (mul_eq_mul_right_iff.mp he).resolve_left hH

/-- Real orthogonal weight decomposition for any Lie subalgebra in the negative space. -/
theorem restrictedWeightDecomposition (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hA : A.toSubmodule ≤ Θ.minus) : DirectSum.IsInternal (restrictedWeightSpace A) := by
  have := Θ.abelian_of_le_minus hA
  apply DirectSum.isInternal_submodule_of_iSupIndep_of_iSup_eq_top
    (restrictedWeightSpace_iSupIndep A)
  exact iSup_weightSpace_eq_top (A := A) (Θ.twist B) hB.twist_isSymm hB.positive
    (fun H ↦ Θ.twist_lie_of_mem_minus hi (hA H.2))

/-- In the semisimple Cartan case there is no additional hypothesis on a bilinear form. -/
theorem IsSemisimpleCartan.restrictedWeightDecomposition {Θ : SmoothInvolution G}
    (h : Θ.IsSemisimpleCartan) (hA : A.toSubmodule ≤ Θ.minus) :
    DirectSum.IsInternal (restrictedWeightSpace A) :=
  Θ.restrictedWeightDecomposition h.compatibleForm (LieModule.traceForm_lieInvariant ℝ G.Lie G.Lie)
    hA

end SmoothInvolution
end RealCoveringGroup.Groups.RealLieGroup
end
