
class FiniteAutomata:
    def __init__(self, Q, sigma, delta, q0, F):
        self.Q = Q
        self.sigma = sigma
        self.delta = delta
        self.q0 = q0
        self.F = F

    def classify(self, ch):
        letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if ch in letters:
            return 'L'
        if ch == '0':
            return 'Z'          # zero
        if ch in "123456789":
            return 'N'          # non-zero digit
        if ch == '_':
            return 'U'
        return ch


    def accepts(self, word):
        state = self.q0
        for ch in word:
            state = self.delta.get((state, self.classify(ch)))
            if state is None:
                return False

        return state in self.F



    def FA_to_RGrammar(self):
        P = {q: [] for q in self.Q}
        for (state, symbol), nxt in self.delta.items():
            P[state].append(f"{symbol}{nxt}")
            if nxt in self.F:
                P[state].append(symbol)

        useless = {q for q, rules in P.items() if not rules}
        N = self.Q - useless
        P = {q: [r for r in rules if not any(r.endswith(u) for u in useless)]
             for q, rules in P.items() if q not in useless}
        return sorted(N), self.sigma, P, self.q0
