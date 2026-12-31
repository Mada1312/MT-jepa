"""Reproduce the held-out finite Horn benchmark in an empty output directory."""
from collections import Counter, deque
from pathlib import Path
import gzip
import hashlib
import json
import random
import subprocess
import sys
import tempfile

from programs import execute

N = 32
MASKS = (50, 75, 90, 95, 97, 98, 99)
DEPTHS = (3, 5, 8)
LABELS = ('PROVE', 'CONTRADICTORY', 'AMBIGUOUS')
FAMILIES = ('shifted_sequence', 'lattice_filter', 'word_rewrite',
            'relative_jump', 'register_update', 'stack_rewrite')
UNIVERSE = {(a, b) for a in range(N) for b in [*range(N), -2] if a != b}
UNIVERSE.update((-1, b) for b in range(N))
RNG = random.Random(0xe644bdef7cdb9b8d54e0694f9da2ab61)
HERE = Path(__file__).resolve().parent


def opaque():
    return '%024x' % RNG.getrandbits(96)


def language(family):
    if family == 0:
        return '(x : Nat) (Orbit : Nat → Prop)', [f'Orbit (Nat.succ (x + {i}))' for i in range(N)]
    if family == 1:
        return '(Tile : Nat × Nat → Prop)', [f'Tile ({i // 6}, {i % 6})' for i in range(N)]
    if family == 2:
        return '(x : Nat) (Word : List Nat → Prop)', [f'Word [{i // 4}, x, {i % 4}]' for i in range(N)]
    if family == 3:
        return '(AtPC : Nat → Prop)', [f'AtPC {i}' for i in range(N)]
    if family == 4:
        return '(InRegs : Nat × Nat → Prop)', [f'InRegs ({i // 8}, {i % 8})' for i in range(N)]
    return '(OnStack : List Nat → Prop)', [
        f'OnStack [{i // 16}, {(i // 4) % 4}, {i % 4}]' for i in range(N)]


def header(identifier, signature, atom, edges, goal):
    parts = ['theorem q' + identifier, signature]
    for j, (a, b) in enumerate(edges):
        target = 'False' if b == -2 else atom[b]
        formula = target if a == -1 else atom[a] + ' → ' + target
        parts.append(f'(h{j} : {formula})')
    return ' '.join(parts) + ' : ' + atom[goal]


def design(depth, width, labels):
    """Two graphs on one common core. Neither edge order nor node IDs carry roles."""
    vertices = list(range(N))
    RNG.shuffle(vertices)
    take = vertices.pop
    goal, a, b, c, z = [take() for _ in range(5)]
    fixed = []
    if depth == 3 and width >= 20:
        # Each entry branches in parallel and rejoins at its own terminal.
        cycles = []
        for entry, terminal in [(a, goal), (b, -2), (c, z)]:
            u, v = take(), take()
            fixed.extend([(entry, u), (entry, v), (u, terminal), (v, terminal)])
            cycles.append([(v, entry), (v, u)])
        loop = RNG.choice(cycles)
        source = -1
        motif = 'parallel_diamonds'
    else:
        spine = [take() for _ in range(depth - 2)]
        fixed.extend(zip([-1] + spine[:-1], spine))
        fixed.extend([(a, goal), (b, -2)])
        if width > 10 or depth < 8:
            fixed.append((c, z))
        source = spine[-1]
        if depth == 3:
            u, v, w = take(), take(), take()
            fixed.extend([(source, u), (source, v), (u, w), (v, w)])
            loop = [(w, source), (w, v)]
            motif = 'side_diamond_loop'
        else:
            k = RNG.randrange(2, len(spine))
            loop = [(spine[k], t) for t in RNG.sample(spine[:k], 2)]
            if depth == 8 and width >= 20:
                k = RNG.randrange(len(spine) - 3)
                p, q, r, s = spine[k:k + 4]
                u, v = take(), take()
                fixed.extend([(p, u), (q, v), (u, r), (u, v), (v, s)])
                motif = 'permuted_layers_loop'
            elif depth == 5:
                u = take()
                fixed.extend([(spine[0], u), (u, spine[2])])
                motif = 'diamond_loop'
            else:
                motif = 'return_loop'
    switched = [(source, t) for t in (a, b, c)]
    if labels[0] == labels[1]:
        fixed.append(switched[labels[0]])
        variants = loop
    else:
        fixed.append(RNG.choice(loop))
        variants = [switched[i] for i in labels]

    # Only unreachable sources can add padding. Match both terminal indegrees.
    for sink in [goal, -2]:
        k = max(1, width // 40) - sum(dst == sink for _, dst in fixed)
        if k > 0:
            fixed.extend((s, sink) for s in RNG.sample(vertices, k))
    extra = [(u, v) for u in vertices for v in range(N) if v not in (u, goal)]
    fixed.extend(RNG.sample(extra, width - 1 - len(fixed)))
    RNG.shuffle(fixed)
    slot = RNG.randrange(width)
    views = [fixed[:slot] + [edit] + fixed[slot:] for edit in variants]
    assert sum(x != y for x, y in zip(*views)) == 1
    assert sum(x != y for x, y in zip(*variants)) == 1
    assert all(set(v) <= UNIVERSE and len(set(v)) == width for v in views)
    pool = sorted(UNIVERSE.difference(*views))
    hidden = RNG.sample(pool, 1000 - width)
    assert all(len(set(v + hidden)) == 1000 for v in views)
    return views, goal, motif, slot, hidden


def solve(row):
    edges, goal = row['edges'], row['goal']
    # Independent shortest-path oracle. A second witness check validates all clauses.
    path = {-1: []}
    queue = deque([-1])
    while queue:
        u = queue.popleft()
        for k, (src, dst) in enumerate(edges):
            if u == src and dst not in path:
                path[dst] = path[src] + [k]
                queue.append(dst)
    if any('(' + s + ' : ' in row['statement'] for s in ('AtPC', 'InRegs', 'OnStack')):
        states, trap = execute(row)
        assert states == set(path) - {-1, -2} and trap == (-2 in path)
    if -2 in path:
        assert goal not in path
        return 1, path[-2], []
    least = set(path) - {-1}
    models = [sorted(least)]
    if goal not in least:
        models.append(sorted(least | {goal}))
    for true in models:
        assert all((a != -1 and a not in true) or b in true for a, b in edges)
    if goal in least:
        return 0, path[goal], models
    assert [goal in true for true in models] == [False, True]
    return 2, [], models


def generate():
    cases, hidden = [], []
    for mask in MASKS:
        groups = [[0, 1, 2], [3, 4, 5]]
        for group in groups:
            RNG.shuffle(group)
        RNG.shuffle(groups)
        families = groups[0] + groups[1]
        width = (100 - mask) * 10
        for d, depth in enumerate(DEPTHS):
            for order, family in enumerate(families):
                base = (order + d) % 3
                labels = [base, (base + int(order >= 3)) % 3]
                RNG.shuffle(labels)
                views, goal, motif, slot, withheld = design(depth, width, labels)
                pair = opaque()
                hidden.append(dict(pair=pair, masked_edges=withheld))
                sig, atom = language(family)
                assert len(set(atom)) == N
                for edges, label in zip(views, labels):
                    key = opaque()
                    stmt = header(key, sig, atom, edges, goal)
                    public = dict(id=key, nodes=N, edges=edges, goal=goal, statement=stmt)
                    got, path, models = solve(public)
                    assert got == label and (len(path) == depth if got != 2 else path == [])
                    private = dict(id=key, mask=mask, family=FAMILIES[family],
                        domain='math' if family < 3 else 'program', difficulty=depth,
                        kind='changing' if order >= 3 else 'preserving', pair=pair,
                        label=LABELS[got], path=path, atom=atom, models_true=models,
                        motif=motif, edit_index=slot)
                    cases.append((public, private))
    RNG.shuffle(cases)
    assert len(cases) == len({r['id'] for r, _ in cases}) == 252
    assert len({item['pair'] for item in hidden}) == 126
    return cases, hidden


def check_lean(cases, lean):
    refs = []
    for row, key in cases:
        if not key['path']:
            continue
        statement = row['statement']
        if key['label'] == 'CONTRADICTORY':
            statement = statement.rsplit(' : ', 1)[0] + ' : False'
        path = key['path']
        proof = f'h{path[0]}'
        for index in path[1:]:
            proof = f'h{index} ({proof})'
        refs.append(statement + ' := ' + proof + '\n#print axioms q' + key['id'])
    config = ('set_option linter.unusedVariables false\nset_option autoImplicit false\n'
              'set_option maxHeartbeats 2000000\n')
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        file = Path(tmp) / 'References.lean'
        for i in range(0, len(refs), 28):
            batch = refs[i:i + 28]
            file.write_text(config + '\n'.join(batch) + '\n', encoding='utf-8')
            result = subprocess.run([str(lean), '-j1', str(file)], text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=75)
            if result.returncode != 0 or result.stdout.count('does not depend on any axioms') != len(batch):
                raise RuntimeError('Lean validation error: ' + result.stdout[:1200])
    return dict(references=len(refs), axiom_free=len(refs), batches=len(refs)//28,
                threads=1, interpreter_verified=sum(k['domain']=='program' for _, k in cases),
                dual_models=sum(len(k['models_true']) == 2 for _, k in cases))


def shape(cases):
    # In-sample upper bound for ANY classifier using only these grouped features.
    for fields in [('mask', 'difficulty', 'domain'), ('mask', 'family'), ('mask', 'difficulty', 'kind')]:
        counts = Counter(tuple(k[f] for f in fields) + (k['label'],) for _, k in cases)
        assert len(set(counts.values())) == 1 and sum(counts.values()) == 252
    def bucket(row, key):
        e = row['edges']
        return (row['nodes'], len(e), sum(a == -1 for a, b in e), sum(b == -2 for a, b in e),
                sum(b == row['goal'] for a, b in e), sum(a == row['goal'] for a, b in e),
                key['domain'])
    bins = {}
    for row, key in cases:
        bins.setdefault(bucket(row, key), Counter())[key['label']] += 1
    bound = sum(max(b.values()) for b in bins.values()) / len(cases)
    assert bound == 1 / 3
    return dict(rows=len(cases), pairs=len(cases)//2,
        balanced_strata=['mask × difficulty × domain', 'mask × family', 'mask × difficulty × kind'],
        joint_features=['node_count', 'visible_count', 'fact_count', 'false_indegree',
                        'goal_indegree', 'goal_outdegree', 'domain'],
        joint_bins=len(bins), in_sample_upper_bound=bound,
        limits='Checks these coarse features only. Mask and domain identify pair kind in this design. Other structural signals and pair matching remain possible. Evaluate each row alone.')


def main():
    if not __debug__:
        raise RuntimeError('Validation requires assertions.')
    out = Path(sys.argv[1]).resolve() if len(sys.argv) >= 2 else HERE
    out.mkdir(parents=True, exist_ok=True)
    if (out / 'SHA256SUMS').exists():
        raise FileExistsError('Use an empty destination to reproduce a sealed benchmark.')
    lean = Path(sys.argv[2]).resolve() if len(sys.argv) >= 3 else Path(
        (HERE.parent / 'meta/lean.path').read_text().strip()) / 'bin/lean'
    cases, hidden = generate()
    report = shape(cases)
    checks = check_lean(cases, lean)
    contract = dict(fields=['id', 'nodes', 'edges', 'goal', 'statement'], nodes=N,
        meanings={'-1': 'unconditional source', '-2': 'False destination'},
        headers='theorem q<id> ... (hK : ...) ... : <goal atom>. K is a zero-based edge index.',
        reference='Forward hypothesis indices, starting with a fact. Replace the final goal with False for a contradiction. Two Boolean models certify ambiguity.',
        masks={m: 10 * (100 - m) for m in MASKS}, designated_edges=1000,
        mask_policy='Constructed structured missingness. Sample hidden completions without replacement, shared within a pair. Only visibility determines entailment. No independent random-erasure claim.',
        difficulty='Shortest proof edges including the initial fact, or intended core depth for ambiguous queries.',
        families=FAMILIES, program_encoding='See programs.py. Target reachability and assertion failure over all nondeterministic runs.',
        scope='Generated finite unary Horn entailment and encoded state reachability. Distinct term languages share this logic. No unrestricted theorem proving or synthesis claim.',
        use='Give predictors only one visible row at a time. Keep keys, source, pair membership and masked edges separate until predictions are frozen.')
    assets = {}
    def lines(records):
        return ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in records).encode()
    assets['visible.jsonl'] = lines(row for row, _ in cases)
    assets['gold.jsonl'] = lines(key for _, key in cases)
    assets['completions.jsonl.gz'] = gzip.compress(lines(hidden), mtime=0)
    for name, data in [('contract.json', contract), ('shape.json', report), ('checks.json', checks)]:
        assets[name] = (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()
    for name in ('seal.py', 'programs.py'):
        assets[name] = (HERE / name).read_bytes()
    manifest = ''
    for name, content in sorted(assets.items()):
        if name not in ('seal.py', 'programs.py') or HERE != out:
            (out / name).write_bytes(content)
        manifest += hashlib.sha256(content).hexdigest() + '  ' + name + '\n'
    (out / 'SHA256SUMS').write_text(manifest)
    print('Seal SHA-256', hashlib.sha256(manifest.encode()).hexdigest())
    print('Rows', len(cases), 'files', len(assets), 'bytes', sum(map(len, assets.values())))
    print('Checks passed', checks)


if __name__ == '__main__':
    main()
