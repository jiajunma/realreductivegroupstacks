module

public import Mathlib.Algebra.Lie.Semisimple.Basic
public import Mathlib.Algebra.Lie.Solvable
public import Mathlib.Algebra.Lie.BaseChange
public import Mathlib.Analysis.Complex.Basic

/-!
# The Lie algebra used in real character theory

G-characterTangent, G-characterScope and G-derivedSplit. Finite dimension
is supplied by the real Lie group. The decomposition lemmas work over a field.
-/

@[expose] public section

noncomputable section

namespace RealCoveringGroup.Groups

open scoped TensorProduct ComplexConjugate

section Algebra
variable (k L : Type*) [Field k] [LieRing L] [LieAlgebra k L]

abbrev derived : LieIdeal k L := LieAlgebra.derivedSeries k L 1

/-- The two intrinsic ideals split and the derived algebra is semisimple. -/
def IsReductiveLieAlgebra : Prop :=
  IsCompl (LieAlgebra.center k L) (derived k L) ∧
    LieAlgebra.IsSemisimple k (derived k L)

variable {k L}

theorem derived_decomposition (h : IsReductiveLieAlgebra k L) (x : L) :
    ∃ z ∈ LieAlgebra.center k L, ∃ y ∈ derived k L, z + y = x := by
  rw [← LieSubmodule.mem_sup, h.1.sup_eq_top]
  exact LieSubmodule.mem_top _

theorem central_derived_eq_zero (h : IsReductiveLieAlgebra k L) {x : L}
    (hz : x ∈ LieAlgebra.center k L) (hy : x ∈ derived k L) : x = 0 := by
  have hxy : x ∈ LieAlgebra.center k L ⊓ derived k L := ⟨hz, hy⟩
  rw [h.1.inf_eq_bot] at hxy
  exact (LieSubmodule.mem_bot _).mp hxy

theorem derived_unique (h : IsReductiveLieAlgebra k L) {z z' y y' : L}
    (hz : z ∈ LieAlgebra.center k L) (hz' : z' ∈ LieAlgebra.center k L)
    (hy : y ∈ derived k L) (hy' : y' ∈ derived k L)
    (he : z + y = z' + y') : z = z' ∧ y = y' := by
  have he' : z - z' = y' - y := by
    rw [sub_eq_sub_iff_add_eq_add, he, add_comm z']
  have hz0 := (LieAlgebra.center k L).sub_mem hz hz'
  have hd : z - z' ∈ derived k L := he'.symm ▸ (derived k L).sub_mem hy' hy
  have hez := sub_eq_zero.mp (central_derived_eq_zero h hz0 hd)
  exact ⟨hez, add_left_cancel (hez ▸ he)⟩

end Algebra

variable (L : Type*) [LieRing L] [LieAlgebra ℝ L]

abbrev Complexified := ℂ ⊗[ℝ] L

/-- Conjugation on the scalar factor, as a real Lie homomorphism. -/
def conjugation : Complexified L →ₗ⁅ℝ⁆ Complexified L :=
  LieAlgebra.ExtendScalars.map Complex.conjCAE.toAlgHom LieHom.id

@[simp] theorem conjugation_tmul (z : ℂ) (x : L) :
    conjugation L (z ⊗ₜ[ℝ] x) = conj z ⊗ₜ[ℝ] x := rfl

theorem conjugation_involutive : Function.Involutive (conjugation L) := by
  intro x
  induction x using TensorProduct.inductionOn with
  | tmul z v => simp
  | add a b ha hb => simp [ha, hb]

theorem conjugation_smul (z : ℂ) (x : Complexified L) :
    conjugation L (z • x) = conj z • conjugation L x := by
  induction x using TensorProduct.inductionOn with
  | tmul w v =>
    rw [TensorProduct.smul_tmul', conjugation_tmul, conjugation_tmul,
      TensorProduct.smul_tmul', smul_eq_mul, smul_eq_mul, map_mul]
  | add a b ha hb => simp [smul_add, ha, hb]

end RealCoveringGroup.Groups
end
