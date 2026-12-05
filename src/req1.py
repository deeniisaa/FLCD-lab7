from collections import OrderedDict

class Grammar:
    def __init__(self, path):
        self.productions = []          # list of (lhs, rhs_tuple)
        self.nonterminals = set()
        self.terminals = set()
        self.start = None
        self._read(path)

    def _read(self, path):
        # Expected file format, one production per line:
        #   S -> a A | b
        # Use 'eps' for the empty string. Symbols are space separated.
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                lhs, rhs = line.split("->")
                lhs = lhs.strip()
                self.nonterminals.add(lhs)
                if self.start is None:
                    self.start = lhs
                for alt in rhs.split("|"):
                    symbols = tuple(alt.split())
                    if symbols == ("eps",):
                        symbols = ()
                    self.productions.append((lhs, symbols))
        for _, rhs in self.productions:
            for s in rhs:
                if s not in self.nonterminals:
                    self.terminals.add(s)

        # augment
        self.aug_start = self.start + "'"
        self.productions.insert(0, (self.aug_start, (self.start,)))
        self.nonterminals.add(self.aug_start)

    def prods_of(self, nt):
        return [(i, p) for i, p in enumerate(self.productions) if p[0] == nt]


# An item is (production_index, dot_position)
def closure(g, items):
    result = set(items)
    changed = True
    while changed:
        changed = False
        for (pi, dot) in list(result):
            lhs, rhs = g.productions[pi]
            if dot < len(rhs) and rhs[dot] in g.nonterminals:
                for (qi, _) in g.prods_of(rhs[dot]):
                    if (qi, 0) not in result:
                        result.add((qi, 0))
                        changed = True
    return frozenset(result)


def goto(g, items, symbol):
    moved = set()
    for (pi, dot) in items:
        rhs = g.productions[pi][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((pi, dot + 1))
    return closure(g, moved) if moved else frozenset()


def canonical_collection(g):
    start = closure(g, {(0, 0)})
    states = [start]
    transitions = {}                    # (state_index, symbol) -> state_index
    symbols = list(g.nonterminals | g.terminals)
    i = 0
    while i < len(states):
        for X in symbols:
            target = goto(g, states[i], X)
            if not target:
                continue
            if target not in states:
                states.append(target)
            transitions[(i, X)] = states.index(target)
        i += 1
    return states, transitions


def build_table(g, states, transitions):
    action = {}   # (state, terminal or '$') -> ('shift', s) | ('reduce', p) | ('accept',)
    goto_t = {}   # (state, nonterminal) -> state

    def put(key, value):
        if key in action and action[key] != value:
            raise Exception(f"Conflict in state {key[0]} on '{key[1]}': "
                            f"{action[key]} vs {value}")
        action[key] = value

    cols = list(g.terminals) + ["$"]
    for i, I in enumerate(states):
        for (pi, dot) in I:
            lhs, rhs = g.productions[pi]
            if dot < len(rhs):
                X = rhs[dot]
                if X in g.terminals:
                    put((i, X), ("shift", transitions[(i, X)]))
            else:
                if pi == 0:
                    put((i, "$"), ("accept",))
                else:
                    for t in cols:
                        put((i, t), ("reduce", pi))
        for A in g.nonterminals:
            if (i, A) in transitions:
                goto_t[(i, A)] = transitions[(i, A)]
    return action, goto_t


def parse(g, action, goto_t, tokens):
    tokens = list(tokens) + ["$"]
    stack = [0]
    pos = 0
    used = []                            # production indices in reduce order
    while True:
        state, tok = stack[-1], tokens[pos]
        act = action.get((state, tok))
        if act is None:
            raise Exception(f"Syntax error at token {pos} ('{tok}'), state {state}")
        if act[0] == "shift":
            stack.append(act[1])
            pos += 1
        elif act[0] == "reduce":
            lhs, rhs = g.productions[act[1]]
            for _ in rhs:
                stack.pop()
            stack.append(goto_t[(stack[-1], lhs)])
            used.append(act[1])
        else:
            return used


if __name__ == "__main__":
    g = Grammar("grammar.txt")
    states, trans = canonical_collection(g)
    action, goto_t = build_table(g, states, trans)
    seq = input("Sequence (space separated): ").split()
    reductions = parse(g, action, goto_t, seq)
    print("Productions string:", list(reversed(reductions)))   # rightmost derivation order