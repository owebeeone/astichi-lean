-- Client contract for one managed setter. The package has no knowledge of these names.
open AstichiLean
namespace Example

structure State where
  vars : Locals := fun _ => none
  pending : Option Int := none

def setterMachine (active : Int → Bool) (value : Int) : Machine State where
  readVar := fun name s =>
    match name with
    | "self" => (.ok (.obj 0), s)
    | "value" => (.ok (.int value), s)
    | "VOID" => (.ok .nil, s)
    | k => ((basic.readVar k s.vars).1, s)
  writeVar := fun k v s =>
    (.ok (), {s with vars := fun n => if n = k then some v else s.vars n})
  attr := fun receiver key =>
    match receiver, key with
    | .obj 0, .text "_y_state" => pureE (.obj 1)
    | .obj 1, .text "_y_require_active_transaction" => pureE (.obj 2)
    | .obj 1, .text "_y_ensure_working_transaction" => pureE (.obj 3)
    | .obj 1, .text "working" => fun s => (.ok (s.pending.map Value.int |>.getD .nil), s)
    | .obj 1, .text "current" => pureE (.int 0)
    | _, _ => unknown "field"
  invoke := fun method args =>
    match method, args with
    | .obj 2, [.int i] | .obj 3, [.int i] =>
        if active i then pureE .nil else stop (.raised (.text "inactive"))
    | _, _ => unknown "method"
  putAttr := fun target key value' =>
    match target, key, value' with
    | .obj 1, .text "working", .int v => fun s => (.ok (), {s with pending := some v})
    | _, _, _ => unknown "slot"
  truth := fun v s => ((basic.truth v s.vars).1, s)
  binary := fun op x y =>
    match op, x, y with
    | "IsNot", .nil, .nil => pureE (.bool false)
    | "IsNot", .int _, .nil => pureE (.bool true)
    | "Is", .int a, .int b =>
        if a != b then pureE (.bool false) else unknown "equal integer identity"
    | _, _, _ => fun s => ((basic.binary op x y s.vars).1, s)

-- The continuation may have arbitrary effects. It cannot run after a rejected guard.
theorem rejected (active : Int → Bool) (key value : Int) (body : Option (Block State))
    (s : State) (off : active key = false) :
    let outcome := openSetter (setterMachine active value) (.int key)
      (.text "working") (.text "current") body s
    outcome.1 = .error (.raised (.text "inactive")) ∧ outcome.2.pending = s.pending := by
  simp [openSetter, setterMachine, AstichiLean.seq, both, call, bindE, pureE, evalAll, stop, basic, off]

def onlyDefault (i : Int) := i == 0
def machine := setterMachine onlyDefault 7

-- The comparison names two locals in the setter. Supply their spellings at use.
theorem plugIdentity {S : Type} (m : Machine S) (old new : String) :
    openSetter m (.int 1) (.text "working") (.text "current")
      (some (identityGuard m old new)) = asIdentity m old new := rfl

example : (asDefault machine {}).1 = .error (.raised (.text "inactive")) := by rfl
example : (asIdentity machine "current" "next_value" {}).1 =
    .error (.raised (.text "inactive")) := by rfl
example : (asIdentity (setterMachine (fun i => i == 1) 7) "current" "next_value" {}).2.pending =
    some 7 := by rfl
example : (asDefault (setterMachine (fun i => i == 1) 7) {}).2.pending = some 7 := by rfl

theorem wrongGroup : (wrong machine {}).2.pending = some 7 := by rfl

#print axioms rejected
#print axioms wrongGroup
end Example
