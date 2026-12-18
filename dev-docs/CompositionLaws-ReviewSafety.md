# CompositionLaws — SAFETY-AXIS REVIEW

**Review object:** Astichi Lean `38d71fa799791c7e0b61155e0036fde1f173e830`, `dev-docs/CompositionLaws.md` (DRAFT), `CompositionLawsProbes.md` and checkpoint entry, 18 December 2026  
**Baseline:** Astichi Lean `c07fd6d2ab1446c81525fc9be964e4c10a30936e`, Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`. Committed sources via `git show HEAD:` and `git diff`.  
**Date:** 18 December 2026  
**Axis:** Safety across staging, serialization, ambiguous suppliers and verification. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block. I pre-commit to GO on a revision resolving P2-1 and P2-2 as specified.

---

## 0. Evidence base

Verified both HEADs before and after. Read the draft lines 1–398, probes 1–148, checkpoint diff, paired contracts, Decision-2, RemPlan-1/2 and State reviews 1/2. Checked Astichi’s active summary and coding rules, observer requirements 1–7, and reference pages on hygiene, markers, builder ordering and emission. Inspected `examples/composition.py:90–519` and Astichi `src/astichi/model/basic.py:395–479`. Independent in-memory probes selected `python` and `native-rust`. No Lean rerun.

## Problem, requirement provenance, and scope

The operator requested broader design and independent review after recurring false compositions. Actual decisions, parity and explicit refusal govern. Both findings concern deriving independent expectations before accepting a producer’s answer. Local specification and fixture changes suffice. Only Astichi Lean `dev-docs` is authorized for the owner. Runtime code, Astichi, YIDL and Lifecycle remain read-only. No dependency or format change is prerequisite.

## 1. Findings

### [P2-1] An erased suffix defeats the open-demand guarantee

`CompositionLaws.md:127–137,280–300`. Astichi must preserve completed occurrences while permitting independent open demands. In `fn`, declare `astichi_import(y)` and return `x__astichi_arg__, y, astichi_pass(u)`. Bind `x→y,u→v`. Compare a second original returning `y,y,astichi_pass(u)` with only `u→v`.

Both emit the same body. Binding `y→z` directly rejects the first and legitimately gives `(33,33,44)` for the second. Both reloads give that tuple on both engines with either provenance setting. The completed suffix left no `bound=True` marker. Refusing both sacrifices the independent open import.

Specify which legacy inputs can promise continuation and how explicitly fresh source differs from preservation. Require this pair as a regression, refusing unverifiable preservation or retaining sufficient distinctions. This extends probe B’s information-loss cause to an apparently ordinary open demand.

### [P2-2] Immediate-owner lookup lacks a tie rule

`CompositionLaws.md:139–152,208–215`. The reference model must identify a unique supplier under requirements 2–4. In `fn`, declare `astichi_export(x)`, assign `x=5`, then `v=astichi_pass(x)` bound `x→y`, followed by a hole. Insert `return astichi_pass(x,outer_bind=True)`.

The explicit local terminates lookup at 5 under one reading. The parent’s pass redirects to 22 under another. Both engines give 22 and preserve the export as `x`. Agreement cannot choose the independent oracle. Specify precedence or explicit ambiguity rejection. Test pass, outer import and independently bound child variants alongside the existing `(5,22)` control. This is an unresolved supplier-selection case within the existing ownership cause.

## 2. Invariant analysis

| Prior State ID | Design coverage |
|---|---|
| P0-1 | L4 counts real swaps and excludes aliases. |
| P0-2 | L5 reserves sibling reads across both orders. |
| P0-3 | L3 covers the marked pair. P2-1 extends it. |
| P0-4 | Section 3 refuses unsupported symbolic forwarding. |
| P2-1 | L6 requires predecessor and supplier independently. |

Inventory bijection defeats coordinated output and selection corruption against fixed inputs. Terminal failure, foreign-event rejection and fresh-run recovery cover replay. Unsupported versions cannot silently downgrade. No new architectural cause identified.

## 3. Risks and next action

Separately, adding `return 1` then `return 2` at equal priority gave 1 directly and 2 across a saved stage on both engines. Unequal priorities agreed. L1 already requires registration order. Preserve this runtime witness for separately authorized remediation. Negative priority also failed reparse on both engines and warrants a separate compatibility check. Neither blocks this design independently.

Revise the two ambiguous policies and repeat design review.
