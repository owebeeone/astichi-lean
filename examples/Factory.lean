namespace FactoryExample
open AstichiLean

-- These are equal for any implementation of reads, calls, failures and writes.
theorem plugging {S : Type} (m : Machine S) :
    openFactory m "result" "compute" (localArg m "size" "count").keywords =
    composedFactory m := by rfl

theorem materialized {S : Type} (m : Machine S) :
    composedFactory m = emittedFactory m := by rfl

-- Independent observation: the provider must be passed once as "size".
def machine : Machine Locals := { basic with
  invokeNamed := fun fn xs ks =>
    match fn, xs, ks with
    | .obj 0, [], [("size", v)] => pureE v
    | _, _, _ => unknown "unexpected invocation" }

def initial (x : Value) : Locals := fun k =>
  match k with
  | "compute" => some (.obj 0)
  | "count" => some x
  | "different" => some .nil
  | _ => none

theorem usesProvider (x : Value) :
    (composedFactory machine (initial x)).1 = .ok () ∧
    (composedFactory machine (initial x)).2 "result" = some x := by
  exact ⟨rfl, rfl⟩

example : (wrongProvider machine (initial (.int 7))).2 "result" = some .nil := by rfl

-- Compare just the inserted branch. Dispatch and function setup are separate.
theorem branchBinding {S : Type} (m : Machine S) :
    openBranch m "tx_index" (.int 1) = emittedBranch m := by rfl

example : (openBranch basic "tx_index" (.int 1) (fun _ => some (.int 1))).1 =
    .error (.returned (.bool true)) := by rfl
example : (openBranch basic "tx_index" (.int 1) (fun _ => some (.int 0))).1 =
    .ok () := by rfl

#print axioms plugging
#print axioms materialized
#print axioms usesProvider
#print axioms branchBinding
end FactoryExample
