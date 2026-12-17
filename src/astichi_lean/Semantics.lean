import Std
set_option autoImplicit false
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

namespace AstichiLean

inductive Value where
  | nil
  | bool (b : Bool)
  | int (i : Int)
  | text (s : String)
  | obj (id : Nat)
  -- Client capabilities and symbolic references cannot be forged by Python literals.
  | symbol (tag : String)
  | binding (name : String)
  | items (xs : List Value)
  | tuple (xs : List Value)
  deriving Repr

inductive Exit where
  | returned (value : Value)
  | raised (exception : Value)
  | broke
  | continued
  | unsupported (operation : String)
  deriving Repr

-- State survives an abrupt exit. Only a normal result invokes the continuation.
abbrev Effect (S α : Type) := S → Except Exit α × S
abbrev Expr (S : Type) := Effect S Value
abbrev Block (S : Type) := Effect S Unit

-- Contributions are delayed computations. Splicing them has no runtime effects.
structure Operand (S : Type) where
  value : Expr S
  test : Effect S Bool

structure Arguments (S : Type) where
  positional : List (Expr S)
  keywords : List (String × Expr S)

structure Param (α : Type) where
  kind : String
  name : String
  defaultValue : Option α

abbrev Parameters (S : Type) := List (Param (Expr S))
abbrev Clause (S : Type) := Block S → Block S

variable {S α β : Type}

def pureE (x : α) : Effect S α := fun s => (.ok x, s)
def stop (e : Exit) : Effect S α := fun s => (.error e, s)
def bindE (a : Effect S α) (k : α → Effect S β) : Effect S β := fun s =>
  match a s with
  | (.ok x, t) => k x t
  | (.error e, t) => (.error e, t)

def skip : Block S := pureE ()
def seq (a b : Block S) : Block S := bindE a (fun _ => b)
def unknown (msg : String) : Effect S α := stop (.unsupported msg)

structure Machine (S : Type) where
  fuel : Nat := 0
  readVar : String → Expr S
  writeVar : String → Value → Block S
  deleteVar : String → Block S := fun _ => unknown "delete"
  loadImport : String → String → Expr S := fun _ _ => unknown "import"
  closure : String → List (Param Value) → List String → Block S → Expr S :=
    fun _ _ _ _ => unknown "function"
  buildClass : String → List Value → Block S → Expr S := fun _ _ _ => unknown "class"
  context : Value → Block S → Block S := fun _ _ => unknown "context"
  formatValue : String → Value → Expr S := fun _ _ => unknown "format"
  mapping : List (Value × Value) → Expr S := fun _ => unknown "mapping"
  makeSet : List Value → Expr S := fun _ => unknown "set"
  makeSlice : Value → Value → Value → Expr S := fun _ _ _ => unknown "slice"
  generator : Value → (Value → Effect S (List Value)) → Expr S :=
    fun _ _ => unknown "generator"
  truth : Value → Effect S Bool
  binary : String → Value → Value → Expr S
  attr : Value → Value → Expr S := fun _ _ => unknown "attribute"
  putAttr : Value → Value → Value → Block S := fun _ _ _ => unknown "attribute store"
  index : Value → Value → Expr S := fun _ _ => unknown "subscription"
  putIndex : Value → Value → Value → Block S := fun _ _ _ => unknown "subscription store"
  invoke : Value → List Value → Expr S := fun _ _ => unknown "call"
  invokeNamed : Value → List Value → List (String × Value) → Expr S :=
    fun _ _ _ => unknown "named call"
  asList : Value → Effect S (List Value) := fun v => match v with
    | .items xs | .tuple xs => pureE xs
    | _ => unknown "iteration"
  rank : Value → String → Effect S Int := fun _ _ => unknown "sort key"

def choose (test : Effect S Bool) (yes no : Effect S α) : Effect S α :=
  bindE test fun b => if b then yes else no

def branch (m : Machine S) (test : Expr S) (yes no : Effect S α) : Effect S α :=
  choose (bindE test m.truth) yes no

def short (m : Machine S) (conjunction : Bool) (a b : Expr S) : Expr S :=
  bindE a fun x => bindE (m.truth x) fun yes => if yes == conjunction then b else pureE x

def both (f : Value → Value → Effect S α) (a b : Expr S) : Effect S α :=
  bindE a fun x => bindE b fun y => f x y

def assign (f : Value → Value → Value → Block S) (a b rhs : Expr S) : Block S :=
  bindE rhs fun v => both (fun x y => f x y v) a b

def evalAll : List (Effect S α) → Effect S (List α)
  | [] => pureE []
  | a :: rest => bindE a fun x => bindE (evalAll rest) fun xs => pureE (x :: xs)

def call (m : Machine S) (callee : Expr S) (args : List (Expr S)) : Expr S :=
  bindE callee fun f => bindE (evalAll args) (m.invoke f)

def callArgs (m : Machine S) (callee : Expr S) (args : Arguments S) : Expr S :=
  match args.keywords with
  | [] => call m callee args.positional
  | keywords =>
    let names := keywords.map Prod.fst
    if names.eraseDups.length != names.length then unknown "duplicate keyword"
    else
      bindE callee fun f =>
        bindE (evalAll args.positional) fun xs =>
          bindE (evalAll (keywords.map fun (key, arg) =>
            bindE arg fun v => pureE (key, v))) (m.invokeNamed f xs)

def sortedBy (m : Machine S) (src : Expr S) (key : String) : Expr S :=
  bindE src fun rows => bindE (m.asList rows) fun xs =>
    bindE (evalAll (xs.map fun x => bindE (m.rank x key) fun i => pureE (i, x))) fun pairs =>
      pureE (.items ((pairs.mergeSort fun a b => decide (a.1 ≤ b.1)).map Prod.snd))

def sortArguments (m : Machine S) (args : Arguments S) (key : String) : Expr S :=
  match args.positional, args.keywords with
  | [rows], [] => sortedBy m rows key
  | _, _ => unknown "sorted arguments"

def forEach (m : Machine S) (name : String) (body exhausted : Block S) :
    List Value → Block S
  | [] => exhausted
  | v :: vs => fun s =>
    match seq (m.writeVar name v) body s with
    | (.ok (), t) | (.error .continued, t) => forEach m name body exhausted vs t
    | (.error .broke, t) => (.ok (), t)
    | (.error e, t) => (.error e, t)

def loop (m : Machine S) (name : String) (src : Expr S) (body exhausted : Block S) : Block S :=
  bindE src fun v => bindE (m.asList v) (forEach m name body exhausted)

def whileLoop (test : Effect S Bool) (body exhausted : Block S) : Nat → Block S
  | 0 => bindE test fun b => if b then unknown "loop limit" else exhausted
  | n + 1 => bindE test fun b => if b then (fun s =>
    match body s with
    | (.ok (), t) | (.error .continued, t) => whileLoop test body exhausted n t
    | (.error .broke, t) => (.ok (), t)
    | (.error e, t) => (.error e, t)) else exhausted

def collect (m : Machine S) (name : String) (src : Expr S)
    (projectRow : Machine S → Effect S (List Value)) : Expr S :=
  bindE src fun v => bindE (m.asList v) fun xs =>
    bindE (evalAll (xs.map fun x => projectRow
      {m with readVar := fun k => if k = name then pureE x else m.readVar k}))
      fun rows => pureE (.items rows.flatten)

-- A small reference interpretation. Unsupported cases propagate distinct evidence.
abbrev Locals := String → Option Value

def scalarTruth : Value → Effect Locals Bool
  | .nil => pureE false
  | .bool b => pureE b
  | .int n => pureE (n != 0)
  | .text t => pureE (!t.isEmpty)
  | .items xs => pureE (!xs.isEmpty)
  | .tuple xs => pureE (!xs.isEmpty)
  | .obj _ | .symbol _ | .binding _ => unknown "object truth"

def scalarBinary (op : String) (x y : Value) : Expr Locals :=
  match x, y with
  | .int a, .int b =>
    match op with
    | "Add" | "IAdd" => pureE (.int (a+b))
    | "Sub" | "ISub" => pureE (.int (a-b))
    | "Mult" | "IMult" => pureE (.int (a*b))
    | "Eq" => pureE (.bool (a == b))
    | "NotEq" => pureE (.bool (a != b))
    | "Lt" => pureE (.bool (decide (a < b)))
    | "LtE" => pureE (.bool (decide (a ≤ b)))
    | "Gt" => pureE (.bool (decide (a > b)))
    | "GtE" => pureE (.bool (decide (a ≥ b)))
    | _ => unknown op
  | .bool a, .bool b =>
    if op == "Eq" || op == "Is" then pureE (.bool (a == b))
    else if op == "NotEq" || op == "IsNot" then pureE (.bool (a != b))
    else unknown op
  | .text a, .text b =>
    if op == "Eq" then pureE (.bool (a == b))
    else if op == "NotEq" then pureE (.bool (a != b))
    else unknown op
  | _, _ => unknown op

def basic : Machine Locals where
  readVar := fun k s => match s k with
    | some v => (.ok v, s)
    | none => (.error (.unsupported ("unbound " ++ k)), s)
  writeVar := fun k v s => (.ok (), fun j => if j = k then some v else s j)
  deleteVar := fun k s => match s k with
    | none => (.error (.unsupported ("unbound " ++ k)), s)
    | some _ => (.ok (), fun j => if j = k then none else s j)
  formatValue := fun mode x => match x with
    | .int i => pureE (.text (toString i))
    | .text t => if mode == "r" then unknown "string repr" else pureE (.text t)
    | _ => unknown "format"
  truth := scalarTruth
  binary := scalarBinary

theorem stopSeq (early : Exit) (rest : Block S) :
    seq (stop early) rest = stop early := rfl

end AstichiLean

namespace AstichiLean
variable {S α : Type}

-- Decorator expressions run before defaults and bases. Applications run inside out.
def define (m : Machine S) (name : String) (decorators : List (Expr S))
    (make : Expr S) : Block S :=
  bindE (evalAll decorators) fun ds =>
    bindE (ds.foldr (fun d inner => bindE inner fun v => m.invoke d [v]) make)
      (m.writeVar name)

def makeFunction (m : Machine S) (name : String) (ps : Parameters S)
    (captures : List String) (body : Block S) : Expr S :=
  bindE (evalAll (ps.map fun p => match p.defaultValue with
    | none => pureE (Param.mk p.kind p.name none)
    | some e => bindE e fun v => pureE (Param.mk p.kind p.name (some v))))
    fun args => m.closure name args captures body

def handleRaised (m : Machine S) (body : Block S) (name : Option String)
    (handler : Block S) : Block S := fun s =>
  match body s with
  | (.error (.raised e), t) => match name with
    | none => handler t
    | some k => bindE (m.writeVar k e) (fun _ u =>
      let (out,w) := handler u
      -- Python clears even a rebound or previously deleted exception alias.
      bindE (m.writeVar k .nil) (fun _ => bindE (m.deleteVar k) (fun _ z => (out,z))) w) t
  | other => other

def joinText : List Value → Expr S
  | [] => pureE (.text "")
  | .text x :: rest => bindE (joinText rest) fun v => match v with
    | .text y => pureE (.text (x ++ y))
    | _ => unknown "text"
  | _ => unknown "text"

def sequenceParts (parts : List (Effect S (List Value))) : Effect S (List Value) :=
  bindE (evalAll parts) fun xs => pureE xs.flatten

def unpack (m : Machine S) (names : List String) (v : Value) :
    Effect S (List (String × Value)) :=
  bindE (m.asList v) fun vs =>
    if names.length == vs.length then pureE (names.zip vs) else unknown "unpack arity"

def loopPairs (m : Machine S) (keys : List String) (body exhausted : Block S) :
    List Value → Block S
  | [] => exhausted
  | v :: rest => fun s =>
    let stores := bindE (unpack m keys v) fun bindings =>
      evalAll (bindings.map fun (k,x) => m.writeVar k x)
    match bindE stores (fun _ => body) s with
    | (.ok (),t) | (.error .continued,t) => loopPairs m keys body exhausted rest t
    | (.error .broke,t) => (.ok (),t)
    | (.error e,t) => (.error e,t)

def bindRow (m : Machine S) (destructure : Bool) (names : List String)
    (projectRow : Machine S → Effect S (List α)) (v : Value) : Effect S (List α) :=
  let row := if destructure then unpack m names v else pureE (names.zip [v])
  bindE row fun bindings =>
    projectRow {m with readVar := fun k => match bindings.reverse.lookup k with
      | some x => pureE x
      | none => m.readVar k}

def mapComp (m : Machine S) (destructure : Bool) (keys : List String) (src : Expr S)
    (projectRow : Machine S → Effect S (List (Value × Value))) : Expr S :=
  bindE src fun v => bindE (m.asList v) fun rows =>
    bindE (evalAll (rows.map (bindRow m destructure keys projectRow))) fun pairs =>
      m.mapping pairs.flatten

def sliceValue (m : Machine S) (a b c : Expr S) : Expr S :=
  bindE a fun x => bindE b fun y => bindE c (m.makeSlice x y)

end AstichiLean
