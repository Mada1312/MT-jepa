"""Public transition-system interpreter. No keys or hidden instructions.

A visible binary edge is a guarded instruction in a nondeterministic program.
Source -1 loads an entry state. A destination of -2 signals a failed assertion.
All paths are explored, including loops up to the first repeated configuration.
These are finite control-flow tasks, not Python synthesis or general execution.
"""


def at(i):
    return i


def regs(i):
    return divmod(i, 8)


def stack(i):
    return i // 16, (i // 4) % 4, i % 4


def execute(row):
    """Return the reachable integer labels and whether a trap can occur."""
    header = row["statement"]
    encode, = [fn for pred, fn in [('AtPC', at), ('InRegs', regs), ('OnStack', stack)]
               if '(' + pred + ' : ' in header]
    index = {encode(i): i for i in range(row["nodes"])}
    assert len(index) == row["nodes"]
    pending, code = [], {}
    for src, dst in row["edges"]:
        if src == -1:
            pending.append(encode(dst))
            continue
        before = encode(src)
        if dst == -2:
            op = None
        elif encode is at:
            op = dst - src                         # signed relative jump
        elif encode is regs:
            x, y = encode(dst)
            op = x ^ before[0], y ^ before[1]    # two-register XOR update
        else:
            after = encode(dst)
            n = 0
            while n < len(after) and before[n] == after[n]:
                n += 1
            op = len(before) - n, after[n:]      # replace the top of the stack
        code.setdefault(before, []).append(op)
    reached, trapped = set(), False
    while pending:
        state = pending.pop()
        if state in reached:
            continue
        reached.add(state)
        for op in code.get(state, ()):
            if op is None:
                trapped = True
            elif encode is at:
                pending.append(state + op)
            elif encode is regs:
                pending.append((state[0] ^ op[0], state[1] ^ op[1]))
            else:
                pop, push = op
                pending.append(state[:len(state) - pop] + push)
    return {index[s] for s in reached}, trapped
