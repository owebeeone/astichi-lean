-- Run the generated driver and callback, not the reference specification.
open Traversal Verification in
#eval show IO Unit from do
  for n in List.range 4 do
    let ids := List.range n
    for mask in List.range (2 ^ (n*n)) do
      for roots in [ids, ids.reverse] do
        let g : Graph := fun x => roots.filter (fun y => mask.testBit (x*n+y))
        match run g roots with
        | .ok order => IO.println s!"result {order}"
        | .error (some u) => IO.println s!"result cycle {u}"
        | .error none => IO.println "result exhausted"
