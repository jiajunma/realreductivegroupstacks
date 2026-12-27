module

public import Mathlib.Algebra.Quandle
public import Mathlib.Topology.Algebra.Group.Subgroup
public import Mathlib.Topology.Algebra.OpenSubgroup
public import Mathlib.Topology.Algebra.ProperAction.Basic
public import Mathlib.Topology.Connected.LocallyConnected
public import Mathlib.Topology.Homeomorph.Lemmas

/-!
# Involutions on homogeneous spaces

S-involutionQuotient through S-reflectionTopology and S-coverReflections. The subgroup
lies in the fixed group pointwise. Only the Lie interpretation of a symmetric pair
requires the subgroup to be open there. No normality, metric or polar map is assumed.
-/

@[expose] public section

namespace RealCoveringGroup.Groups

open QuotientGroup Topology

noncomputable section

/-- A group involution and a subgroup fixed pointwise, as in S-involutionQuotient. -/
structure InvolutionQuotient (G : Type*) [Group G] where
  aut : MulAut G
  involutive : Function.Involutive aut
  H : Subgroup G
  le_fixed : H ≤ aut.toMonoidHom.eqLocus (MonoidHom.id G)

namespace InvolutionQuotient

variable {G : Type*} [Group G] (Q : InvolutionQuotient G)

/-- The full fixed subgroup. Its components govern the fibers of the Cartan map. -/
def fixed : Subgroup G := Q.aut.toMonoidHom.eqLocus (MonoidHom.id G)

@[simp] theorem mem_fixed (g : G) : g ∈ Q.fixed ↔ Q.aut g = g := Iff.rfl

theorem fixed_of_mem {g : G} (hg : g ∈ Q.H) : Q.aut g = g := Q.le_fixed hg

/-- The distinguished coset. -/
def origin : G ⧸ Q.H := QuotientGroup.mk (1 : G)

theorem twisted_eq_iff (g h : G) :
    g * (Q.aut g)⁻¹ = h * (Q.aut h)⁻¹ ↔ g⁻¹ * h ∈ Q.fixed := by
  rw [Q.mem_fixed, map_mul, map_inv, eq_mul_inv_iff_mul_eq, mul_assoc, eq_inv_mul_iff_mul_eq]

/-- The Cartan map to the twisted orbit of the identity in the ambient group. -/
def cartan (x : G ⧸ Q.H) : G :=
  Quotient.liftOn' x (fun g ↦ g * (Q.aut g)⁻¹) fun g h e ↦
    (Q.twisted_eq_iff g h).mpr (Q.le_fixed (leftRel_apply.mp e))

@[simp] theorem cartan_mk (g : G) : Q.cartan (QuotientGroup.mk g) = g * (Q.aut g)⁻¹ := rfl

@[simp] theorem cartan_origin : Q.cartan Q.origin = 1 := by
  rw [origin, cartan_mk, map_one, inv_one, mul_one]

theorem cartan_mk_eq_iff (g h : G) :
    Q.cartan (QuotientGroup.mk g) = Q.cartan (QuotientGroup.mk h) ↔ g⁻¹ * h ∈ Q.fixed :=
  Q.twisted_eq_iff g h

/-- The fibers are exactly those of the natural map to the full fixed-group quotient. -/
theorem cartan_eq_iff (x y : G ⧸ Q.H) :
    Q.cartan x = Q.cartan y ↔
      Subgroup.quotientMapOfLE Q.le_fixed x = Subgroup.quotientMapOfLE Q.le_fixed y := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  obtain ⟨h, rfl⟩ := mk_surjective y
  rw [Q.cartan_mk_eq_iff, Subgroup.quotientMapOfLE_apply_mk,
    Subgroup.quotientMapOfLE_apply_mk, QuotientGroup.eq, fixed]

/-- S-cartanFibers. The Cartan map detects every point exactly for the full fixed group. -/
theorem cartan_injective_iff : Function.Injective Q.cartan ↔ Q.H = Q.fixed := by
  constructor
  · intro hi
    refine le_antisymm Q.le_fixed ?_
    intro g hg
    have e := hi ((Q.cartan_mk_eq_iff 1 g).mpr (by simpa only [inv_one, one_mul] using hg))
    simpa only [inv_one, one_mul] using (QuotientGroup.eq.mp e)
  · intro he x y
    obtain ⟨g, rfl⟩ := mk_surjective x
    obtain ⟨h, rfl⟩ := mk_surjective y
    rw [Q.cartan_mk_eq_iff, QuotientGroup.eq, he]
    exact id

/-- Equivariance for left translation on the domain and twisted conjugation on the target. -/
theorem cartan_smul (a : G) (x : G ⧸ Q.H) :
    Q.cartan (a • x) = a * Q.cartan x * (Q.aut a)⁻¹ := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  rw [MulAction.Quotient.smul_mk, smul_eq_mul, cartan_mk, cartan_mk, map_mul, mul_inv_rev]
  simp only [mul_assoc]

theorem aut_cartan (x : G ⧸ Q.H) : Q.aut (Q.cartan x) = (Q.cartan x)⁻¹ := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  rw [cartan_mk, map_mul, map_inv, Q.involutive g, mul_inv_rev, inv_inv]

/-- The automorphism induced on left cosets. -/
def originReflection : G ⧸ Q.H → G ⧸ Q.H :=
  Quotient.map' Q.aut fun g h e ↦ by
    have hmem := leftRel_apply.mp e
    apply leftRel_apply.mpr
    rw [← map_inv, ← map_mul, Q.fixed_of_mem hmem]
    exact hmem

@[simp] theorem originReflection_mk (g : G) :
    Q.originReflection (QuotientGroup.mk g) = QuotientGroup.mk (Q.aut g) := rfl

theorem originReflection_involutive : Function.Involutive Q.originReflection := by
  intro x
  obtain ⟨g, rfl⟩ := mk_surjective x
  rw [originReflection_mk, originReflection_mk, Q.involutive g]

theorem originReflection_smul (a : G) (x : G ⧸ Q.H) :
    Q.originReflection (a • x) = Q.aut a • Q.originReflection x := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  simp only [MulAction.Quotient.smul_mk, smul_eq_mul, originReflection_mk, map_mul]

theorem cartan_originReflection (x : G ⧸ Q.H) :
    Q.cartan (Q.originReflection x) = (Q.cartan x)⁻¹ := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  rw [originReflection_mk, cartan_mk, cartan_mk, Q.involutive g, mul_inv_rev, inv_inv]

/-- Reflection at a variable point. No choice of a coset representative is used. -/
def reflection (x y : G ⧸ Q.H) : G ⧸ Q.H := Q.cartan x • Q.originReflection y

theorem reflection_mk (g h : G) :
    Q.reflection (QuotientGroup.mk g) (QuotientGroup.mk h) =
      QuotientGroup.mk (g * Q.aut (g⁻¹ * h)) := by
  rw [reflection, cartan_mk, originReflection_mk, MulAction.Quotient.smul_mk, smul_eq_mul,
    map_mul, map_inv, mul_assoc]

theorem reflection_origin (x : G ⧸ Q.H) : Q.reflection Q.origin x = Q.originReflection x := by
  rw [reflection, cartan_origin, one_smul]

theorem reflection_smul (a : G) (x y : G ⧸ Q.H) :
    Q.reflection (a • x) (a • y) = a • Q.reflection x y := by
  rw [reflection, reflection, cartan_smul, originReflection_smul, ← mul_smul,
    inv_mul_cancel_right, mul_smul]

theorem reflection_conjugate (g : G) (y : G ⧸ Q.H) :
    Q.reflection (QuotientGroup.mk g) y = g • Q.originReflection (g⁻¹ • y) := by
  rw [reflection, cartan_mk, originReflection_smul, map_inv, mul_smul]

@[simp] theorem reflection_self (x : G ⧸ Q.H) : Q.reflection x x = x := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  rw [reflection_mk, inv_mul_cancel, map_one, mul_one]

theorem reflection_reflection (x y z : G ⧸ Q.H) :
    Q.reflection x (Q.reflection y z) = (Q.cartan x * (Q.cartan y)⁻¹) • z := by
  simp only [reflection, originReflection_smul, aut_cartan, Q.originReflection_involutive z,
    mul_smul]

theorem reflection_involutive (x : G ⧸ Q.H) : Function.Involutive (Q.reflection x) := by
  intro y
  rw [reflection_reflection, mul_inv_cancel, one_smul]

theorem cartan_reflection (x y : G ⧸ Q.H) :
    Q.cartan (Q.reflection x y) = Q.cartan x * (Q.cartan y)⁻¹ * Q.cartan x := by
  rw [reflection, cartan_smul, cartan_originReflection, aut_cartan, inv_inv]

theorem originReflection_reflection (x y : G ⧸ Q.H) :
    Q.originReflection (Q.reflection x y) =
      Q.reflection (Q.originReflection x) (Q.originReflection y) := by
  rw [reflection, reflection, originReflection_smul, aut_cartan, cartan_originReflection]

theorem reflection_self_distrib (x y z : G ⧸ Q.H) :
    Q.reflection x (Q.reflection y z) = Q.reflection (Q.reflection x y) (Q.reflection x z) := by
  change Q.cartan x • Q.originReflection (Q.reflection y z) =
    Q.reflection (Q.cartan x • Q.originReflection y) (Q.cartan x • Q.originReflection z)
  rw [originReflection_reflection, reflection_smul]

/-- S-pointReflection. Use locally, since different involutions can have the same subgroup. -/
@[instance_reducible] def quandle : Quandle (G ⧸ Q.H) where
  act := Q.reflection
  self_distrib := fun {x y z} ↦ Q.reflection_self_distrib x y z
  invAct := Q.reflection
  left_inv x := Q.reflection_involutive x
  right_inv x := Q.reflection_involutive x
  fix := fun {x} ↦ Q.reflection_self x

/-- The subgroup generated by Cartan values, before dividing out ineffective elements. -/
def transvections : Subgroup G := Subgroup.closure (Set.range Q.cartan)

theorem cartan_mem_transvections (x : G ⧸ Q.H) : Q.cartan x ∈ Q.transvections :=
  Subgroup.subset_closure (Set.mem_range_self x)

/-- S-transvections. Ordinary conjugation is a product of two twisted translates. -/
theorem transvections_normal : Q.transvections.Normal where
  conj_mem n hn a := by
    have hle : Q.transvections ≤ Q.transvections.comap (MulAut.conj a).toMonoidHom := by
      refine (Subgroup.closure_le _).mpr ?_
      rintro _ ⟨x, rfl⟩
      change a * Q.cartan x * a⁻¹ ∈ Q.transvections
      have h := Q.transvections.mul_mem (Q.cartan_mem_transvections (a • x))
        (Q.transvections.inv_mem (Q.cartan_mem_transvections (a • Q.origin)))
      simpa only [cartan_smul, cartan_origin, mul_one, mul_inv_rev, inv_inv, mul_assoc,
        inv_mul_cancel_left] using h
    exact hle hn

/-- The point symmetry as a permutation. -/
def reflectionPerm (x : G ⧸ Q.H) : Equiv.Perm (G ⧸ Q.H) :=
  (Q.reflection_involutive x).toPerm _

theorem reflectionPerm_mul (x y : G ⧸ Q.H) :
    Q.reflectionPerm x * Q.reflectionPerm y =
      MulAction.toPermHom G (G ⧸ Q.H) (Q.cartan x * (Q.cartan y)⁻¹) :=
  Equiv.ext (Q.reflection_reflection x y)

/-- The actual permutations are generated by products of two point symmetries. -/
theorem transvections_image :
    Q.transvections.map (MulAction.toPermHom G (G ⧸ Q.H)) =
      Subgroup.closure {p | ∃ x y, p = Q.reflectionPerm x * Q.reflectionPerm y} := by
  apply le_antisymm
  · rw [transvections, MonoidHom.map_closure]
    refine (Subgroup.closure_le _).mpr ?_
    rintro _ ⟨_, ⟨x, rfl⟩, rfl⟩
    refine Subgroup.subset_closure ⟨x, Q.origin, ?_⟩
    rw [reflectionPerm_mul, cartan_origin, inv_one, mul_one]
  · refine (Subgroup.closure_le _).mpr ?_
    rintro _ ⟨x, y, rfl⟩
    refine ⟨_, Q.transvections.mul_mem (Q.cartan_mem_transvections x)
      (Q.transvections.inv_mem (Q.cartan_mem_transvections y)), ?_⟩
    exact (Q.reflectionPerm_mul x y).symm

/-- Intersecting the ineffective kernel with the transvection subgroup inside the ambient group. -/
theorem transvections_kernel :
    Q.transvections ⊓ (MulAction.toPermHom G (G ⧸ Q.H)).ker =
      Q.transvections ⊓ Q.H.normalCore := by
  rw [Subgroup.normalCore_eq_ker]

section Topology

variable [TopologicalSpace G]

/-- The subgroup is open relative to the full fixed group, as in S-symmetricPair. -/
def IsOpenInFixed : Prop := IsOpen (Q.H.subgroupOf Q.fixed : Set Q.fixed)

theorem continuous_originReflection (hσ : Continuous Q.aut) : Continuous Q.originReflection :=
  (isQuotientMap_mk Q.H).continuous_iff.mpr (continuous_mk.comp hσ)

theorem isClosed_fixed [T2Space G] (hσ : Continuous Q.aut) :
    IsClosed (Q.fixed : Set G) :=
  isClosed_eq hσ continuous_id

variable [IsTopologicalGroup G]

theorem continuous_cartan (hσ : Continuous Q.aut) : Continuous Q.cartan :=
  (isQuotientMap_mk Q.H).continuous_iff.mpr (continuous_id.mul hσ.inv)

/-- S-reflectionTopology. Both the center and the argument may vary. -/
theorem continuous_reflection (hσ : Continuous Q.aut) :
    Continuous (fun p : (G ⧸ Q.H) × (G ⧸ Q.H) ↦ Q.reflection p.1 p.2) :=
  ((Q.continuous_cartan hσ).comp continuous_fst).smul
    ((Q.continuous_originReflection hσ).comp continuous_snd)

/-- Each point symmetry is a self-inverse homeomorphism. -/
def reflectionHomeomorph (hσ : Continuous Q.aut) (x : G ⧸ Q.H) : (G ⧸ Q.H) ≃ₜ (G ⧸ Q.H) where
  toEquiv := Q.reflectionPerm x
  continuous_toFun := (Q.continuous_reflection hσ).comp (continuous_const.prodMk continuous_id)
  continuous_invFun := (Q.continuous_reflection hσ).comp (continuous_const.prodMk continuous_id)

theorem isClosed_of_openInFixed [T2Space G] (hσ : Continuous Q.aut) (h : Q.IsOpenInFixed) :
    IsClosed (Q.H : Set G) := by
  have he : IsClosedEmbedding Q.fixed.subtype :=
    (Q.isClosed_fixed hσ).isClosedEmbedding_subtypeVal
  have hc := (Q.H.subgroupOf Q.fixed).isClosed_of_isOpen h
  have hle : Q.H ≤ Q.fixed := Q.le_fixed
  rwa [he.isClosed_iff_image_isClosed, ← Subgroup.coe_map,
    Subgroup.map_subgroupOf_eq_of_le hle] at hc

theorem hausdorff_of_openInFixed [T2Space G] (hσ : Continuous Q.aut) (h : Q.IsOpenInFixed) :
    T2Space (G ⧸ Q.H) := by
  have : IsClosed (Q.H : Set G) := Q.isClosed_of_openInFixed hσ h
  exact QuotientGroup.instT2Space

/-- The extra fixed-group components indexing the Cartan fibers are discrete. -/
theorem discrete_fixed_cosets (h : Q.IsOpenInFixed) :
    DiscreteTopology (Q.fixed ⧸ Q.H.subgroupOf Q.fixed) :=
  QuotientGroup.discreteTopology h

theorem connectedComponent_le (h : Q.IsOpenInFixed) :
    Subgroup.connectedComponentOfOne Q.fixed ≤ Q.H.subgroupOf Q.fixed := by
  have hc : IsClopen (Q.H.subgroupOf Q.fixed : Set Q.fixed) :=
    ⟨(Q.H.subgroupOf Q.fixed).isClosed_of_isOpen h, h⟩
  exact hc.connectedComponent_subset (Q.H.subgroupOf Q.fixed).one_mem

/-- S-pairTangent, component criterion. Local connectedness is required only of the fixed group. -/
theorem openInFixed_iff [LocallyConnectedSpace Q.fixed] :
    Q.IsOpenInFixed ↔ Subgroup.connectedComponentOfOne Q.fixed ≤ Q.H.subgroupOf Q.fixed :=
  ⟨Q.connectedComponent_le, fun h ↦ Subgroup.isOpen_mono h isOpen_connectedComponent⟩

end Topology

section Cover

variable {E : Type*} [Group E] (p : E →* G)

/-- The map on cosets for the full inverse image of a subgroup. No lifted involution is needed. -/
def coverComparison : E ⧸ Q.H.comap p → G ⧸ Q.H :=
  Quotient.map' p fun g h e ↦ by
    apply leftRel_apply.mpr
    rw [← map_inv, ← map_mul]
    exact leftRel_apply.mp e

@[simp] theorem coverComparison_mk (g : E) :
    Q.coverComparison p (QuotientGroup.mk g) = QuotientGroup.mk (p g) := rfl

theorem coverComparison_smul (g : E) (x : E ⧸ Q.H.comap p) :
    Q.coverComparison p (g • x) = p g • Q.coverComparison p x := by
  obtain ⟨h, rfl⟩ := mk_surjective x
  simp only [MulAction.Quotient.smul_mk, smul_eq_mul, coverComparison_mk, map_mul]

theorem coverComparison_injective : Function.Injective (Q.coverComparison p) := by
  intro x y
  obtain ⟨g, rfl⟩ := mk_surjective x
  obtain ⟨h, rfl⟩ := mk_surjective y
  rw [coverComparison_mk, coverComparison_mk, QuotientGroup.eq, QuotientGroup.eq,
    Subgroup.mem_comap, map_mul, map_inv]
  exact id

theorem coverComparison_bijective (hp : Function.Surjective p) :
    Function.Bijective (Q.coverComparison p) := by
  refine ⟨Q.coverComparison_injective p, ?_⟩
  intro x
  obtain ⟨g, rfl⟩ := mk_surjective x
  obtain ⟨e, rfl⟩ := hp g
  exact ⟨QuotientGroup.mk e, rfl⟩

/-- S-coverReflections. A quotient homomorphism suffices for the topological comparison. -/
theorem coverComparison_homeomorph [TopologicalSpace E] [TopologicalSpace G]
    (hp : IsQuotientMap p) : IsHomeomorph (Q.coverComparison p) := by
  refine isHomeomorph_iff_isQuotientMap_injective.mpr ⟨?_, Q.coverComparison_injective p⟩
  exact (isQuotientMap_mk (Q.H.comap p)).of_comp_isQuotientMap ((isQuotientMap_mk Q.H).comp hp)

variable (τ : MulAut E) (hτ : Function.Involutive τ) (hJ : ∀ e, p e ∈ Q.H → τ e = e)

/-- Cosets upstairs when the given involution fixes the full inverse image pointwise. -/
def preimage : InvolutionQuotient E where
  aut := τ
  involutive := hτ
  H := Q.H.comap p
  le_fixed := fun {e} he ↦ hJ e he

theorem coverComparison_cartan (hpτ : ∀ e, p (τ e) = Q.aut (p e)) (x : E ⧸ Q.H.comap p) :
    p ((Q.preimage p τ hτ hJ).cartan x) = Q.cartan (Q.coverComparison p x) := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  change p (g * (τ g)⁻¹) = p g * (Q.aut (p g))⁻¹
  rw [map_mul, map_inv, hpτ]

theorem coverComparison_reflection (hpτ : ∀ e, p (τ e) = Q.aut (p e))
    (x y : E ⧸ Q.H.comap p) :
    Q.coverComparison p ((Q.preimage p τ hτ hJ).reflection x y) =
      Q.reflection (Q.coverComparison p x) (Q.coverComparison p y) := by
  obtain ⟨g, rfl⟩ := mk_surjective x
  obtain ⟨h, rfl⟩ := mk_surjective y
  change (QuotientGroup.mk (p (g * (τ g)⁻¹ * τ h)) : G ⧸ Q.H) =
    QuotientGroup.mk (p g * (Q.aut (p g))⁻¹ * Q.aut (p h))
  rw [map_mul, map_mul, map_inv, hpτ, hpτ]

end Cover
end InvolutionQuotient
end
end RealCoveringGroup.Groups
