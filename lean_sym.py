"""Related declarations in the frozen upstream listings, keyed by permanent tag.

Only the named declarations are linked. Scope notes in site_ui distinguish
models of the quotient from differential geometry and harmonic analysis.
"""

LEAN_EXTRA = {
    "S-involutionQuotient": [
        ("SymmetricPair.lean", 27, "InvolutionQuotient"),
        ("SymmetricPair.lean", 38, "fixed"),
        ("SymmetricPair.lean", 45, "origin"),
        ("SymmetricPair.lean", 52, "cartan"),
        ("SymmetricPair.lean", 100, "originReflection"),
        ("SymmetricPair.lean", 126, "reflection"),
    ],
    "S-cartanFibers": [
        ("SymmetricPair.lean", 61, "cartan_mk_eq_iff"),
        ("SymmetricPair.lean", 66, "cartan_eq_iff"),
        ("SymmetricPair.lean", 75, "cartan_injective_iff"),
        ("SymmetricPair.lean", 89, "cartan_smul"),
        ("SymmetricPair.lean", 95, "aut_cartan"),
        ("SymmetricPair.lean", 120, "cartan_originReflection"),
    ],
    "S-pointReflection": [
        ("SymmetricPair.lean", 128, "reflection_mk"),
        ("SymmetricPair.lean", 137, "reflection_smul"),
        ("SymmetricPair.lean", 142, "reflection_conjugate"),
        ("SymmetricPair.lean", 150, "reflection_reflection"),
        ("SymmetricPair.lean", 159, "cartan_reflection"),
        ("SymmetricPair.lean", 175, "quandle"),
    ],
    "S-transvections": [
        ("SymmetricPair.lean", 184, "transvections"),
        ("SymmetricPair.lean", 190, "transvections_normal"),
        ("SymmetricPair.lean", 212, "transvections_image"),
        ("SymmetricPair.lean", 228, "transvections_kernel"),
    ],
    "S-reflectionTopology": [
        ("SymmetricPair.lean", 240, "continuous_originReflection"),
        ("SymmetricPair.lean", 249, "continuous_cartan"),
        ("SymmetricPair.lean", 253, "continuous_reflection"),
        ("SymmetricPair.lean", 259, "reflectionHomeomorph"),
        ("SymmetricPair.lean", 264, "isClosed_of_openInFixed"),
        ("SymmetricPair.lean", 273, "hausdorff_of_openInFixed"),
    ],
    "S-symmetricPair": [
        ("SymmetricSpace.lean", 25, "IsSymmetricPair"),
        ("SymmetricSpace.lean", 29, "quotient"),
        ("SymmetricSpace.lean", 32, "fixed_isSymmetricPair"),
        ("SymmetricPair.lean", 238, "IsOpenInFixed"),
        ("SymmetricPair.lean", 290, "openInFixed_iff"),
    ],
    "S-pairTangent": [
        ("SymmetricPair.lean", 290, "openInFixed_iff"),
        ("SymmetricSpace.lean", 63, "sign_iff"),
        ("SymmetricSpace.lean", 80, "quotientModel"),
        ("SymmetricSpace.lean", 113, "quotientModel_isotropy"),
    ],
    "S-cartanOrbit": [
        ("SymmetricSpace.lean", 42, "cartan_injective"),
        ("SymmetricSpace.lean", 45, "continuous_cartan"),
        ("SymmetricPair.lean", 279, "discrete_fixed_cosets"),
    ],
    "S-coverReflections": [
        ("SymmetricPair.lean", 301, "coverComparison"),
        ("SymmetricPair.lean", 323, "coverComparison_bijective"),
        ("SymmetricPair.lean", 332, "coverComparison_homeomorph"),
        ("SymmetricPair.lean", 340, "preimage"),
        ("SymmetricPair.lean", 346, "coverComparison_cartan"),
        ("SymmetricPair.lean", 352, "coverComparison_reflection"),
    ],
    "S-signCriterion": [
        ("SymmetricSpace.lean", 63, "sign_iff"),
    ],
    "S-quotientModel": [
        ("SymmetricSpace.lean", 80, "quotientModel"),
        ("SymmetricSpace.lean", 87, "quotientModel_mk"),
        ("SymmetricSpace.lean", 97, "isotropy"),
        ("SymmetricSpace.lean", 113, "quotientModel_isotropy"),
    ],
    "S-quotientMetric": [
        ("SymmetricSpace.lean", 122, "quotientForm"),
        ("SymmetricSpace.lean", 132, "quotientForm_symmetric"),
        ("SymmetricSpace.lean", 136, "quotientForm_positive"),
        ("SymmetricSpace.lean", 146, "quotientForm_isotropy"),
    ],
    "S-symmetricSpace": [
        ("SymmetricSpace.lean", 40, "fixedQuotient"),
        ("SymmetricSpace.lean", 80, "quotientModel"),
        ("SymmetricSpace.lean", 122, "quotientForm"),
        ("SymmetricSpace.lean", 146, "quotientForm_isotropy"),
    ],
    "S-root": [
        ("RestrictedWeights.lean", 80, "restrictedWeightSpace"),
        ("RestrictedWeights.lean", 84, "mem_restrictedWeightSpace"),
        ("RestrictedWeights.lean", 116, "IsMaximalFlat"),
        ("RestrictedWeights.lean", 120, "IsRestrictedRoot"),
    ],
    "S-weight": [
        ("RestrictedWeights.lean", 88, "mem_zeroWeight"),
        ("RestrictedWeights.lean", 164, "oppositeWeightEquiv"),
        ("RestrictedWeights.lean", 173, "multiplicity_neg"),
        ("RestrictedWeights.lean", 191, "twist_weight_orthogonal"),
        ("RestrictedWeights.lean", 211, "IsSemisimpleCartan.restrictedWeightDecomposition"),
    ],
    "S-reflect": [
        ("RestrictedTriples.lean", 33, "rootNormal_mem"),
        ("RestrictedTriples.lean", 68, "exists_restrictedTriple"),
    ],
    "S-rootInteger": [
        ("RestrictedTriples.lean", 43, "rootNormal_pairing"),
        ("RestrictedTriples.lean", 93, "exists_normalizedTriple"),
        ("RestrictedTriples.lean", 113, "sl2Eigenvalue_integral"),
        ("RestrictedTriples.lean", 177, "restrictedWeight_integral"),
        ("RestrictedTriples.lean", 242, "restrictedRoot_multiple"),
    ],
    "S-twistedAdjoint": [
        ("RestrictedWeights.lean", 186, "twist_lie_of_mem_minus"),
    ],
    "S-ordinaryWeights": [
        ("RestrictedWeights.lean", 80, "restrictedWeightSpace"),
        ("RestrictedWeights.lean", 84, "mem_restrictedWeightSpace"),
        ("RestrictedWeights.lean", 116, "IsMaximalFlat"),
        ("RestrictedWeights.lean", 120, "IsRestrictedRoot"),
    ],
    "S-maximalMinus": [
        ("RestrictedWeights.lean", 88, "mem_zeroWeight"),
        ("RestrictedWeights.lean", 123, "exists_isMaximalFlat"),
        ("RestrictedWeights.lean", 127, "abelian_of_le_minus"),
        ("RestrictedWeights.lean", 134, "minus_inf_zeroWeight"),
    ],
    "S-weightGrade": [
        ("RestrictedWeights.lean", 92, "lie_mem_weight_add"),
        ("RestrictedWeights.lean", 99, "restrictedWeightSpace_iSupIndep"),
        ("RestrictedWeights.lean", 106, "finite_restrictedWeights"),
        ("RestrictedWeights.lean", 164, "oppositeWeightEquiv"),
        ("RestrictedWeights.lean", 173, "multiplicity_neg"),
    ],
    "S-realSpectral": [
        ("RestrictedWeights.lean", 46, "iSup_weightSpace_eq_top"),
        ("RestrictedWeights.lean", 191, "twist_weight_orthogonal"),
        ("RestrictedWeights.lean", 202, "restrictedWeightDecomposition"),
        ("RestrictedWeights.lean", 211, "IsSemisimpleCartan.restrictedWeightDecomposition"),
    ],
    "S-rootNormal": [
        ("RestrictedTriples.lean", 33, "rootNormal_mem"),
        ("RestrictedTriples.lean", 43, "rootNormal_pairing"),
        ("RestrictedTriples.lean", 50, "rootNormal_pos"),
    ],
    "S-realTriple": [
        ("RestrictedTriples.lean", 68, "exists_restrictedTriple"),
        ("RestrictedTriples.lean", 93, "exists_normalizedTriple"),
    ],
    "S-realInteger": [
        ("RestrictedTriples.lean", 147, "exists_restrictedPrimitive"),
        ("RestrictedTriples.lean", 177, "restrictedWeight_integral"),
    ],
    "S-realReflection": [
        ("RestrictedTriples.lean", 187, "restrictedReflection"),
        ("RestrictedTriples.lean", 190, "restrictedReflection_apply"),
        ("RestrictedTriples.lean", 195, "lower_mem_weight"),
        ("RestrictedTriples.lean", 207, "reflectedWeight_ne_bot_of_nonneg"),
        ("RestrictedTriples.lean", 226, "reflection_isRestrictedRoot"),
    ],
    "S-realProportional": [
        ("RestrictedTriples.lean", 242, "restrictedRoot_multiple"),
    ],
    "SX-pair": [
        ("SymmetricSpace.lean", 25, "IsSymmetricPair"),
        ("SymmetricPair.lean", 290, "openInFixed_iff"),
        ("SymmetricSpace.lean", 29, "quotient"),
        ("SymmetricSpace.lean", 80, "quotientModel"),
    ],
    "SX-cover": [
        ("SymmetricPair.lean", 307, "coverComparison_mk"),
        ("SymmetricPair.lean", 310, "coverComparison_smul"),
        ("SymmetricSpace.lean", 58, "coverComparison"),
    ],
}
