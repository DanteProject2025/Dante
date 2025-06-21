# === FILE: code_review/complexity.py ===
import math
from collections import Counter
from radon.visitors import GET_COMPLEXITY, ComplexityVisitor, code2ast


def calc_cyclomatic_complexity(tree):
    return sum(1 for node in tree if getattr(node, "type", None) == "if")


def calc_token_density(tokens):
    return len(tokens) / max(len(set(tokens)), 1)


def calc_entropy(tokens):
    counts = Counter(tokens)
    return -sum(
        p * math.log2(p)
        for p in (v / len(tokens) for v in counts.values())
        if p > 0
    )


def score(block):
    return -GET_COMPLEXITY(block)


def lines(block):
    return getattr(block, "lineno", 0)


def alpha(block):
    return getattr(block, "name", "")


def cc_rank(cc):
    """
    Rank the complexity score from A to F.
    """
    if cc < 0:
        raise ValueError("Complexity must be a non-negative value")
    return chr(
        min(int(math.ceil(cc / 10.0) or 1) - (1, 0)[5 - cc < 0], 5) + 65
    )


def average_complexity(blocks):
    """
    Compute the average Cyclomatic complexity from the given blocks.
    """
    size = len(blocks)
    if size == 0:
        return 0
    return sum((GET_COMPLEXITY(block) for block in blocks), 0.0) / size


def sorted_results(blocks, order=score):
    """
    Given a ComplexityVisitor instance, returns a list of sorted blocks.
    """
    return sorted(blocks, key=order)


def add_inner_blocks(blocks):
    """
    Process a list of blocks by adding all closures and inner classes as top-level blocks.
    """
    new_blocks = []
    all_blocks = blocks[:]
    while all_blocks:
        block = all_blocks.pop()
        new_blocks.append(block)
        for inner_block in ("closures", "inner_classes"):
            for i_block in getattr(block, inner_block, ()):
                named = i_block._replace(name=block.name + "." + i_block.name)
                all_blocks.append(named)
                for meth in getattr(named, "methods", ()):
                    m_named = meth._replace(classname=named.name)
                    all_blocks.append(m_named)
    return new_blocks


def cc_visit(code, **kwargs):
    """
    Visit the given code with :class:`radon.visitors.ComplexityVisitor`.
    """
    return cc_visit_ast(code2ast(code), **kwargs)


def cc_visit_ast(ast_node, **kwargs):
    """
    Visit the AST node with :class:`radon.visitors.ComplexityVisitor`.
    """
    return ComplexityVisitor.from_ast(ast_node, **kwargs).blocks
