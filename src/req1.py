from lr0 import Grammar, LR0Parser


def read_grammar(path):
    lines = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                lines.append(line)
    start_symbol = lines[0].split("->")[0].strip()
    return Grammar("\n".join(lines), start_symbol)


def read_sequence(path):
    with open(path) as f:
        return f.read().split()


def main(grammar_path, sequence_path):
    grammar = read_grammar(grammar_path)
    parser = LR0Parser(grammar)

    sequence = read_sequence(sequence_path)
    print("Sequence:", " ".join(sequence))

    try:
        prods = parser.parse(sequence)
    except SyntaxError as e:
        print("\nSYNTAX ERROR:", e)
        return

    print("\nProductions string:", " ".join(map(str, prods)))


if __name__ == '__main__':
    main("seminar_grammar.txt", "seq.txt")