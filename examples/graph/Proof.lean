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
  row : Option (String × Nat) := none
  reported : Bool := false
  halted : Option Nat := none
  inKey : Bool := false
  hasWitness : Bool := false
  hasNames : Bool := false

def frame (active done : List Nat) : Frame := { active, seen := done, output := done }
abbrev Result := Except Exit Unit × Frame

def abort : Option Nat → Exit
  | none => .unsupported "fuel"
  | some x => .raised (.tuple [.symbol "cycle", .obj x])

def encode (a : List Nat) : Outcome → Result
  | .error e => (.error (abort e), frame [] [])
  | .ok ds => (.ok (), frame a ds)

def response (a : List Nat) : Outcome → Except Exit Value × Frame
  | .error e => (.error (abort e), frame [] [])
  | .ok ds => (.ok .nil, frame a ds)

def path (stack : List Nat) (v : Nat) := (v::stack).reverse.map Value.obj

def ids : List Value → Option (List Nat)
  | [] => some []
  | .obj y :: ys => (ids ys).map (y :: ·)
  | _ => none

theorem idsMap (vs : List Nat) : ids (vs.map Value.obj) = some vs := by
  induction vs <;> simp_all [ids]

theorem pathStep (a : List Nat) (x y : Nat) :
    ids (path a x ++ [.obj y]) = some (y :: x :: a).reverse := by
  rw [←idsMap (y :: x :: a).reverse, List.reverse_cons, List.map_append]
  rfl

-- A root row is a record carrying a key. The inner loop binds an ID directly.
-- Inaccessible locals never alias another loop's cursor.
-- The environment below is the proof client's API contract. The symbol
-- "here" denotes this frame's argument, distinct from its loop cursor.
def lookup (roots : Option (List Nat)) (ancestors : List Nat) (x : Nat) (key : String) : Expr Frame :=
  match key with
  | Role.vertex => pureE (.symbol "here")
  | Role.rootRow => fun s => match s.row with
    | some (Role.rootRow,y) => (.ok (.tuple [.obj y]),s)
    | _ => unknown "unbound record" s
  | Role.cursor => fun s => match s.row with
    | some (Role.cursor,y) => (.ok (.obj y),s)
    | _ => unknown "unbound neighbor" s
  | Role.roots => match roots with
    | some rows => pureE (.items (rows.map Value.obj))
    | none => unknown "root list unavailable in callback"
  | Role.errorFlag => fun s => (.ok (.bool s.halted.isSome),s)
  | Role.trail => pureE (.items (path ancestors x))
  | Role.indexArg => fun s =>
    if s.inKey then (.ok (.binding key),s) else unknown "outside sort key" s
  | Role.witness => fun s =>
    if s.hasWitness then (.ok (.symbol "witness"),s) else unknown "missing witness" s
  | Role.message => fun s =>
    if s.hasNames then (.ok (.text ""),s) else unknown "missing names" s
  | Role.owner | Role.record | Role.seen | Role.stack
  | Role.edges | Role.result | Role.visit | "sorted" | Role.diagnostic
  | Role.order => pureE (.binding key)
  | _ => unknown "unbound"

def store (x : Nat) : String → Value → Block Frame
  | Role.rootRow, .obj y => fun s => (.ok (),{s with row := some (Role.rootRow,y)})
  | Role.cursor, .obj y => fun s => (.ok (),{s with row := some (Role.cursor,y)})
  | Role.witness, .symbol "witness" => fun s => (.ok (), {s with hasWitness := true})
  | Role.message, .text _ => fun s => (.ok (), {s with hasNames := true})
  | Role.errorFlag, .bool true => fun s =>
    if s.reported then (.ok (), {s with halted := some x})
    else unknown "missing diagnostic" s
  | _, _ => unknown "write"

def method : Value → Value → Expr Frame
  | .binding Role.stack, .text "add" => pureE (.symbol "push")
  | .binding Role.stack, .text "remove" => pureE (.symbol "pop")
  | .binding Role.seen, .text "add" => pureE (.symbol "mark")
  | .binding Role.result, .text "append" => pureE (.symbol "emit")
  | .binding Role.edges, .text "get" => pureE (.symbol "neighbors")
  | .tuple [.obj y], .text Role.vertex => pureE (.obj y)
  | .items p, .text "index" => pureE (.tuple [.symbol "position", .items p])
  | .text " -> ", .text "join" => pureE (.symbol "join")
  | .binding Role.owner, .text Role.ownerName => pureE (.text "")
  | _, _ => unknown "attribute"

def invoke (next : Rec) (x : Nat) : Value → List Value → Expr Frame
  | .symbol "push", [.symbol "here"] => fun s => (.ok .nil, {s with active := x :: s.active})
  | .symbol "pop", [.symbol "here"] => fun s =>
    if s.active.head? == some x then (.ok .nil, {s with active := s.active.tail})
    else unknown "pop" s
  | .symbol "mark", [.symbol "here"] => fun s => (.ok .nil, {s with seen := x :: s.seen})
  | .symbol "emit", [.symbol "here"] => fun s => (.ok .nil, {s with output := x :: s.output})
  | .symbol "neighbors", [.symbol "here", .tuple []] => pureE (.symbol "edges")
  | .binding Role.visit, [.obj y, .items p] => fun s =>
    if ids p = some (y::s.active).reverse then response s.active (next s.active y s.seen)
    else unknown "invalid child path" s
  | .binding Role.diagnostic, [.symbol "record", .text "cycle", .text _] =>
    fun s => (.ok .nil,{s with reported := true})
  | .tuple [.symbol "position", .items p], [.symbol "here"] =>
    if x ∈ (ids p).getD [] then pureE (.symbol "offset") else unknown "absent vertex"
  | .symbol "join", [.symbol "rendering"] => pureE (.text "")
  | _, _ => unknown "call"

def machine (next : Rec) (g : Graph) (roots : Option (List Nat)) (x : Nat) (ancestors : List Nat)
    : Machine Frame where
  readVar := lookup roots ancestors x
  writeVar := store x
  truth := fun v => match v with
    | .bool b => pureE b
    | _ => unknown "truth"
  binary := fun op key bag => match op, key, bag with
    | "In", .symbol "here", .binding Role.seen => fun s => (.ok (.bool (decide (x ∈ s.seen))),s)
    | "In", .symbol "here", .binding Role.stack => fun s => (.ok (.bool (decide (x ∈ s.active))),s)
    | _, _, _ => unknown "membership"
  attr := method
  invoke := invoke next x
  index := fun v k => match v,k with
    | .binding Role.record, .symbol "here" => pureE (.symbol "record")
    | .items _, .symbol "suffix" => pureE (.symbol "witness")
    | .binding Role.order, .binding Role.indexArg => pureE (.symbol "rank")
    | _, _ => unknown "index"
  closure := fun name params captures body =>
    match name,params,captures with
    | "<lambda>", [⟨"positional",Role.indexArg,none⟩], [] => fun s =>
      match body {s with inKey := true} with
      | (.error (.returned (.symbol "rank")),_) => (.ok (.symbol "key"),s)
      | _ => unknown "rank" s
    | _,_,_ => unknown "closure"
  invokeNamed := fun fn args kwargs => match fn,args,kwargs with
    | .binding "sorted",[.symbol "edges"],[("key",.symbol "key")] =>
      pureE (.items ((g x).map Value.obj))
    | _,_,_ => unknown "named call"
  -- Only the diagnostic witness is abstracted as renderable. In particular,
  -- a generator over a path may perform writes and cannot be discarded.
  generator := fun src _ => match src with
    | .symbol "witness" => pureE (.symbol "rendering")
    | _ => unknown "generator outside rendering"
  makeSlice := fun start upper stride => match start, upper, stride with
    | .symbol "offset", .nil, .nil => pureE (.symbol "suffix")
    | _, _, _ => unknown "unsupported slice"
  formatValue := fun _ _ => pureE (.text "")

-- A successful call has to restore the stack and agree on membership and
-- publication. An unsupported operation is never a cycle or an acceptance.
def finish (active : List Nat) : Result → Outcome
  | (.error (.raised (.tuple [.symbol "cycle", .obj y])), _) => .error (some y)
  | (.error (.returned .nil), {halted := some x, ..}) => .error (some x)
  | (.ok (),s) | (.error (.returned .nil),s) =>
    if s.halted = none ∧ s.active = active ∧ s.seen = s.output ∧ s.reported = false then .ok s.output
    else .error none
  | _ => .error none

def runVisit (g : Graph) : Nat → Rec
  | 0 => fun _ _ _ => .error none
  | fuel+1 => fun a x ds =>
    let m := machine (runVisit g fuel) g none x a
    finish a (callback m (frame a ds))

def run (g : Graph) (nodes : List Nat) : Outcome :=
  let m := machine (runVisit g (nodes.length + 1)) g (some nodes) 0 []
  match finish [] (driver m (frame [] [])) with
  | .error e => .error e
  | .ok ds => .ok ds.reverse


variable (next : Rec) (g : Graph) (roots : Option (List Nat)) (x : Nat)
variable (parents : List Nat)
local notation "M" => machine next g roots x parents

-- Prove the two calls before specialising the machine. These equations
-- cannot identify a row with its key or an outer row with the inner cursor.
theorem childBinding {S : Type} (m : Machine S) :
    innerIteration m =
    let child := m.readVar Role.cursor
    let path := sequenceParts [bindE (m.readVar Role.trail) m.asList,
                               bindE child (fun v => pureE [v])]
    bindE (call m (m.readVar Role.visit)
      [child, bindE path (fun vs => pureE (.items vs))]) (fun _ => AstichiLean.skip) := rfl

theorem rootBinding {S : Type} (m : Machine S) :
    outerIteration m =
    let id := both m.attr (m.readVar Role.rootRow) (pureE (.text Role.vertex))
    AstichiLean.seq
      (bindE (call m (m.readVar Role.visit)
        [id,bindE (evalAll [id]) (fun vs => pureE (.items vs))]) (fun _ => AstichiLean.skip))
      (branch m (m.readVar Role.errorFlag) (stop .broke) AstichiLean.skip) := rfl

theorem innerStep (ds : List Nat) (y : Nat) :
    AstichiLean.seq ((M).writeVar Role.cursor (.obj y)) (innerIteration M) (frame (x::parents) ds) =
      encode (x::parents) (next (x::parents) y ds) := by
  rw [childBinding]
  simp only [AstichiLean.seq,bindE, machine,Role.cursor,Role.visit,Role.trail,
    lookup,store,call,evalAll,frame,sequenceParts,pureE, invoke,
    List.flatten_cons,List.flatten_nil,List.append_nil,pathStep,ite_true]
  cases next (x::parents) y ds <;> rfl

theorem outerStep (ds : List Nat) (y : Nat) :
    AstichiLean.seq ((M).writeVar Role.rootRow (.obj y)) (outerIteration M) (frame [] ds) =
      encode [] (next [] y ds) := by
  rw [rootBinding]
  simp only [AstichiLean.seq,bindE, machine,Role.visit,Role.rootRow,Role.vertex,
    lookup,store,call,evalAll,frame,pureE,invoke,method,both,ids,
    Option.map_some,List.reverse_singleton,ite_true]
  cases next [] y ds <;> rfl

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
      (bindE (invoke next x (.symbol "mark") [.symbol "here"]) (fun _ => AstichiLean.skip))
      (bindE (invoke next x (.symbol "emit") [.symbol "here"]) (fun _ => AstichiLean.skip)))
    (frame (x::a) ds)) = _
  simp only [beq_self_eq_true, ite_true]
  exact finishFrame _ _

theorem one (a ds : List Nat) :
    finish a (descend (machine next g none x a) (frame a ds)) =
    match scan (next (x::a)) (g x) ds with
    | .error e => .error e
    | .ok after => .ok (x::after) := by
  let m := machine next g none x a
  change finish a (AstichiLean.seq
    (forEach m Role.cursor (innerIteration m) AstichiLean.skip ((g x).map Value.obj))
    (afterLoop m) (frame (x::a) ds)) = _
  have h := loopCorrect next g none x a Role.cursor (innerIteration m)
    (x::a) (innerStep next g none x a) (g x) ds
  unfold AstichiLean.seq bindE
  rw [h]
  cases scan (next (x::a)) (g x) ds with
  | error e => cases e <;> rfl
  | ok after => exact tailCorrect next g none x a a after

theorem entry (a ds : List Nat) :
    guardA M (frame a ds) =
      if x ∈ ds then (.error (.returned .nil),frame a ds) else (.ok (),frame a ds) := by
  change ((if decide (x ∈ ds) then _ else AstichiLean.skip) (frame a ds)) = _
  by_cases h : x ∈ ds <;> simp only [h,decide_true,decide_false,ite_true,ite_false,Bool.false_eq_true] <;> rfl

-- After a report, further callbacks must return without visiting more nodes.
theorem alreadyReported (s : Frame) :
    let m := { M with readVar := fun k =>
      if k = Role.errorFlag then pureE (.bool true) else (M).readVar k }
    callback m s = (.error (.returned .nil),s) := by rfl

theorem backEdge (ds : List Nat) :
    guardB M (frame parents ds) =
      if x ∈ parents then (.error (.returned .nil),
      { frame parents ds with reported := true, halted := some x, hasWitness := true, hasNames := true }) else (.ok (),frame parents ds) := by
  change ((if decide (x ∈ parents) then _ else AstichiLean.skip) (frame parents ds)) = _
  by_cases h : x ∈ parents <;> simp only [h,decide_true,decide_false,ite_true,ite_false,Bool.false_eq_true] <;> try rfl
  have hit : x ∈ (ids (path parents x)).getD [] := by rw [path,idsMap]; simp
  simp only [bindE,both, machine, lookup, pureE, method, sliceValue, invoke,
    frame,AstichiLean.seq,call,evalAll,hit,ite_true]
  rfl

theorem refinement (fuel : Nat) : runVisit g fuel = visit g fuel := by
  induction fuel with
  | zero => funext a u ds; rw [runVisit,visit]
  | succ n ih =>
    funext a u ds
    rw [runVisit,visit,ih]
    let m := machine (visit g n) g none u a
    change finish a (AstichiLean.seq (guardA m) (AstichiLean.seq (guardB m) (descend m)) (frame a ds)) = _
    have ha := entry (visit g n) g none u a a ds
    have hb := backEdge (visit g n) g none u a ds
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
  let m := machine step g (some nodes) 0 []
  have h := loopCorrect step g (some nodes) 0 [] Role.rootRow (outerIteration m)
    [] (outerStep step g (some nodes) 0 []) nodes []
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

-- Check the counter binder, lexical capture and full two-statement body
-- together. The final delivery action is supplied by the generated fragment.
theorem reporterBinding {S : Type} (m : Machine S) :
    reporterSetup m =
    AstichiLean.seq (m.writeVar Role.errorCount (.int 0))
    (define m Role.diagnostic [] (makeFunction m Role.diagnostic
      [⟨"positional",Role.rootRow,none⟩,⟨"positional",Role.suffix,none⟩,
       ⟨"positional",Role.detail,none⟩]
      [Role.errorCount] (AstichiLean.seq (increment m) (deliver m)))) := rfl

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
  readVar := fun k => pureE (.binding k)
  attr := fun obj key => match obj,key with
    | .binding Role.context,.text "records" => pureE (.symbol "records")
    | _,_ => unknown "attribute"
  invoke := fun f args => match f,args with
    | .symbol "records",[.binding k] => pureE (.items ((rows k).map Value.obj))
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
#print axioms childBinding
#print axioms rootBinding
#print axioms alreadyReported
#print axioms reporterBinding
#print axioms setupBinding
#print axioms firstReport
#print axioms fromRecords
end Verification
