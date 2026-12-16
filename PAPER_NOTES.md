# Reading notes

The paper separates gradual source types from runtime evidence and treats evidence as an abstraction of static subtype relations. Vanilla gradual rows can lose correlation during relational composition; the paper's example lets a statically hidden y field reappear through an unknown type. It also gives evidence whose left and right associations disagree. These are published motivating examples, not new bugs found here.

BRR adds required, optional and absent mappings. Optional fields alone do not suffice: conflicting optional Int/Bool constraints must retain absence rather than forgetting the field into an open row. Forward completeness implies associativity; bounded evidence-object size is an additional requirement for space efficiency. Associativity alone does not prove noninterference or every relational invariant.

The2018erratum and reportProp3.3 include an outer initial-evidence normalization. The implementation must not use the earlier erroneous shortcut. Eq3.1 in the report appears to repeat S1 on both sides; mathematical intent is concretization subset for S1/S2, not interpreted as a new result. Several appendix figures have typography/line-placement issues; use semantic definition and independent relation oracle rather than transcribing unclear text blindly.

Full report read:1–380,381–760,761–1140,1141–1520,1521–1900,1901–2280,2281–2660,2661–3035EOF. Includes appendices typing/elaboration, old initial evidence/meet/composition, intrinsic/extrinsic correspondence, weak bisimulation proofs, BRR concretization/abstraction/composition, size bound and generic forward-completeness proof. No claim to have audited every proof mechanically or read the external references themselves.
