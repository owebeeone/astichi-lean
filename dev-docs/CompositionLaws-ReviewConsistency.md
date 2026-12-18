# CompositionLaws — CONSISTENCY-AXIS REVIEW

**Review object:** Astichi Lean `38d71fa799791c7e0b61155e0036fde1f173e830`, `dev-docs/CompositionLaws.md` DRAFT, `CompositionLawsProbes.md` and `CurrentProgramCheckpoint.md` entry, 18 December 2026  
**Baseline:** Astichi Lean `c07fd6d2ab1446c81525fc9be964e4c10a30936e`, Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`. Read committed files with `git show HEAD:` and the design diff.  
**Date:** 18 December 2026  
**Axis:** Consistency and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block. One P3. I pre-commit to GO on a revision resolving P2-1 and P2-2 as specified.

---

## 0. Evidence base

Verified both HEADs before and after. Read the complete draft and probes, checkpoint, observer and function contracts, Decision-2, both remediation plans, prior Code and State witnesses, Astichi requirements 1–7, active summary §§1–2, 3.6 and 5.4, and applicable references. Inspected `examples/composition.py:56–470`, `observer.py:101–240` and `evidence.py:41–98`.

Replayed both probes in memory on Python and native. Each reproduced 11 and five staged-reuse failures and identical ambiguous emissions. Independent probes below agreed across modes. No Lean checker run.

## Problem, requirement provenance, and scope

The operator requested broader design and review after false compositions survived parity checks. Requirements 2–7 justify independent expectations for actual selections, forwarding, lexical identity and refusal. Astichi owns these decisions. Astichi Lean checks supplied evidence. Local rule and witness clarifications suffice. Only Astichi Lean `dev-docs` is authorized for revision. Runtime, Astichi, YIDL and Lifecycle remain read-only. No dependency or format prerequisite emerged.

## Surface

Read `README.md:52–94` and Astichi `docs/reference/materialize-and-emit.md:3–64` cold. Both named swap and whole-module examples generated candidates in temporary sessions. Context exit ends observation. The draft supplies the projection default and failure lifecycle. The unresolved choices below affect ordinary API calls.

## 1. Findings

### [P2-1] Competing supplier roles lack precedence

**New architectural cause.** `CompositionLaws.md:139–152` allows a parent pass to redirect a child and says an explicit local terminates lookup. Neither rule chooses between both at one owner. In `def fn(x):` put `v=astichi_pass(x)` then hole `a`. Bind `x→y`. Insert `return astichi_pass(x,outer_bind=True)`. With `fn(7)` and global `y=22`, both engines return 22. Removing the parent pass gives 7. An outer import behaves identically.

Astichi’s reference resolver must select one declaration independently of observed output under requirements 2–4. Specify precedence or an explicit unsupported boundary. Require both reader forms, the parameter-only control and rejection of a substituted losing route.

### [P2-2] Legacy continuation cannot identify erased suffix owners

`CompositionLaws.md:280–309` permits unambiguous fresh ports while refusing edits dependent on lost mappings. Compare plain `fn(x,y)` against `fn(y__astichi_arg__,x__astichi_arg__)` bound with the swap. Both contain hole `a`. Both emit identical ordinary parameters with no completion marker. Insert an outer pass of `x`. Direct `fn(11,22)` gives 11 and 22 respectively. Both reloads give 11 with either provenance setting.

This extends Probe B to apparently pristine syntax. Astichi cannot diagnose only the affected historical owner from that input. Define which legacy continuations are conservatively refused and which expressly start fresh semantics. Test both histories, authored input and an unrelated constant fill. No format adoption is required.

### [P3-1] Combined capture witness can miss the original collision

`CompositionLaws.md:371–376` specifies `renamed=5`. Code P0-2 uses `nestedPlacementBound`, whose destination is `y` (`examples/composition.py:444–465`). Both engines pass all four private-reader variants with `renamed=5`. Using `y=5` reproduces capture and unbound errors. Require the staged writer to match its actual destination and retain the separate direct sibling witness.

## 2. Invariant analysis

| Prior Code ID | Design coverage |
|---|---|
| P0-1 | L1/L4 distinguish wrappers and real swaps |
| P0-2 | L5 covers isolation, witness needs P3-1 |
| P0-3 | L4 requires both function readers |
| P2-1 | L6 requires exact post-splice links |
| P2-2 | §4 and §6 retain placement and cache controls |
| P3-1 | §3 supplies both projections |

L1 agrees with first-added ties. L2 preserves selected empty versus fallback and dormant demands. No superseded clause or unauthorized implementation was found.

## 3. Risks and next action

Finite checks still trust extraction. Revise the supplier and legacy-input rules and separate the capture controls before re-review. Runtime findings remain open.
