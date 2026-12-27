module

public import RealCoveringGroup.Groups.RestrictedWeights
public import Mathlib.Algebra.Lie.Sl2
public import Mathlib.Analysis.Real.Sqrt
public import Mathlib.LinearAlgebra.Eigenspace.Minpoly
public import Mathlib.LinearAlgebra.Reflection
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-!
# Real rank-one triples and restricted Cartan integers

S-rootNormal through S-realProportional. We work directly in the real adjoint module.
The raising and lowering argument only uses ordinary weight spaces and permits
nonreduced restricted root systems and multiplicities greater than one.
-/

@[expose] public section

noncomputable section

namespace RealCoveringGroup.Groups.RealLieGroup

variable {G : RealLieGroup} {A : LieSubalgebra ℝ G.Lie} {α β : A →ₗ[ℝ] ℝ}
  {X E F : G.Lie} {H : A} {B : LinearMap.BilinForm ℝ G.Lie}

namespace SmoothInvolution

variable (Θ : SmoothInvolution G)

/-- For a maximal abelian subspace in the negative space the rank-one bracket belongs to it. -/
theorem rootNormal_mem (hA : Θ.IsMaximalFlat A) (hX : X ∈ restrictedWeightSpace A α) :
    ⁅X, -Θ.tangent X⁆ ∈ A := by
  change ⁅X, -Θ.tangent X⁆ ∈ A.toSubmodule
  rw [← Θ.minus_inf_zeroWeight hA, Submodule.mem_inf]
  constructor
  · rw [Θ.mem_minus, Θ.tangent_lie, map_neg, Θ.tangent_involutive, lie_neg, lie_neg,
      neg_neg, lie_skew]
  · have hY := (restrictedWeightSpace A (-α)).neg_mem (Θ.tangent_mem_neg_weight hA.1 hX)
    simpa only [add_neg_cancel] using lie_mem_weight_add hX hY

theorem rootNormal_pairing (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hX : X ∈ restrictedWeightSpace A α) (U : A) :
    B ⁅X, -Θ.tangent X⁆ U = α U * Θ.twist B X X := by
  rw [hi, ← lie_skew X (U : G.Lie), mem_restrictedWeightSpace.mp hX U, map_neg (B (-Θ.tangent X)),
    neg_neg, map_smul, smul_eq_mul, hB.symmetric.eq (-Θ.tangent X) X, map_neg, Θ.twist_apply]

/-- The sign convention for the second root vector makes the unnormalized pairing positive. -/
theorem rootNormal_pos (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hα : Θ.IsRestrictedRoot A α) (hX : X ∈ restrictedWeightSpace A α) (hne : X ≠ 0) :
    0 < α ⟨⁅X, -Θ.tangent X⁆, Θ.rootNormal_mem hα.1 hX⟩ := by
  let T : A := ⟨⁅X, -Θ.tangent X⁆, Θ.rootNormal_mem hα.1 hX⟩
  have hp : 0 < Θ.twist B X X := hB.positive X hne
  have ht : ⁅X, -Θ.tangent X⁆ ≠ 0 := by
    intro hz
    apply hα.2.1
    ext U
    have h := Θ.rootNormal_pairing hB hi hX U
    rw [hz, map_zero, LinearMap.zero_apply] at h
    exact (mul_eq_zero.mp h.symm).resolve_right hp.ne'
  change 0 < α T
  apply pos_of_mul_pos_left _ hp.le
  rw [← Θ.rootNormal_pairing hB hi hX T]
  exact hB.positive_on_minus (hα.1.1 T.2) ht

/-- The same positive factor on both real vectors gives an actual Mathlib triple. -/
theorem exists_restrictedTriple (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hα : Θ.IsRestrictedRoot A α) (hX : X ∈ restrictedWeightSpace A α) (hne : X ≠ 0) :
    ∃ c : ℝ, 0 < c ∧ ∃ H : A, α H = 2 ∧
      IsSl2Triple (H : G.Lie) (c • X) (-Θ.tangent (c • X)) := by
  let T : A := ⟨⁅X, -Θ.tangent X⁆, Θ.rootNormal_mem hα.1 hX⟩
  have hp : 0 < α T := Θ.rootNormal_pos hB hi hα hX hne
  let c := Real.sqrt (2 / α T)
  have hd : 0 < 2 / α T := div_pos zero_lt_two hp
  let H : A := c ^ 2 • T
  have hH : α H = 2 := by
    dsimp only [H, c]
    rw [map_smul, smul_eq_mul, Real.sq_sqrt hd.le, div_mul_cancel₀ _ hp.ne']
  have hE := (restrictedWeightSpace A α).smul_mem c hX
  have hF := (restrictedWeightSpace A (-α)).neg_mem (Θ.tangent_mem_neg_weight hα.1.1 hE)
  refine ⟨c, Real.sqrt_pos.mpr hd, H, hH, ?_, ?_, ?_, ?_⟩
  · intro hz
    have : H = 0 := Subtype.ext hz
    rw [this, map_zero] at hH
    exact two_ne_zero hH.symm
  · change ⁅c • X, -Θ.tangent (c • X)⁆ = c ^ 2 • ⁅X, -Θ.tangent X⁆
    rw [map_smul, ← smul_neg, smul_lie, lie_smul, smul_smul, sq]
  · rw [mem_restrictedWeightSpace.mp hE H, hH, two_smul, two_smul]
  · rw [mem_restrictedWeightSpace.mp hF H, LinearMap.neg_apply, hH, neg_smul, two_smul, two_smul]

/-- Choose a nonzero root vector, retaining the eigenspace hypotheses for both operators. -/
theorem exists_normalizedTriple (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hα : Θ.IsRestrictedRoot A α) :
    ∃ (H : A) (E F : G.Lie), α H = 2 ∧ IsSl2Triple (H : G.Lie) E F ∧
      E ∈ restrictedWeightSpace A α ∧ F ∈ restrictedWeightSpace A (-α) := by
  obtain ⟨X, hX, hne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hα.2.2
  obtain ⟨c, _, H, hH, hT⟩ := Θ.exists_restrictedTriple hB hi hα hX hne
  have hE := (restrictedWeightSpace A α).smul_mem c hX
  exact ⟨H, _, _, hH, hT, hE, (restrictedWeightSpace A (-α)).neg_mem
    (Θ.tangent_mem_neg_weight hα.1.1 hE)⟩

end SmoothInvolution

section FiniteModule

variable {k L M : Type*} [Field k] [CharZero k] [LieRing L] [LieAlgebra k L]
  [AddCommGroup M] [Module k M] [LieRingModule L M] [LieModule k L M]
  [FiniteDimensional k M] {h e f : L} {μ : k}

/-- An existing eigenvalue of the diagonal element in any finite module is integral.
The ground field need not be algebraically closed. -/
theorem sl2Eigenvalue_integral (hT : IsSl2Triple h e f)
    (hμ : (LieModule.toEnd k L M h).HasEigenvalue μ) : ∃ z : ℤ, μ = z := by
  obtain ⟨v, hv⟩ := hμ.exists_hasEigenvector
  let w (n : ℕ) := (LieModule.toEnd k L M e ^ n) v
  let weightAt (n : ℕ) := μ + 2 * n
  have hw (n : ℕ) : ⁅h, w n⁆ = weightAt n • w n := hT.lie_h_pow_toEnd_e hv.apply_eq_smul n
  have hz : ∃ n, w n = 0 := by
    by_contra! hn
    have hinj : Function.Injective weightAt := by
      intro i j hij
      exact Nat.cast_injective (R := k) (mul_left_cancel₀ two_ne_zero (add_left_cancel hij))
    apply Set.infinite_range_of_injective hinj
    apply (LieModule.toEnd k L M h).finite_hasEigenvalue.subset
    rintro _ ⟨n, rfl⟩
    exact Module.End.hasEigenvalue_of_hasEigenvector
      ⟨Module.End.mem_eigenspace_iff.mpr (hw n), hn n⟩
  obtain ⟨n, hn, hn'⟩ := Nat.exists_not_and_succ_of_not_zero_of_exists
    (show w 0 ≠ 0 by simpa [w] using hv.2) hz
  have hp : hT.HasPrimitiveVectorWith (w n) (weightAt n) :=
    ⟨hn, hw n, by simpa only [w, pow_succ', mul_apply_eq_comp, LieModule.toEnd_apply_apply]
      using hn'⟩
  obtain ⟨m, hm⟩ := hp.exists_nat
  refine ⟨(m : ℤ) - 2 * n, ?_⟩
  rw [Int.cast_sub, Int.cast_natCast, Int.cast_mul, Int.cast_ofNat, Int.cast_natCast]
  exact eq_sub_iff_add_eq.mpr hm

/-- Passing from a nonzero generalized eigenspace to an eigenvector does not change the scalar. -/
theorem sl2GenEigenvalue_integral (hT : IsSl2Triple h e f) {r : ℕ}
    (hμ : (LieModule.toEnd k L M h).HasGenEigenvalue μ r) : ∃ z : ℤ, μ = z :=
  sl2Eigenvalue_integral hT (Module.End.hasEigenvalue_of_hasGenEigenvalue hμ)

end FiniteModule

/-- A highest vector can be taken from the last occupied space along the positive string. -/
theorem exists_restrictedPrimitive (hT : IsSl2Triple (H : G.Lie) E F)
    (hH : α H = 2) (hE : E ∈ restrictedWeightSpace A α) (hβ : restrictedWeightSpace A β ≠ ⊥) :
    ∃ (n : ℕ) (X : G.Lie), X ∈ restrictedWeightSpace A (β + (n : ℝ) • α) ∧
      hT.HasPrimitiveVectorWith X (β H + (n : ℝ) * 2) := by
  let γ (n : ℕ) := β + (n : ℝ) • α
  have ha : α ≠ 0 := by
    intro h
    rw [h, LinearMap.zero_apply] at hH
    exact two_ne_zero hH.symm
  have hinj : Function.Injective γ := by
    intro n m h
    exact Nat.cast_injective (R := ℝ) (smul_left_injective ℝ ha (add_left_cancel h))
  have hf : {n : ℕ | restrictedWeightSpace A (γ n) ≠ ⊥}.Finite :=
    (finite_restrictedWeights A).preimage hinj.injOn
  obtain ⟨n, hn, hmax⟩ := hf.exists_maximal ⟨0, by simpa [γ] using hβ⟩
  have htop : restrictedWeightSpace A (γ (n + 1)) = ⊥ := by
    by_contra hc
    exact (Nat.not_succ_le_self n) (hmax hc (Nat.le_succ n))
  obtain ⟨X, hX, hne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot
    (show restrictedWeightSpace A (γ n) ≠ ⊥ from hn)
  refine ⟨n, X, hX, hne, ?_, ?_⟩
  · simpa only [γ, LinearMap.add_apply, LinearMap.smul_apply, smul_eq_mul, hH] using
      mem_restrictedWeightSpace.mp hX H
  · have hstep : α + γ n = γ (n + 1) := by
      simp only [γ, Nat.cast_add, Nat.cast_one, add_smul, one_smul]
      ac_rfl
    have h := lie_mem_weight_add hE hX
    rwa [hstep, htop, Submodule.mem_bot] at h

/-- The pairing of a real restricted weight with a normalized diagonal element is integral. -/
theorem restrictedWeight_integral (hT : IsSl2Triple (H : G.Lie) E F)
    (hH : α H = 2) (hE : E ∈ restrictedWeightSpace A α) (hβ : restrictedWeightSpace A β ≠ ⊥) :
    ∃ z : ℤ, β H = z := by
  obtain ⟨n, _, _, hp⟩ := exists_restrictedPrimitive hT hH hE hβ
  obtain ⟨m, hm⟩ := hp.exists_nat
  refine ⟨(m : ℤ) - n * 2, ?_⟩
  rw [Int.cast_sub, Int.cast_natCast, Int.cast_mul, Int.cast_natCast, Int.cast_ofNat]
  exact eq_sub_iff_add_eq.mpr hm

/-- The root reflection on the real dual of the chosen subalgebra. -/
abbrev restrictedReflection (hH : α H = 2) : (A →ₗ[ℝ] ℝ) ≃ₗ[ℝ] (A →ₗ[ℝ] ℝ) :=
  Module.reflection (x := α) (f := Module.Dual.eval ℝ A H) hH

theorem restrictedReflection_apply (hH : α H = 2) (β : A →ₗ[ℝ] ℝ) :
    restrictedReflection hH β = β - β H • α :=
  Module.reflection_apply β (f := Module.Dual.eval ℝ A H) hH

/-- Lowering a vector decreases the full restricted weight, not just its value on the coroot. -/
theorem lower_mem_weight (hF : F ∈ restrictedWeightSpace A (-α))
    (hX : X ∈ restrictedWeightSpace A β) (n : ℕ) :
    (LieModule.toEnd ℝ G.Lie G.Lie F ^ n) X ∈ restrictedWeightSpace A (β - (n : ℝ) • α) := by
  induction n with
  | zero => simpa using hX
  | succ n ih =>
    have hstep : -α + (β - (n : ℝ) • α) = β - ((n + 1 : ℕ) : ℝ) • α := by
      rw [Nat.cast_add, Nat.cast_one, add_smul, one_smul, ← sub_sub, add_comm, sub_eq_add_neg _ α]
    have h := lie_mem_weight_add hF ih
    rw [pow_succ', mul_apply_eq_comp, LieModule.toEnd_apply_apply]
    rwa [hstep] at h

theorem reflectedWeight_ne_bot_of_nonneg (hT : IsSl2Triple (H : G.Lie) E F)
    (hH : α H = 2) (hE : E ∈ restrictedWeightSpace A α) (hF : F ∈ restrictedWeightSpace A (-α))
    (hβ : restrictedWeightSpace A β ≠ ⊥) (hpos : 0 ≤ β H) :
    restrictedWeightSpace A (restrictedReflection hH β) ≠ ⊥ := by
  obtain ⟨n, X, hX, hp⟩ := exists_restrictedPrimitive hT hH hE hβ
  obtain ⟨m, hm⟩ := hp.exists_nat
  have hnm : n ≤ m := by exact_mod_cast (show (n : ℝ) ≤ m by linarith)
  have hne := hp.pow_toEnd_f_ne_zero_of_eq_nat hm (Nat.sub_le m n)
  have hw := lower_mem_weight hF hX (m - n)
  rw [Nat.cast_sub hnm, show (m : ℝ) - n = β H + n by linarith,
    add_smul, add_sub_add_right_eq_sub] at hw
  rw [restrictedReflection_apply]
  exact (Submodule.ne_bot_iff _).mpr ⟨_, hw, hne⟩

namespace SmoothInvolution

variable (Θ : SmoothInvolution G)

/-- Stability under a dual reflection, proved without integrating the triple to a subgroup. -/
theorem reflection_isRestrictedRoot (hT : IsSl2Triple (H : G.Lie) E F)
    (hH : α H = 2) (hE : E ∈ restrictedWeightSpace A α) (hF : F ∈ restrictedWeightSpace A (-α))
    (hβ : Θ.IsRestrictedRoot A β) : Θ.IsRestrictedRoot A (restrictedReflection hH β) := by
  have hpos : ∀ γ, Θ.IsRestrictedRoot A γ → 0 ≤ γ H →
      Θ.IsRestrictedRoot A (restrictedReflection hH γ) := by
    intro γ hγ hg
    refine ⟨hγ.1, ?_, reflectedWeight_ne_bot_of_nonneg hT hH hE hF hγ.2.2 hg⟩
    intro h
    exact hγ.2.1 ((restrictedReflection hH).injective (h.trans (map_zero _).symm))
  rcases le_total 0 (β H) with h | h
  · exact hpos β hβ h
  · have hneg := hpos (-β) (Θ.neg_isRestrictedRoot hβ) (by simpa only [LinearMap.neg_apply,
      neg_nonneg] using h)
    simpa only [map_neg, neg_neg] using Θ.neg_isRestrictedRoot hneg

/-- The integrality test in both orders leaves exactly the positive scales 1/2, 1, 2. -/
theorem restrictedRoot_multiple (hB : Θ.CompatibleForm B) (hi : B.lieInvariant G.Lie)
    (hα : Θ.IsRestrictedRoot A α) {t : ℝ} (ht : 0 < t) (hγ : Θ.IsRestrictedRoot A (t • α)) :
    t = 1 / 2 ∨ t = 1 ∨ t = 2 := by
  obtain ⟨H, E, F, hH, hT, hE, _⟩ := Θ.exists_normalizedTriple hB hi hα
  obtain ⟨K, E', F', hK, hT', hE', _⟩ := Θ.exists_normalizedTriple hB hi hγ
  obtain ⟨m, hm⟩ := restrictedWeight_integral hT hH hE hγ.2.2
  obtain ⟨n, hn⟩ := restrictedWeight_integral hT' hK hE' hα.2.2
  rw [LinearMap.smul_apply, smul_eq_mul, hH] at hm
  rw [LinearMap.smul_apply, smul_eq_mul, hn] at hK
  have hp : (0 : ℝ) < m := hm ▸ mul_pos ht zero_lt_two
  have hmp : 0 < m := by exact_mod_cast hp
  have hmn : m * n = 4 := by
    have h : (m : ℝ) * n = 4 := by rw [← hm, mul_comm t, mul_assoc, hK]; norm_num
    exact_mod_cast h
  have hm4 : m ≤ 4 := Int.le_of_dvd (by decide) ⟨n, hmn.symm⟩
  have hm3 : m ≠ 3 := by
    intro h
    rw [h] at hmn
    omega
  have hc : m = 1 ∨ m = 2 ∨ m = 4 := by omega
  rcases hc with rfl | rfl | rfl
  · left
    norm_num at hm
    linarith
  · right; left
    norm_num at hm
    linarith
  · right; right
    norm_num at hm
    linarith

end SmoothInvolution
end RealCoveringGroup.Groups.RealLieGroup
end
