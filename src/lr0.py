class Grammar:
    def __init__(self, text, start):
        self.productions = [("S'", [start])]
        for line in text.strip().splitlines():
            lhs, rhs = line.split("->")
            for alt in rhs.split("|"):
                self.productions.append((lhs.strip(), alt.split()))
        self.nonterminals = {lhs for lhs, _ in self.productions}
        self.terminals = {s for _, rhs in self.productions for s in rhs} - self.nonterminals


class LR0Parser:
    def __init__(self, grammar):
        self.g = grammar
        self.states = []            # list of frozensets of items (prod_index, dot)
        self.trans = {}             # (state, symbol) -> state
        self.action = {}            # state -> 'shift' | ('reduce', p)
        self.accept_states = set()
        self._build_states()
        self._build_table()

    def closure(self, items):
        result = set(items)
        changed = True
        while changed:
            changed = False
            for p, dot in list(result):
                rhs = self.g.productions[p][1]
                if dot < len(rhs) and rhs[dot] in self.g.nonterminals:
                    for i, (lhs, _) in enumerate(self.g.productions):
                        if lhs == rhs[dot] and (i, 0) not in result:
                            result.add((i, 0))
                            changed = True
        return frozenset(result)

    def goto(self, state, symbol):
        moved = {(p, d + 1) for p, d in state
                 if d < len(self.g.productions[p][1]) and self.g.productions[p][1][d] == symbol}
        return self.closure(moved) if moved else None

    def _build_states(self):
        start = self.closure({(0, 0)})
        self.states = [start]
        symbols = self.g.nonterminals | self.g.terminals
        i = 0
        while i < len(self.states):
            for sym in symbols:
                nxt = self.goto(self.states[i], sym)
                if nxt is None:
                    continue
                if nxt not in self.states:
                    self.states.append(nxt)
                self.trans[(i, sym)] = self.states.index(nxt)
            i += 1

    def _build_table(self):
        for i, state in enumerate(self.states):
            reduces, shifts = [], False
            for p, dot in state:
                lhs, rhs = self.g.productions[p]
                if dot < len(rhs):
                    shifts = True
                elif p == 0:
                    self.accept_states.add(i)
                else:
                    reduces.append(p)
            if len(reduces) > 1:
                raise ValueError(f"Reduce/reduce conflict in state {i}: {reduces}")
            if reduces and shifts:
                raise ValueError(f"Shift/reduce conflict in state {i}")
            if reduces:
                self.action[i] = ("reduce", reduces[0])
            elif shifts:
                self.action[i] = "shift"

    def parse(self, tokens):
        """tokens: list of terminals. Returns the list of production numbers
        in rightmost-derivation order, or raises SyntaxError."""
        tokens = tokens + ["$"]
        stack, i, reductions = [0], 0, []
        while True:
            s = stack[-1]
            tok = tokens[i]
            if s in self.accept_states and tok == "$":
                return list(reversed(reductions))
            act = self.action.get(s)
            if act == "shift":
                nxt = self.trans.get((s, tok))
                if nxt is None:
                    raise SyntaxError(f"Unexpected '{tok}' at token {i}")
                stack.append(nxt)
                i += 1
            elif act is not None and act[0] == "reduce":
                lhs, rhs = self.g.productions[act[1]]
                del stack[len(stack) - len(rhs):]
                stack.append(self.trans[(stack[-1], lhs)])
                reductions.append(act[1])
            else:
                raise SyntaxError(f"Unexpected '{tok}' at token {i}")

    def derivations(self, production_numbers):
        start_symbol = self.g.productions[0][1][0]
        form = [start_symbol]
        forms = [form]
        for p in production_numbers:
            lhs, rhs = self.g.productions[p]
            position = max(i for i, symbol in enumerate(form) if symbol in self.g.nonterminals)
            if form[position] != lhs:
                raise ValueError(f"Production {p} cannot be applied to: {' '.join(form)}")
            form = form[:position] + list(rhs) + form[position + 1:]
            forms.append(form)
        return forms
