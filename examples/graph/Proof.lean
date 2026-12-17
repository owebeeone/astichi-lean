set_option autoImplicit false
set_option maxHeartbeats 4000000
set_option maxRecDepth 4096

namespace Verification
open AstichiLean Traversal

-- The observable outcome stops at the first cycle. The message, path text,
-- and later writes on an abandoned schedule are outside this abstraction.
-- Nodes are arbitrary naturals, and g x lists neighbors in iteration order.
abbrev Rec := List Nat → Nat → List Nat → Outcome

structure Frame where
  active : List Nat
  seen : List Nat
  output : List Nat
  row : Nat := 0
  reported : Bool := false

def frame (active done : List Nat) : Frame := ⟨active,done,done,0,false⟩
abbrev Result := Except Exit Unit × Frame

def abort : Option Nat → Exit
  | none => .unsupported "fuel"
  | some x => .raised (.obj x)

def encode (a : List Nat) : Outcome → Result
  | .error e => (.error (abort e), frame [] [])
  | .ok ds => (.ok (), frame a ds)

def response (a : List Nat) : Outcome → Except Exit Value × Frame
  | .error e => (.error (abort e), frame [] [])
  | .ok ds => (.ok .nil, frame a ds)

-- The environment below is the proof client's API contract. The symbol
-- "here" denotes this frame's argument, distinct from its loop cursor.
def lookup (roots : List Nat) (key : String) : Expr Frame :=
  match key with
  | Role.vertex => pureE (.text "here")
  | Role.rootRow | Role.cursor => fun s => (.ok (.obj s.row),s)
  | Role.roots => pureE (.items (roots.map Value.obj))
  | Role.errorFlag => pureE (.bool false)
  | Role.trail => pureE (.items [])
  | Role.witness | Role.message | Role.owner | Role.record | Role.seen | Role.stack
  | Role.edges | Role.result | Role.visit | "sorted" | Role.diagnostic
  | Role.order | Role.indexArg => pureE (.text key)
  | _ => unknown "unbound"

def store (x : Nat) : String → Value → Block Frame
  | Role.rootRow, .obj y | Role.cursor, .obj y => fun s => (.ok (),{s with row := y})
  | Role.witness, _ | Role.message, _ => AstichiLean.skip
  | Role.errorFlag, .bool true => fun s =>
    if s.reported then (.error (abort (some x)),frame [] [])
    else unknown "missing diagnostic" s
  | _, _ => unknown "write"

def method : Value → Value → Expr Frame
  | .text Role.stack, .text "add" => pureE (.text "push")
  | .text Role.stack, .text "remove" => pureE (.text "pop")
  | .text Role.seen, .text "add" => pureE (.text "mark")
  | .text Role.result, .text "append" => pureE (.text "emit")
  | .text Role.edges, .text "get" => pureE (.text "neighbors")
  | .obj y, .text Role.vertex => pureE (.obj y)
  | .items _, .text "index" => pureE (.text "position")
  | .text " -> ", .text "join" => pureE (.text "join")
  | .text Role.owner, .text Role.ownerName => pureE (.text "")
  | _, _ => unknown "attribute"

def invoke (next : Rec) (x : Nat) : Value → List Value → Expr Frame
  | .text "push", [.text "here"] => fun s => (.ok .nil, {s with active := x :: s.active})
  | .text "pop", [.text "here"] => fun s =>
    if s.active.head? == some x then (.ok .nil, {s with active := s.active.tail})
    else unknown "pop" s
  | .text "mark", [.text "here"] => fun s => (.ok .nil, {s with seen := x :: s.seen})
  | .text "emit", [.text "here"] => fun s => (.ok .nil, {s with output := x :: s.output})
  | .text "neighbors", [.text "here", .tuple []] => pureE (.text "edges")
  | .text Role.visit, [.obj y, .items _] => fun s =>
    response s.active (next s.active y s.seen)
  | .text Role.diagnostic, [.text "record", .text "cycle", .text _] =>
    fun s => (.ok .nil,{s with reported := true})
  | .text "position", [.text "here"] => pureE .nil
  | .text "join", [_] => pureE (.text "")
  | _, _ => unknown "call"

def machine (next : Rec) (g : Graph) (roots : List Nat) (x : Nat)
    : Machine Frame where
  readVar := lookup roots
  writeVar := store x
  truth := fun v => match v with
    | .bool b => pureE b
    | _ => unknown "truth"
  binary := fun op key bag => match op, key, bag with
    | "In", .text "here", .text Role.seen => fun s => (.ok (.bool (decide (x ∈ s.seen))),s)
    | "In", .text "here", .text Role.stack => fun s => (.ok (.bool (decide (x ∈ s.active))),s)
    | _, _, _ => unknown "membership"
  attr := method
  invoke := invoke next x
  index := fun v k => match v,k with
    | .text Role.record, .text "here" => pureE (.text "record")
    | .items _, .nil => pureE .nil
    | .text Role.order, .text Role.indexArg => pureE (.text "rank")
    | _, _ => unknown "index"
  closure := fun name params captures body =>
    match name,params,captures with
    | "<lambda>", [⟨"positional",Role.indexArg,none⟩], [] => fun s =>
      match body s with
      | (.error (.returned (.text "rank")),_) => (.ok (.text "key"),s)
      | _ => unknown "rank" s
    | _,_,_ => unknown "closure"
  invokeNamed := fun fn args kwargs => match fn,args,kwargs with
    | .text "sorted",[.text "edges"],[("key",.text "key")] =>
      pureE (.items ((g x).map Value.obj))
    | _,_,_ => unknown "named call"
  generator := fun _ _ => pureE .nil
  makeSlice := fun _ _ _ => pureE .nil
  formatValue := fun _ _ => pureE (.text "")

-- A successful call has to restore the stack and agree on membership and
-- publication. An unsupported operation is never a cycle or an acceptance.
def finish (active : List Nat) : Result → Outcome
  | (.error (.raised (.obj y)), _) => .error (some y)
  | (.ok (),s) | (.error (.returned .nil),s) =>
    if s.active = active ∧ s.seen = s.output ∧ s.reported = false then .ok s.output
    else .error none
  | _ => .error none

def runVisit (g : Graph) : Nat → Rec
  | 0 => fun _ _ _ => .error none
  | fuel+1 => fun a x ds =>
    let m := machine (runVisit g fuel) g [] x
    finish a (callback m (frame a ds))

def run (g : Graph) (nodes : List Nat) : Outcome :=
  let m := machine (runVisit g (nodes.length + 1)) g nodes 0
  match finish [] (driver m (frame [] [])) with
  | .error e => .error e
  | .ok ds => .ok ds.reverse


variable (next : Rec) (g : Graph) (roots : List Nat) (x : Nat)
local notation "M" => machine next g roots x

theorem innerStep (a ds : List Nat) (y : Nat) :
    AstichiLean.seq ((M).writeVar Role.cursor (.obj y)) (innerIteration M) (frame a ds) =
      encode a (next a y ds) := by
  change bindE (fun _ => response a (next a y ds)) (fun _ => AstichiLean.skip) (frame a ds) = _
  cases next a y ds <;> rfl

theorem outerStep (a ds : List Nat) (y : Nat) :
    AstichiLean.seq ((M).writeVar Role.rootRow (.obj y)) (outerIteration M) (frame a ds) =
      encode a (next a y ds) := by
  change AstichiLean.seq (bindE (fun _ => response a (next a y ds)) (fun _ => AstichiLean.skip))
    (branch M ((M).readVar Role.errorFlag) (stop .broke) AstichiLean.skip) (frame a ds) = _
  cases next a y ds <;> rfl

theorem loopCorrect (key : String) (body : Block Frame) (a : List Nat)
    (step : ∀ ds y, AstichiLean.seq ((M).writeVar key (.obj y)) body (frame a ds)
      = encode a (next a y ds)) (xs ds : List Nat) :
    forEach M key body AstichiLean.skip (xs.map Value.obj) (frame a ds) =
      encode a (scan (next a) xs ds) := by
  induction xs generalizing ds with
  | nil => rfl
  | cons y ys ih =>
    rw [List.map_cons, forEach]
    dsimp only
    rw [step,scan]
    cases next a y ds with
    | ok rest => exact ih rest
    | error e => cases e <;> rfl

theorem finishFrame (a ds : List Nat) :
    finish a (.ok (),frame a ds) = .ok ds := by
  simp [finish, frame]

theorem tailCorrect (a ds : List Nat) :
    finish a (afterLoop M (frame (x::a) ds)) = .ok (x::ds) := by
  change finish a
    (AstichiLean.seq (bindE (fun (_ : Frame) => if ((some x) == some x) then
      (.ok Value.nil,frame a ds) else unknown "pop" (frame (x::a) ds))
      (fun _ => AstichiLean.skip))
    (AstichiLean.seq
      (bindE (invoke next x (.text "mark") [.text "here"]) (fun _ => AstichiLean.skip))
      (bindE (invoke next x (.text "emit") [.text "here"]) (fun _ => AstichiLean.skip)))
    (frame (x::a) ds)) = _
  simp only [beq_self_eq_true, ite_true]
  exact finishFrame _ _

theorem one (a ds : List Nat) :
    finish a (descend (machine next g [] x) (frame a ds)) =
    match scan (next (x::a)) (g x) ds with
    | .error e => .error e
    | .ok after => .ok (x::after) := by
  let m := machine next g [] x
  change finish a (AstichiLean.seq
    (forEach m Role.cursor (innerIteration m) AstichiLean.skip ((g x).map Value.obj))
    (afterLoop m) (frame (x::a) ds)) = _
  have h := loopCorrect next g [] x Role.cursor (innerIteration m)
    (x::a) (innerStep next g [] x (x::a)) (g x) ds
  unfold AstichiLean.seq bindE
  rw [h]
  cases scan (next (x::a)) (g x) ds with
  | error e => cases e <;> rfl
  | ok after => exact tailCorrect next g [] x a after

theorem entry (a ds : List Nat) :
    guardA M (frame a ds) =
      if x ∈ ds then (.error (.returned .nil),frame a ds) else (.ok (),frame a ds) := by
  change ((if decide (x ∈ ds) then _ else AstichiLean.skip) (frame a ds)) = _
  by_cases h : x ∈ ds <;> simp only [h,decide_true,decide_false,ite_true,ite_false,Bool.false_eq_true] <;> rfl

theorem backEdge (a ds : List Nat) :
    guardB M (frame a ds) =
      if x ∈ a then (.error (abort (some x)),frame [] []) else (.ok (),frame a ds) := by
  change ((if decide (x ∈ a) then _ else AstichiLean.skip) (frame a ds)) = _
  by_cases h : x ∈ a <;> simp only [h,decide_true,decide_false,ite_true,ite_false,Bool.false_eq_true] <;> rfl

theorem refinement (fuel : Nat) : runVisit g fuel = visit g fuel := by
  induction fuel with
  | zero => funext a u ds; rw [runVisit,visit]
  | succ n ih =>
    funext a u ds
    rw [runVisit,visit,ih]
    let m := machine (visit g n) g [] u
    change finish a (AstichiLean.seq (guardA m) (AstichiLean.seq (guardB m) (descend m)) (frame a ds)) = _
    have ha := entry (visit g n) g [] u a ds
    have hb := backEdge (visit g n) g [] u a ds
    unfold AstichiLean.seq bindE
    dsimp only
    rw [ha]
    by_cases known : u ∈ ds
    · rw [ite_eq_left known, ite_eq_left known]
      exact finishFrame a ds
    rw [ite_eq_right known, ite_eq_right known]
    dsimp only
    rw [hb]
    by_cases active : u ∈ a
    · rw [ite_eq_left active, ite_eq_left active]
      rfl
    rw [ite_eq_right active, ite_eq_right active]
    exact one (visit g n) g u a ds

theorem driverRefinement (nodes : List Nat) :
    run g nodes = traverse g nodes := by
  unfold run traverse
  rw [refinement]
  let step := visit g (nodes.length + 1)
  let m := machine step g nodes 0
  have h := loopCorrect step g nodes 0 Role.rootRow (outerIteration m)
    [] (outerStep step g nodes 0 []) nodes []
  have driverEq : driver m (frame [] []) = encode [] (scan (step []) nodes []) := h
  change (show Outcome from match finish [] (driver m (frame [] [])) with
    | .error e => .error e
    | .ok ds => .ok ds.reverse) = _
  rw [driverEq]
  change _ = (show Outcome from match scan (step []) nodes [] with
    | .error e => .error e
    | .ok ds => .ok ds.reverse)
  cases scan (step []) nodes [] with
  | error e => cases e <;> rfl
  | ok ds => simp [encode,finishFrame]

variable {nodes : List Nat}

theorem correct (closed : Closed g nodes) : Verdict g nodes (run g nodes) := by
  rw [driverRefinement]
  exact traversalCorrect closed

theorem accepts (closed : Closed g nodes) :
    (∃ order, run g nodes = .ok order) ↔ ¬ Cyclic g nodes := by
  rw [driverRefinement]
  exact acceptsIffAcyclic closed

theorem rejects (closed : Closed g nodes) :
    (∃ u, run g nodes = .error (some u)) ↔ Cyclic g nodes := by
  rw [driverRefinement]
  exact rejectsIffCycle closed

theorem ordered (closed : Closed g nodes) {order : List Nat}
    (ok : run g nodes = .ok order) :
    order.Nodup ∧ (∀ u, u ∈ order ↔ u ∈ nodes) ∧
    (∀ u ∈ nodes, ∃ pre post, order = pre ++ u :: post ∧ g u ⊆ pre) := by
  rw [driverRefinement] at ok
  exact orderedOnce closed ok

#print axioms refinement
#print axioms driverRefinement
#print axioms correct
#print axioms accepts
#print axioms rejects
#print axioms ordered
end Verification

namespace Verification
open AstichiLean Traversal
-- Verify that the projected callback is precisely the function installed
-- after the empty-stack, empty-set, empty-output and error-flag initializers.
theorem setupBinding {S : Type} (m : Machine S) :
    setup m =
    AstichiLean.seq (bindE (call m (m.readVar "set") []) (m.writeVar Role.stack))
    (AstichiLean.seq (bindE (call m (m.readVar "set") []) (m.writeVar Role.seen))
    (AstichiLean.seq (m.writeVar Role.result (.items []))
    (AstichiLean.seq (m.writeVar Role.errorFlag (.bool false))
    (define m Role.visit [] (makeFunction m Role.visit
      [⟨"positional", Role.vertex,none⟩,⟨"positional",Role.trail,none⟩]
      [Role.errorFlag] (callback m)))))) := by rfl

-- Assuming a successful diagnostic write and a shared counter, the first
-- report makes the enclosing loop skip publication. A clean pass proceeds.
def clean : Locals := fun k => if k = Role.errorCount then some (.int 0) else none

theorem firstReport :
    diagnosticGate basic clean = (.ok (),clean) ∧
    (AstichiLean.seq (increment basic) (diagnosticGate basic) clean).1 =
      .error .continued := by
  exact ⟨rfl,rfl⟩

-- Input records use arbitrary natural IDs and arbitrary integer ranks.
abbrev Rank := String → Nat → Int
abbrev Rows := String → List Nat
def byKey (rank : Rank) (key : String) (rows : List Nat) :=
  rows.mergeSort fun i j => decide (rank key i ≤ rank key j)

def reader (rank : Rank) (rows : Rows) : Machine Locals := {basic with
  readVar := fun k => pureE (.text k)
  attr := fun obj key => match obj,key with
    | .text Role.context,.text "records" => pureE (.text "records")
    | _,_ => unknown "attribute"
  invoke := fun f args => match f,args with
    | .text "records",[.text k] => pureE (.items ((rows k).map Value.obj))
    | _,_ => unknown "read"
  rank := fun v k => match v with
    | .obj i => pureE (rank k i)
    | _ => unknown "rank"}

theorem keyed (rank : Rank) (rows : Rows) (ids : List Nat) (key : String) (s : Locals) :
    sortedBy (reader rank rows) (pureE (.items (ids.map Value.obj))) key s =
    (.ok (.items ((byKey rank key ids).map Value.obj)),s) := by
  let tag := fun i => (rank key i, Value.obj i)
  let m := reader rank rows
  have tags : evalAll ((ids.map Value.obj).map fun x => bindE (m.rank x key)
      fun i => pureE (i,x)) s = (.ok (ids.map tag),s) := by
    induction ids with
    | nil => rfl
    | cons i rest ih =>
      rw [List.map_cons,List.map_cons,evalAll,List.map_cons]
      change bindE (evalAll _) (fun xs => pureE (tag i :: xs)) s = _
      rw [bindE,ih]
      rfl
  have sort := List.map_mergeSort (l:=ids) (f:=tag)
    (r:=fun i j => decide (rank key i ≤ rank key j))
    (s:=fun p q => decide (p.1 ≤ q.1)) (by intros; rfl)
  unfold sortedBy
  change bindE (evalAll _) _ s = _
  rw [bindE,tags]
  dsimp only [pureE]
  rw [←sort,List.map_map]
  rfl

theorem inputOrder (rank : Rank) (rows : Rows) (s : Locals) :
    let result := readInputs (reader rank rows) s
    result.1 = .ok () ∧
    result.2 Role.groups = some (.items ((byKey rank Role.groupRank (rows Role.groupSource)).map Value.obj)) ∧
    result.2 Role.members = some (.items ((byKey rank Role.order (rows Role.memberSource)).map Value.obj)) := by
  let m := reader rank rows
  let load := fun k target key =>
    bindE (sortedBy m (pureE (.items ((rows k).map Value.obj))) key) (m.writeVar target)
  have inputs : readInputs m = AstichiLean.seq
     (load Role.groupSource Role.groups Role.groupRank) (load Role.memberSource Role.members Role.order) := by rfl
  change (readInputs m s).1 = _ ∧ (readInputs m s).2 _ = _ ∧ (readInputs m s).2 _ = _
  rw [inputs]
  simp only [AstichiLean.seq,load,m,bindE,keyed]
  exact ⟨rfl,rfl,rfl⟩

theorem sorted (rank : Rank) (key : String) (ids : List Nat) :
    (byKey rank key ids).Perm ids ∧
      (byKey rank key ids).Pairwise (fun a b => rank key a ≤ rank key b) := by
  refine ⟨List.mergeSort_perm _ _, ?_⟩
  have h := List.pairwise_mergeSort (le := fun a b => decide (rank key a ≤ rank key b))
    (by intro a b c; simp; exact Int.le_trans)
    (by intro a b; simp; exact Int.le_total _ _) ids
  simpa [byKey] using h

def schedule (rank : Rank) (rows : Rows) (resolve : Nat → List Nat → Graph × List Nat) :=
  (byKey rank Role.groupRank (rows Role.groupSource)).map fun i =>
    let (g,ns) := resolve i (byKey rank Role.order (rows Role.memberSource))
    run g ns

theorem fromRecords (rank : Rank) (rows : Rows) (resolve : Nat → List Nat → Graph × List Nat)
    (closed : ∀ i ∈ rows Role.groupSource,
      let data := resolve i (byKey rank Role.order (rows Role.memberSource))
      Closed data.1 data.2) :
    (schedule rank rows resolve).length = (rows Role.groupSource).length ∧
    ∀ (j i : Nat), (byKey rank Role.groupRank (rows Role.groupSource))[j]? = some i →
      let data := resolve i (byKey rank Role.order (rows Role.memberSource))
      ∃ out, (schedule rank rows resolve)[j]? = some out ∧ Verdict data.1 data.2 out := by
  have perm := (sorted rank Role.groupRank (rows Role.groupSource)).1
  constructor
  · simpa [schedule] using perm.length_eq
  intro j i h
  have inside := perm.mem_iff.mp (List.mem_of_getElem? h)
  exact ⟨_, by simp [schedule,h], correct _ (closed i inside)⟩

#print axioms inputOrder
#print axioms setupBinding
#print axioms firstReport
#print axioms fromRecords
end Verification
