
from src.FA import FiniteAutomata
from src.lexer import tokenize
from src.symbolTable import SymbolTable

GRAMMAR_TEXT = """
program     -> program stmt | stmt
stmt        -> decl_stmt | input_stmt | show_stmt | fill_stmt | if_stmt | for_stmt | stroke_stmt
decl_stmt   -> TOOL_TYPE ID SIZE CONST SEPARATOR | USER_TYPE ID SIZE CONST SEPARATOR
input_stmt  -> INPUT USER_TYPE ID SEPARATOR
show_stmt   -> OUTPUT ID SEPARATOR
fill_stmt   -> FILL ID DRAW program STOP SEPARATOR
if_stmt     -> IF cond THEN program END SEPARATOR | IF cond THEN program ELSE program END SEPARATOR
for_stmt    -> FOR CONST TIMES DRAW program STOP SEPARATOR
stroke_stmt -> STROKE ID ON ID SEPARATOR
cond        -> operand OPERATOR operand
operand     -> ID | CONST
"""

def main(path):
    ID_FA = FiniteAutomata(
    Q = {"q0", "q1", "q2"},
    sigma = {'L', 'U'},
    delta = {
        ("q0", 'L'): "q2",
        ("q1", 'L'): "q2", ("q1", 'U'): "q1",
        ("q2", 'L'): "q2", ("q2", 'U'): "q1"
    },
    q0 = "q0",
    F = {"q2"}
    )

    const_FA = FiniteAutomata(
        Q={"q0", "q1", "q2"},
        sigma={'Z', 'N'},
        delta={
            ("q0", 'Z'): "q1", ("q0", 'N'): "q2",
            ("q2", 'Z'): "q2", ("q2", 'N'): "q2"
        },
        q0="q0",
        F={"q1" ,"q2"}
    )

    ST = SymbolTable()
    PIF = []
    errors = []

    # lexical analysis

    with open(path) as f:
        code = f.read()

    for token in tokenize(code):
        if token.type == 'OTHER':
            if ID_FA.accepts(token.value):
                PIF.append(('ID', ST.addToTable(token.value)))
            elif const_FA.accepts(token.value):
                PIF.append(('CONST', ST.addToTable(token.value)))
            else:
                errors.append(f"Invalid token {token.value} at line {token.line}, column {token.column}")
        else:
            PIF.append((token.type, (-1, -1)))

    print("Symbol Table:")
    print(ST.__str__())
    print("\n\n")

    print("PIF:")
    print(f"{'Token':<20} {'ST Position':<15}")
    print("-" * 35)

    for t, pos in PIF:
        print(f"{t:<20} {str(pos):<15}")
    print("\n\n")

    print("Errors:")
    for e in errors:
        print(e)

    if errors:
        print("\nLexical errors found, not parsing")
        return

    # syntactic analysis

    from src.lr0 import Grammar, LR0Parser

    parser = LR0Parser(Grammar(GRAMMAR_TEXT, "program"))
    try:
        prods = parser.parse([token for token, pos in PIF])
    except SyntaxError as e:
        print("\nSYNTAX ERROR:", e)
        return

    print("\nProductions string:", " ".join(map(str, prods)))
    for p in prods:
        lhs, rhs = parser.g.productions[p]
        print(f"{p}: {lhs} -> {' '.join(rhs)}")



if __name__ == '__main__':
    main("program.txt")