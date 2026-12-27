module

public import RealCoveringGroup.Groups.ReductiveLieAlgebra
public import Mathlib.Geometry.Manifold.GroupLieAlgebra
public import Mathlib.Geometry.Manifold.LocalDiffeomorph
public import Mathlib.Topology.Algebra.Group.Subgroup
public import Mathlib.Topology.Covering.Basic
public import Mathlib.GroupTheory.Commutator.Basic
public import Mathlib.RepresentationTheory.Basic

/-!
# The ambient group for distribution characters

G-lie, G-characterScope, G-class and G-cover. Each global hypothesis is
available separately. There is no chosen Cartan involution or polar map.
-/

@[expose] public section

noncomputable section

namespace RealCoveringGroup.Groups

open scoped Manifold ContDiff

universe u v

/-- A boundaryless finite-dimensional Hausdorff second countable real Lie group. -/
structure RealLieGroup where
  Model : Type u
  [add : NormedAddCommGroup Model]
  [real : NormedSpace ℝ Model]
  [finite : FiniteDimensional ℝ Model]
  Carrier : Type v
  [group : Group Carrier]
  [topology : TopologicalSpace Carrier]
  [hausdorff : T2Space Carrier]
  [countable : SecondCountableTopology Carrier]
  [atlas : ChartedSpace Model Carrier]
  [smooth : LieGroup 𝓘(ℝ, Model) ∞ Carrier]

namespace RealLieGroup

attribute [instance] add real finite group topology hausdorff countable atlas smooth

variable (G : RealLieGroup)

instance : IsTopologicalGroup G.Carrier := topologicalGroup_of_lieGroup 𝓘(ℝ, G.Model) ∞

/-- Smooth real multiplication and inversion give the three derivatives
used in Mathlib's construction of the tangent Lie bracket. -/
scoped instance realMinSmoothness : ENat.LEInfty (minSmoothness ℝ 3) :=
  ⟨by rw [minSmoothness_of_isRCLikeNormedField]; simp⟩

abbrev Lie := GroupLieAlgebra 𝓘(ℝ, G.Model) G.Carrier

abbrev LieC := Complexified G.Lie

def IsReductive : Prop := IsReductiveLieAlgebra ℝ G.Lie

def IsConnected : Prop := ConnectedSpace G.Carrier

def HasFiniteComponents : Prop := Finite (ConnectedComponents G.Carrier)

/-- Linearity of the group, with the topology of the given carrier. -/
def IsLinear : Prop :=
  ∃ (n : ℕ) (ρ : Representation ℝ G.Carrier (Fin n → ℝ)),
    Function.Injective ρ ∧
    Continuous (fun p : G.Carrier × (Fin n → ℝ) => ρ p.1 p.2)

def connectedDerived : Subgroup G.Carrier :=
  let H := Subgroup.connectedComponentOfOne G.Carrier
  (commutator H).map H.subtype

def HasFiniteDerivedCenter : Prop := Finite (Subgroup.center G.connectedDerived)

def IsConnectedLinearReductive : Prop := G.IsConnected ∧ G.IsLinear ∧ G.IsReductive

variable {G} {H K : RealLieGroup}

/-- Tangent map at one. Functoriality requires smoothness. -/
def differential (f : G.Carrier →* H.Carrier) : G.Lie →L[ℝ] H.Lie :=
  mfderiv 𝓘(ℝ, G.Model) 𝓘(ℝ, H.Model) (fun x => f x) (1 : G.Carrier)

def adjoint (g : G.Carrier) : G.Lie →L[ℝ] G.Lie :=
  differential (MulAut.conj g).toMonoidHom

theorem conjugation_smooth (g : G.Carrier) :
    ContMDiff 𝓘(ℝ, G.Model) 𝓘(ℝ, G.Model) ∞ (MulAut.conj g).toMonoidHom := by
  change ContMDiff _ _ _ (fun x => g * x * g⁻¹)
  exact (contMDiff_const.mul contMDiff_id).mul contMDiff_const

theorem differential_comp (f : G.Carrier →* H.Carrier) (g : H.Carrier →* K.Carrier)
    (hf : ContMDiff 𝓘(ℝ, G.Model) 𝓘(ℝ, H.Model) ∞ f)
    (hg : ContMDiff 𝓘(ℝ, H.Model) 𝓘(ℝ, K.Model) ∞ g) (X : G.Lie) :
    differential (g.comp f) X = differential g (differential f X) :=
  mfderiv_comp_apply_of_eq (x := (1 : G.Carrier)) (f := f) (g := g)
    (hg.mdifferentiable (by simp) 1) (hf.mdifferentiable (by simp) 1) (map_one f) X

theorem adjoint_mul (g h : G.Carrier) (X : G.Lie) :
    adjoint (g * h) X = adjoint g (adjoint h X) := by
  rw [adjoint, map_mul]
  exact differential_comp _ _ (conjugation_smooth h) (conjugation_smooth g) X

theorem differential_adjoint (f : G.Carrier →* H.Carrier)
    (hf : ContMDiff 𝓘(ℝ, G.Model) 𝓘(ℝ, H.Model) ∞ f) (g : G.Carrier) (X : G.Lie) :
    differential f (adjoint g X) = adjoint (f g) (differential f X) := by
  have h : f.comp (MulAut.conj g).toMonoidHom =
      (MulAut.conj (f g)).toMonoidHom.comp f := by
    ext x
    simp
  unfold adjoint
  rw [← differential_comp _ _ (conjugation_smooth g) hf X, h]
  exact differential_comp _ _ hf (conjugation_smooth (f g)) X

def complexAdjoint (g : G.Carrier) : Module.End ℂ G.LieC :=
  (adjoint g).toLinearMap.baseChange ℂ

/-- Test the exponential series against all complex linear functionals.
In finite dimension this avoids choosing a norm on the complexification. -/
def IsAdExponential (T : Module.End ℂ G.LieC) : Prop :=
  ∃ X : G.LieC, ∀ (Y : G.LieC) (l : G.LieC →ₗ[ℂ] ℂ),
    HasSum (fun n : ℕ => l (((LieModule.toEnd ℂ G.LieC G.LieC X) ^ n) Y) /
      (n.factorial : ℂ)) (l (T Y))

variable (G)

def HasInnerAdjoint : Prop :=
  ∀ g : G.Carrier, complexAdjoint g ∈ Submonoid.closure
    {T : Module.End ℂ G.LieC | IsAdExponential T}

/-- Harish-Chandra class in the convention of G-class. -/
def HarishChandraClass : Prop :=
  G.IsReductive ∧ G.HasFiniteComponents ∧ G.HasInnerAdjoint ∧ G.HasFiniteDerivedCenter

theorem HarishChandraClass.reductive {G : RealLieGroup} (h : G.HarishChandraClass) :
    G.IsReductive := h.1

theorem IsReductive.split {G : RealLieGroup} (h : G.IsReductive) (X : G.Lie) :
    ∃ Z ∈ LieAlgebra.center ℝ G.Lie, ∃ Y ∈ derived ℝ G.Lie, Z + Y = X :=
  derived_decomposition h X

/-- A covering Lie homomorphism. Centrality and the degree are extra predicates. -/
structure LieCover (E : RealLieGroup) where
  proj : E.Carrier →* G.Carrier
  onto : Function.Surjective proj
  covering : IsCoveringMap proj
  localSmooth : IsLocalDiffeomorph 𝓘(ℝ, E.Model) 𝓘(ℝ, G.Model) ∞ proj

namespace LieCover
variable {G} {E : RealLieGroup} (p : G.LieCover E)

def IsCentral : Prop := p.proj.ker ≤ Subgroup.center E.Carrier
def HasFiniteKernel : Prop := Finite p.proj.ker

def Splits : Prop :=
  ∃ s : G.Carrier →* E.Carrier, ContMDiff 𝓘(ℝ, G.Model) 𝓘(ℝ, E.Model) ∞ s ∧
    p.proj.comp s = MonoidHom.id G.Carrier

/-- The tangent equivalence supplied by a local diffeomorphism. -/
def tangentEquiv : E.Lie ≃L[ℝ] G.Lie :=
  (p.localSmooth 1).mfderivToContinuousLinearEquiv (by simp)

theorem tangent_apply (X : E.Lie) : p.tangentEquiv X = differential p.proj X := rfl

theorem tangent_adjoint (e : E.Carrier) (X : E.Lie) :
    p.tangentEquiv (adjoint e X) = adjoint (p.proj e) (p.tangentEquiv X) :=
  differential_adjoint p.proj p.localSmooth.contMDiff e X

end LieCover
end RealLieGroup
end RealCoveringGroup.Groups
end
