# word_problems.py
"""
Simple word problem solver for 4th-grade fraction problems.
Extracts fractions and keywords from the text, builds an expression,
and solves it step-by-step.
"""
import re
from fractions import Fraction
from fraction_engine import simplify_expression, _to_fraction, _fmt

# Pattern to find fractions and mixed numbers in text
FRAC_PATTERN = re.compile(r'(\d+\s+\d+/\d+|\d+/\d+)')

# Keywords that indicate operations (weighted: longer phrases first, higher weight)
ADD_WORDS = [
    'how much in all', 'how many in all', 'altogether',
    'combined', 'together', 'total', 'in all',
    'add', 'added', 'plus', 'more than', 'sum', 'increase', 'gain', 'both',
]
SUB_WORDS = [
    'how much left', 'how many left', 'how much more', 'how much less',
    'take away', 'gave away',
    'subtract', 'minus', 'less', 'left', 'remain', 'remaining',
    'difference', 'ate', 'eaten', 'gave', 'eats',
    'lost', 'removed', 'decrease', 'fewer', 'spent', 'used',
]
MUL_WORDS = [
    'multiply', 'times', 'product', 'double', 'triple',
]
DIV_WORDS = [
    'split equally', 'divided equally', 'shared equally',
    'per person', 'each person', 'each get', 'each gets',
    'divide', 'split', 'shared', 'equally', 'quotient',
    'cut into', 'distributed', 'separated into',
    'among',
]


def _score_operation(text: str):
    """Score which operation the word problem is asking about."""
    text_lower = text.lower()
    scores = {'+': 0, '-': 0, '*': 0, '/': 0}

    for word in ADD_WORDS:
        if word in text_lower:
            scores['+'] += 2
    for word in SUB_WORDS:
        if word in text_lower:
            scores['-'] += 2
    for word in MUL_WORDS:
        if word in text_lower:
            scores['*'] += 2
    for word in DIV_WORDS:
        if word in text_lower:
            scores['/'] += 2

    # "X of Y" between two fractions specifically means multiply
    # e.g., "1/2 of 3/4" or "1/2 of the recipe"
    if re.search(r'\d+/\d+\s+of\s+\d+/\d+', text_lower):
        scores['*'] += 5
    elif re.search(r'\d+/\d+\s+of\s+the\b', text_lower):
        scores['*'] += 3
    # "wants to make 1/2 of" — fraction-of pattern
    elif re.search(r'make\s+\d+/\d+\s+of', text_lower):
        scores['*'] += 4

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return None
    return best


def _find_numbers(text: str):
    """Extract fractions, mixed numbers, and standalone whole numbers from text."""
    fractions = FRAC_PATTERN.findall(text)

    if len(fractions) >= 2:
        return fractions

    # Also find standalone whole numbers not part of fractions
    # Remove fraction matches from text first to avoid double-counting
    cleaned = text
    for f in fractions:
        cleaned = cleaned.replace(f, ' _FRAC_ ', 1)

    whole_nums = re.findall(r'\b(\d+)\b', cleaned)
    # Filter out "_FRAC_" placeholders' numbers
    standalone = [n for n in whole_nums if n != '_FRAC_']

    if len(fractions) == 1 and len(standalone) >= 1:
        fractions.append(standalone[0])
    elif len(fractions) == 0 and len(standalone) >= 2:
        fractions = standalone[:2]

    return fractions


def solve_word_problem(text: str) -> dict:
    """
    Parse a word problem, extract fractions, determine the operation,
    and return a step-by-step explanation.
    """
    fractions = _find_numbers(text)

    if len(fractions) < 2:
        return {
            "error": "I couldn't find enough numbers in this problem. "
                     "Please make sure the problem has at least two fractions or numbers. "
                     "Example: 'Sarah has 3/4 of a pizza. She eats 1/3 of the pizza. "
                     "How much does she have left?'"
        }

    op = _score_operation(text)
    if op is None:
        return {
            "error": "I couldn't figure out what operation to use. "
                     "Try including words like 'left' (subtraction), "
                     "'total' (addition), 'of' (multiplication), "
                     "or 'split equally' (division)."
        }

    # Build expression from the first two fractions found
    a_str = fractions[0].strip()
    b_str = fractions[1].strip()
    expr = f"{a_str} {op} {b_str}"

    # If there are more fractions, chain them
    for i in range(2, len(fractions)):
        expr += f" {op} {fractions[i].strip()}"

    try:
        result = simplify_expression(expr)
    except Exception as e:
        return {"error": f"I found the expression {expr} but got an error: {str(e)}"}

    # Build kid-friendly explanation
    op_names = {'+': 'add', '-': 'subtract', '*': 'multiply', '/': 'divide'}
    op_name = op_names.get(op, op)
    op_symbols = {'+': '+', '-': '-', '*': 'x', '/': '/'}
    op_sym = op_symbols.get(op, op)

    lines = []
    lines.append(f"I found these numbers in the problem: {', '.join(fractions)}")
    lines.append(f"The problem is asking us to {op_name} them.")
    lines.append(f"")
    lines.append(f"Expression: {a_str} {op_sym} {b_str}")
    lines.append(f"")

    # Show steps
    if result['steps']:
        lines.append("Steps:")
        for i, step in enumerate(result['steps'], 1):
            lines.append(f"  {i}. {step['instruction']} = {step['result']}")
        lines.append(f"")

    lines.append(f"Answer: {result['answer_mixed']}")
    if result['answer_fraction'] != result['answer_mixed']:
        lines.append(f"As a fraction: {result['answer_fraction']}")
    lines.append(f"As a decimal: {result['answer_decimal']}")

    return {
        "explanation": "\n".join(lines),
        "expression": expr,
        "result": result
    }
