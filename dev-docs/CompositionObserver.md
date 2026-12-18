# Composition observer review contract

**DRAFT** · 18 December 2026 · paired implementation gate

## Authority

The user asked us to expose Astichi's binding decisions directly, fix
the Python stitcher and the function-local discrepancy, then implement
the composition observer starting at binding time, fix double substitution
and verify Python, native and Lean parity. The current request is to commit
both repositories and review whether this addresses the architectural
problem. Astichi owns runtime decisions and the optional producer.
Astichi Lean owns the consumer, proof generation, fixtures and review
record. YIDL and Lifecycle are read-only. No dependency, workspace,
release or publication changes are part of this gate.

## Object and decision

### Shared decisions and placement review

The user authorised sharing the binding decisions between both engines
and Lean, preserving identity through transformations and removing
independent source interpretation from the observer path. The subsequent
instruction to fix placement and review again adds staged descendants
inside ordinary functions. Verify that a later addition reaches its
addressed hole exactly once. Include constant and forwarded statements,
repeated builds and sibling holes. The authority and exclusions above
continue to apply. The historical revisions and their original findings
are recorded in the [decision](CompositionObserver-Decision.md) and
[remediation plan](CompositionObserver-RemPlan-1.md). Each new reviewer
must check the prior findings on its own axis on the revised pair.

### Original baseline

Review the paired diff from Astichi
`0619491c517075483eef96ad47fd677c7af177a7` and Astichi Lean
`ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`.
The controlling Astichi requirements are in
`dev-docs/proposals/AstichiCompositionObserverRequirements.md` in that
repository. The [function binding contract](AstichiLeanFunctionBindings.md)
and [open findings](AstichiLeanFunctionBindings-RemPlan-1.md) supply
the earlier regression cases. The [trial](CompositionObserverTrial.md)
records the original failure of a late observation.

When an author fills a hole or binds a name, can the consumer follow
the actual decision without independently guessing ownership? Distinguish
an operation observed when it happened, a decision reconstructed later,
and an operation for which the producer gives no evidence. Identify which
parts of that correspondence depend on trusting the producer and which
have independent checks. A late model and executable can agree while both
violate an earlier decision.

Test simultaneous swaps, parent forwarding, repeated insertions, private
and shared locals, missing or stale evidence, failure and reuse. Compare
the resulting executable both with an ordinary build and with an
independent expectation. Check what the generated Lean equations actually
quantify over. Distinguish a false accepted composition from a safe
refusal, a coverage gap or a request for extra assurance. Account for
shared Python code on native runs. The [fixture](../examples/composition.py)
and [validation notes](../VALIDATION.md#composition-observer) are starting
points for independent probes.

This public interface gate uses two fresh reviewers. Each must retrace
the earlier findings on its own axis. Record the exact reviewed commits,
findings, dispositions and any remaining design decisions in the
[checkpoint](CurrentProgramCheckpoint.md).
