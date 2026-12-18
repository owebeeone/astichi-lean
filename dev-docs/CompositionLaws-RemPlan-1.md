# Composition laws initial review and revision plan

18 December 2026 · **NO-GO** on the first draft

Both [Consistency and Surface](CompositionLaws-ReviewConsistency.md)
and [Safety](CompositionLaws-ReviewSafety.md) assessed Astichi Lean
`38d71fa799791c7e0b61155e0036fde1f173e830` against Astichi
`eef76bd8e8633b330486623e7da2617a0a8acf66`. Both independently
identified the same two design gaps through different examples.
Four P2 reports reduce to two blocking decisions. Consistency classified
one new architectural cause, competing supplier roles. Safety treated
it as part of the existing ownership problem. Count one conservatively.
The erased suffix extends the known loss of information in source.

The user authorised the broader design and its review. Revise only the
design and review record in Astichi Lean. A local clarification of the
reference rules suffices. No changes to the producer, Python package,
source format, dependencies or other repositories. No runtime findings
are closed here. The changed policy on compatibility and supplier
precedence warrants fresh independent reviewers for the revised draft.

| IDs | One disposition | Closure test for the design |
|---|---|---|
| Consistency P2-1, Safety P2-2 | Define a deterministic priority for explicit owner wiring over implicit same-key local lookup in L4. Reject unverifiable ties. | Derive 22 with a redirect and 7 or 5 without it for all three readers under parameter and exported-local hosts. Reject the losing path even if its value agrees. |
| Consistency P2-2, Safety P2-1 | Separate new-source claims from claims of preserving prior choices. Decide using supplied evidence and claim scope alone, even if the new bytes look pristine. | Trace both parameter histories and both open-import histories, both provenance settings, a fresh authored input and an unrelated constant. Refuse a historical conclusion from legacy text alone in every pair. |
| Consistency P3-1 | Split the control in section 6 by actual target. | Reproduce the original staged collision at `y` and the direct one at `renamed`. Include both reader forms and both orders. |

The owner repeated the independent probes in both engine modes. All
three child forms returned 22 with the explicit parent map, 7 or 5
without. The two direct parameter histories returned 11 and 22,
respectively, and both reloaded histories returned 11. The suffix
redirect raised directly, while both reloaded import examples returned
`(33, 33, 44)`. An unconnected constant yielded 42 for both parameter
histories. In the staged collision, the wrong control `renamed = 5`
passed all four combinations. Using `y = 5` exposed 5, an unbound local
and a missing name. These are observations of the reference revision.
The proposed choices of precedence and preservation scope are design
decisions subject to independent recheck.

## Separate runtime findings

The Safety review reported two additional issues. The owner confirmed
them in both engines. Neither requires a fix to conduct this design
review. Neither has been fixed.

1. **Equal-priority order changes after a cut.** Start with
   `def fn():` containing `astichi_hole(a)`. Attach `return 1` via
   `Host.a`. Attach `return 2` at the same priority either immediately
   or via `Saved.Host.a` after registering the first build as Saved.
   At priorities `(0, 0)` and `(1, 1)` the staged order reverses,
   including after reload. One build returns 1, staging returns 2.
   Unequal nonnegative priorities keep lower first. This changes
   execution even with no identifier wiring. Preserve relative
   registration order across a stage and test both orders. This
   blocks a general staging guarantee.
2. **Negative order fails to reload.** In the same example use
   `(-1, 0)`. Direct and in-memory staged builds produce the intended
   order. Reparse with `source_kind="astichi-emitted"` and provenance
   off fails with an integer-constant error. This limits round trips.
   Confirm the intended domain of order, then either support the same
   signed constants on read or reject unsupported values at entry.
   No new public range is assumed by this draft.
