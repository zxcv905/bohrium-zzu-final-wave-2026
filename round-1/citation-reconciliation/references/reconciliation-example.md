# Reconciliation example and invariants

Entire example is synthetic. Input manuscript: “Method X is defined in [8]. The measured constraint is described in [3, 8].” Library: original item8 = fictitious Author A, 2024, “Definition of X”, DOI10.9999/synthetic-x; original item3 = fictitious Author B, 2025, “Constraint measurement”, no DOI supplied. Another item12 has the same verified DOI/title/authors as item8 and is an actual duplicate. Supporting invented source excerpts confirm each claim.

Request: remove duplicates and use numeric first-citation order. Invoke the Skill on these actual synthetic files. Working map: item8→canonical-X→[1]; item12→canonical-X→[1] with identity evidence; item3→canonical-constraint→[2]. Corrected manuscript: “Method X is defined in [1]. The measured constraint is described in [1, 2].” The final bibliography contains actual formatted X and constraint records, retaining the missing DOI for item3 as unknown. Do not copy the fictional DOI into real work. The decision ledger records the duplicate and first-use mapping, not just the final two labels.

Counterexamples: same title with different version/content is not automatically a duplicate; same surname/year is not identity; a real article about X does not necessarily support the specific measured constraint; a numeric range [1–3] represents three identities, not the text “1” and “3” alone.

Verify edits across every supplied artifact, not just a polished excerpt. Numerals in results, equations and identifiers must be unchanged. When only bibliographic metadata exists, mark claim support unverified instead of asserting that the title proves it. A missing library entry is a localized unresolved citation, not permission to generate a new reference.
