
def numbers (line : String) : Array Nat := Id.run do
  let mut row := #[]
  let mut n := 0
  for ch in line.toUTF8.data do
    if ch == 10 || ch == 32 then
      row := row.push n
      n := 0
    else
      n := n * 10 + (ch.toNat - 48)
  return row

def main (args : List String) : IO Unit := do
  let t ← IO.monoNanosNow
  let some root := args.head? | throw <| IO.userError "supply verified Lean root"
  initSearchPath root
  let env ← importModules #[{module := `Init}] {}
  let k := env.toKernelEnv
  let input ← IO.getStdin
  let startup := (← IO.monoNanosNow) - t
  let mut construction := 0
  let mut checks := 0
  let mut count := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let a ← IO.monoNanosNow
    let proof := claim (numbers line)
    let b ← IO.monoNanosNow
    construction := construction + b - a
    match k.addDecl {} proof with
    | .ok _ => IO.println "ACCEPT"
    | .error _ => IO.println "REJECT"
    checks := checks + (← IO.monoNanosNow) - b
    count := count + 1
  IO.eprintln s!"timing {count} {startup} {construction} {checks}"
