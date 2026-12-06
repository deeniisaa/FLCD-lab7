from collections import deque


class Node:
    def __init__(self, symbol):
        self.symbol = symbol      # grammar symbol: nonterminal or token code
        self.children = []        # list of Node, left to right
        self.index = 0            # row number in the table (1, 2, 3, ...)
        self.father = 0           # index of the parent (0 = none, root)
        self.sibling = 0          # index of the right sibling (0 = none)
        self.value = ""           # real text for leaves, e.g. "canvas", "100"


def build_tree(grammar, production_numbers):
    # Same idea as the derivations string: start from the start symbol and,
    # for each production, expand the rightmost nonterminal leaf.
    start_symbol = grammar.productions[0][1][0]
    root = Node(start_symbol)
    leaves = [root]

    for p in production_numbers:
        lhs, rhs = grammar.productions[p]
        position = max(i for i, node in enumerate(leaves) if node.symbol in grammar.nonterminals)
        node = leaves[position]
        if node.symbol != lhs:
            raise ValueError(f"Production {p} cannot be applied to {node.symbol}")
        node.children = [Node(symbol) for symbol in rhs]
        leaves = leaves[:position] + node.children + leaves[position + 1:]

    return root, leaves


def number_nodes(root):
    # Breadth-first numbering: level by level, left to right.
    nodes = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        nodes.append(node)
        node.index = len(nodes)
        queue.extend(node.children)

    for node in nodes:
        for i, child in enumerate(node.children):
            child.father = node.index
            if i + 1 < len(node.children):
                child.sibling = node.children[i + 1].index

    return nodes


def table_string(nodes):
    lines = [f"{'index':<6} | {'info':<12} | {'father':<6} | {'right sibling':<13} | value",
             "-" * 60]
    for node in nodes:
        lines.append(f"{node.index:<6} | {node.symbol:<12} | {node.father:<6} | "
                     f"{node.sibling:<13} | {node.value}")
    return "\n".join(lines)