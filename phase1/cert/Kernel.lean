import Lean
open Lean

/- Read only visible binders, claimed conclusion and submitted application indices.
   A fresh theorem is checked against Init in the kernel, without proof automation. -/
def natTy := mkConst ``Nat
def listTy := mkApp (mkConst ``List [.zero]) natTy
def pairTy := mkApp2 (mkConst ``Prod [.zero,.zero]) natTy natTy
def arrow (p q : Expr) := mkForall .anonymous .default p q

def tupleExpr (a b : Nat) : Expr :=
  mkApp4 (mkConst ``Prod.mk [.zero,.zero]) natTy natTy (mkRawNatLit a) (mkRawNatLit b)

def listExpr (items : List Expr) : Expr :=
  items.foldr (fun x tail => mkApp3 (mkConst ``List.cons [.zero]) natTy x tail)
    (mkApp (mkConst ``List.nil [.zero]) natTy)

def arg (family i x : Nat) : Expr :=
  match family with
  | 0 => mkApp (mkConst ``Nat.succ)
      (mkApp2 (mkConst ``Nat.add) (mkBVar x) (mkRawNatLit i))
  | 1 => tupleExpr (i / 6) (i % 6)
  | 2 => listExpr [mkRawNatLit (i / 4), mkBVar x, mkRawNatLit (i % 4)]
  | 3 => mkRawNatLit i
  | 4 => tupleExpr (i / 8) (i % 8)
  | _ => listExpr [mkRawNatLit (i / 16), mkRawNatLit ((i / 4) % 4), mkRawNatLit (i % 4)]

def predTy (family : Nat) : Expr :=
  let dom := match family with
  | 0 | 3 => natTy
  | 1 | 4 => pairTy
  | _ => listTy
  arrow dom (mkSort .zero)

-- Public atoms are coded 2 and up. 0 means False and 1 means initial Truth.
def atom (family i depth : Nat) : Expr :=
  if i == 0 then mkConst ``False
  else mkApp (mkBVar depth) (arg family (i - 2) (depth + 1))

def claim (r : Array Nat) : Declaration := Id.run do
  let family := r[0]!
  let size := r[2]!
  let first := 3 + size * 2
  let mut pf := mkBVar (size-1-r[first]!)
  for j in [first+1:r.size] do
    pf := mkApp (mkBVar (size-1-r[j]!)) pf
  let mut ty := atom family r[1]! size
  for j in [:size] do
    let i := size-1-j
    let a := r[3+i*2]!
    let b := r[4+i*2]!
    let h := if a == 1 then atom family b i
             else arrow (atom family a i) (atom family b (i+1))
    ty := mkForall `h .default h ty
    pf := mkLambda `h .default h pf
  ty := mkForall `P .default (predTy family) ty
  pf := mkLambda `P .default (predTy family) pf
  if family == 0 || family == 2 then
    ty := mkForall `x .default natTy ty
    pf := mkLambda `x .default natTy pf
  return .thmDecl {name:=`SubmittedPath, levelParams:=[],type:=ty,value:=pf}

def main : IO Unit := do
  let env ← importModules #[{module := `Init}] {}
  let k := env.toKernelEnv
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let items := (line.trimAscii.toString.splitOn " ").map (fun s => s.toNat!)
    let proof := claim items.toArray
    match k.addDecl {} proof with
    | .ok _ => IO.println "ACCEPT"
    | .error _ => IO.println "REJECT"
