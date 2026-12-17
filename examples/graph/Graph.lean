-- Graph specification and invariant proofs adapted from the YIDL
-- traversal experiment. No recognizer or generated inputs are imported.
namespace Traversal
-- A row's successors are its providers, in the order the traversal sees them.
abbrev Graph := Nat → List Nat
abbrev Outcome := Except (Option Nat) (List Nat)

def scan (step : Nat → List Nat → Outcome) : List Nat → List Nat → Outcome
  | [], done => .ok done
  | x :: xs, done =>
    match step x done with
    | .error err => .error err
    | .ok next => scan step xs next

-- On the first diagnostic the eventual partial order is unobservable.
-- The list of finished vertices is kept in reverse for constant time insertion.

def visit (g : Graph) : Nat → List Nat → Nat → List Nat → Outcome
  | 0, _, _, _ => .error none
  | fuel + 1, active, x, done =>
    if x ∈ done then .ok done
    else if x ∈ active then .error (some x)
    else
      match scan (fun y => visit g fuel (x :: active) y) (g x) done with
      | .error err => .error err
      | .ok next => .ok (x :: next)

def traverse (g : Graph) (nodes : List Nat) : Outcome :=
  match scan (visit g (nodes.length + 1) []) nodes [] with
  | .error err => .error err
  | .ok order => .ok order.reverse
variable {g : Graph} {nodes active done : List Nat} {x y z : Nat}

-- A path has positive length. A visit to a shared provider is not itself a cycle.
inductive Path (g : Graph) : Nat → Nat → Prop
  | step {u v} (edge : v ∈ g u) : Path g u v
  | cons {u v w} (edge : v ∈ g u) (rest : Path g v w) : Path g u w

theorem Path.extend (p : Path g x y) (edge : z ∈ g y) : Path g x z := by
  induction p with
  | step e => exact .cons e (.step edge)
  | cons e _ ih => exact .cons e (ih edge)

def Closed (g : Graph) (nodes : List Nat) : Prop :=
  ∀ u ∈ nodes, g u ⊆ nodes

def Cyclic (g : Graph) (nodes : List Nat) : Prop :=
  ∃ u ∈ nodes, Path g u u

def Ordered (g : Graph) : List Nat → Prop
  | [] => True
  | x :: xs => x ∉ xs ∧ g x ⊆ xs ∧ Ordered g xs

theorem closedDone (h : Ordered g done) : Closed g done := by
  induction done with
  | nil => simp [Closed]
  | cons a rest ih =>
    obtain ⟨_, edges, tail⟩ := h
    intro u hu
    apply List.subset_cons_of_subset
    rcases List.mem_cons.mp hu with rfl | h'
    · exact edges
    · exact ih tail u h'

theorem pathIn (h : Ordered g done) (p : Path g x y) (hx : x ∈ done) : y ∈ done := by
  induction p with
  | step edge => exact closedDone h _ hx edge
  | cons edge _ ih => exact ih (closedDone h _ hx edge)

theorem noCycle (h : Ordered g done) (hx : x ∈ done) : ¬ Path g x x := by
  induction done with
  | nil => simp at hx
  | cons a rest ih =>
    obtain ⟨fresh, edges, tail⟩ := h
    rcases List.mem_cons.mp hx with rfl | hx
    · intro p
      apply fresh
      cases p with
      | step e => exact edges e
      | cons e p => exact pathIn tail p (edges e)
    · exact ih tail hx

structure Valid (g : Graph) (nodes active done : List Nat) : Prop where
  ordered : Ordered g done
  inside : done ⊆ nodes
  separate : ∀ u ∈ active, u ∉ done

def Spec (g : Graph) (nodes active before targets : List Nat) : Outcome → Prop
  | .error none => False
  | .error (some u) => u ∈ nodes ∧ Path g u u
  | .ok after => Valid g nodes active after ∧ before ⊆ after ∧ targets ⊆ after

theorem scanCorrect {step : Nat → List Nat → Outcome} {xs : List Nat}
    (each : ∀ u ∈ xs, ∀ seen, Valid g nodes active seen →
      Spec g nodes active seen [u] (step u seen))
    (valid : Valid g nodes active done) :
    Spec g nodes active done xs (scan step xs done) := by
  induction xs generalizing done with
  | nil => exact ⟨valid, List.Subset.refl _, by simp⟩
  | cons u us ih =>
    have first := each u (by simp) done valid
    rw [scan]
    cases h : step u done with
    | error e =>
      rw [h] at first
      cases e <;> exact first
    | ok next =>
      rw [h] at first
      obtain ⟨va, before, head⟩ := first
      have tail := ih (fun v hv => each v (List.mem_cons_of_mem _ hv)) va
      change Spec _ _ _ _ _ (scan step us next)
      cases h' : scan step us next with
      | error e =>
        rw [h'] at tail
        cases e <;> exact tail
      | ok final =>
        rw [h'] at tail
        obtain ⟨vf, extension, rest⟩ := tail
        refine ⟨vf, before.trans extension, ?_⟩
        intro v hv
        rcases List.mem_cons.mp hv with rfl | hv
        · exact extension (head (by simp))
        · exact rest hv

theorem visitCorrect (closed : Closed g nodes) (fuel : Nat)
    (within : active ⊆ nodes) (distinct : active.Nodup)
    (depth : nodes.length < active.length + fuel)
    (hx : x ∈ nodes) (ancestors : ∀ a ∈ active, Path g a x)
    (valid : Valid g nodes active done) :
    Spec g nodes active done [x] (visit g fuel active x done) := by
  induction fuel generalizing active x done with
  | zero =>
    have := distinct.length_le_of_subset within
    omega
  | succ fuel ih =>
    rw [visit]
    by_cases seen : x ∈ done
    · rw [ite_eq_left seen]
      exact ⟨valid, List.Subset.refl _, by simpa using seen⟩
    rw [ite_eq_right seen]
    by_cases back : x ∈ active
    · rw [ite_eq_left back]
      exact ⟨hx, ancestors x back⟩
    rw [ite_eq_right back]
    have deeper : Valid g nodes (x :: active) done := by
      refine ⟨valid.ordered, valid.inside, ?_⟩
      intro a ha
      rcases List.mem_cons.mp ha with rfl | ha
      · exact seen
      · exact valid.separate a ha
    have children : Spec g nodes (x :: active) done (g x)
        (scan (fun y => visit g fuel (x :: active) y) (g x) done) := by
      refine scanCorrect ?_ deeper
      intro u hu visited ok
      apply ih _ (List.nodup_cons.mpr ⟨back, distinct⟩) _ (closed x hx hu) _ ok
      · intro v hv
        rcases List.mem_cons.mp hv with rfl | hv
        · exact hx
        · exact within hv
      · simp only [List.length_cons]
        omega
      · intro a ha
        rcases List.mem_cons.mp ha with rfl | ha
        · exact .step hu
        · exact (ancestors a ha).extend hu
    cases h : scan (fun y => visit g fuel (x :: active) y) (g x) done with
    | error e =>
      rw [h] at children
      cases e <;> exact children
    | ok next =>
      rw [h] at children
      obtain ⟨ok, extended, providers⟩ := children
      refine ⟨⟨⟨ok.separate x (by simp), providers, ok.ordered⟩, ?_, ?_⟩,
              List.subset_cons_of_subset _ extended, by simp⟩
      · intro v hv
        rcases List.mem_cons.mp hv with rfl | hv
        · exact hx
        · exact ok.inside hv
      · intro a ha ha'
        rcases List.mem_cons.mp ha' with rfl | ha'
        · exact back ha
        · exact ok.separate a (List.mem_cons_of_mem _ ha) ha'

def Verdict (g : Graph) (nodes : List Nat) : Outcome → Prop
  | .error none => False
  | .error (some u) => u ∈ nodes ∧ Path g u u
  | .ok order => Ordered g order.reverse ∧ nodes ⊆ order.reverse ∧ order.reverse ⊆ nodes

theorem traversalCorrect (closed : Closed g nodes) : Verdict g nodes (traverse g nodes) := by
  have run : Spec g nodes [] [] nodes
      (scan (visit g (nodes.length + 1) []) nodes []) := by
    refine scanCorrect ?_ ⟨by simp [Ordered], by simp, by simp⟩
    intro u hu seen valid
    exact visitCorrect closed _ (by simp) (by simp) (by simp) hu (by simp) valid
  unfold traverse
  cases h : scan (visit g (nodes.length + 1) []) nodes [] with
  | error e =>
    rw [h] at run
    cases e <;> exact run
  | ok next =>
    rw [h] at run
    obtain ⟨valid, _, covered⟩ := run
    simp only [Verdict, List.reverse_reverse]
    exact ⟨valid.ordered, covered, valid.inside⟩

theorem acceptsIffAcyclic (closed : Closed g nodes) :
    (∃ order, traverse g nodes = .ok order) ↔ ¬ Cyclic g nodes := by
  have result := traversalCorrect closed
  cases h : traverse g nodes with
  | error e =>
    rw [h] at result
    cases e with
    | none => exact False.elim result
    | some u =>
      have cyc : Cyclic g nodes := ⟨u, result⟩
      simp [cyc]
  | ok order =>
    rw [h] at result
    obtain ⟨ordered, covered, _⟩ := result
    constructor
    · rintro _ ⟨u, inside, cycle⟩
      exact noCycle ordered (covered inside) cycle
    · exact fun _ => ⟨order, rfl⟩

theorem rejectsIffCycle (closed : Closed g nodes) :
    (∃ u, traverse g nodes = .error (some u)) ↔ Cyclic g nodes := by
  have result := traversalCorrect closed
  have accept := acceptsIffAcyclic closed
  cases h : traverse g nodes with
  | error e =>
    rw [h] at result
    cases e with
    | none => exact False.elim result
    | some u => exact ⟨fun _ => ⟨u, result⟩, fun _ => ⟨u, rfl⟩⟩
  | ok order =>
    have acyclic := accept.mp ⟨order, h⟩
    simp [acyclic]

theorem uniqueDone (h : Ordered g done) : done.Nodup := by
  induction done with
  | nil => simp
  | cons u us ih =>
    obtain ⟨fresh, _, tail⟩ := h
    exact List.nodup_cons.mpr ⟨fresh, ih tail⟩

theorem earlier (h : Ordered g done) (hx : x ∈ done) :
    ∃ pre post, done.reverse = pre ++ x :: post ∧ g x ⊆ pre := by
  induction done with
  | nil => simp at hx
  | cons u us ih =>
    obtain ⟨_, providers, tail⟩ := h
    rcases List.mem_cons.mp hx with rfl | hx
    · refine ⟨us.reverse, [], by simp, ?_⟩
      intro y hy
      exact List.mem_reverse.mpr (providers hy)
    · obtain ⟨pre, post, eq, before⟩ := ih tail hx
      exact ⟨pre, post ++ [u], by simp [eq], before⟩

theorem orderedOnce (closed : Closed g nodes) {order : List Nat}
    (ok : traverse g nodes = .ok order) :
    order.Nodup ∧ (∀ u, u ∈ order ↔ u ∈ nodes) ∧
    (∀ u ∈ nodes, ∃ pre post, order = pre ++ u :: post ∧ g u ⊆ pre) := by
  have result := traversalCorrect closed
  rw [ok] at result
  obtain ⟨ordered, covered, inside⟩ := result
  refine ⟨?_, ?_, ?_⟩
  · exact (List.reverse_perm order).nodup (uniqueDone ordered)
  · exact fun u => ⟨fun hu => inside (List.mem_reverse.mpr hu),
                    fun hu => List.mem_reverse.mp (covered hu)⟩
  · intro u hu
    simpa using earlier ordered (covered hu)

end Traversal
