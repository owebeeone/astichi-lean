# Astichi binding decisions and Lean composition

**DRAFT** · 18 December 2026 · paired implementation review

## Authority and scope

The user requested direct exposure of Astichi binding decisions, safe
handling of the two [previous failures](BindingIdentityReviewFindings.md),
the Python stitcher correction and then the remaining function-local fix,
Python, native and Lean parity, commits in both repositories and a review loop.
The review includes those changes from Astichi
`2cd743bb4e8d344c982cc249fb122d3374342b45` and Astichi Lean
`22bcaa59615c256a0f3c14a1ec8233d4ef02a8b8`.
Astichi owns runtime hygiene and its optional snapshot. Astichi Lean
consumes that evidence without importing the producer. YIDL and Lifecycle
are read-only regression inputs. No release, dependency or workspace changes.

## Binding contract and witness

Consider this host with `x` bound to `renamed` and globals
`x = 11` and `renamed = 22`.

```python
def fn():
    astichi_import(x)
    astichi_hole(a)
    return renamed
```

Fill the hole with this piece, binding `slot` to `renamed`.

```python
slot__astichi_arg__ = 5
z = astichi_pass(x, outer_bind=True)
```

Previously native could leave the return unbound. The explicit import
owns the referenced spelling even when the inserted private assignment
appears first. The private local holds 5, the pass reads 22 and both
`return x` and `return renamed` read 22. Replacing the insertion with
`astichi_import(x, outer_bind=True)` and `x = 5` deliberately shares
the binding and both returns must see 5. Test the pass in isolation too.
Keep unused imports, parameters and independent lexical domains separate.
Reserving every declaration changed unused and late-bound cases in an
early probe. Reserve actual uses in the common materialisation path.

## Evidence and limits

Compare both engines with independent values, then require the Lean
composition to agree with the flat translation and the expected results.
Repeat the class, late-bound slice, sibling and early return controls.
See [commands, results and trusted boundaries](../VALIDATION.md#binding-snapshots)
and the [live fixture](../examples/binding_snapshot.py).

The snapshot must describe the executable tree without changing it.
It supplies evidence for a particular composition. Reopen surviving
block insertions and retain original occurrence identity across renames.
Refuse inconsistent replay or unsupported source-only guesses. The
translation and the small execution model remain trusted. No claim of
full Python semantics, recovery of erased insertions, or proof of the
hygiene algorithm follows from the Lean equalities.
