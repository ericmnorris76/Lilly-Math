# fraction_engine.py
import re
from fractions import Fraction

TOKEN_RE = re.compile(r"""
    (?P<MIXED>\d+\s+\d+/\d+) |
    (?P<FRACT>\d+/\d+) |
    (?P<INT>\d+) |
    (?P<OP>[\+\-\*\/\(\)]) |
    (?P<WS>\s+) |
    (?P<BAD>.)
""", re.VERBOSE)


def _to_fraction(tok: str) -> Fraction:
    tok = tok.strip()
    if " " in tok:  # mixed number like "4 5/9"
        whole, frac = tok.split()
        w = int(whole)
        n, d = frac.split("/")
        return Fraction(w, 1) + Fraction(int(n), int(d))
    if "/" in tok:
        n, d = tok.split("/")
        return Fraction(int(n), int(d))
    return Fraction(int(tok), 1)


def tokenize(expr: str):
    out = []
    for m in TOKEN_RE.finditer(expr):
        kind = m.lastgroup
        val = m.group()
        if kind == "WS":
            continue
        if kind == "BAD":
            raise ValueError(f"Invalid character: {val}")
        out.append((kind, val))
    return out


# Shunting-yard to convert to RPN (Reverse Polish Notation)
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}


def to_rpn(tokens):
    output = []
    ops = []
    prev_was_op = True  # for unary minus

    for kind, val in tokens:
        if kind in ("MIXED", "FRACT", "INT"):
            output.append(("NUM", val))
            prev_was_op = False
            continue

        if kind == "OP":
            if val == "(":
                ops.append(val)
                prev_was_op = True
                continue
            if val == ")":
                while ops and ops[-1] != "(":
                    output.append(("OP", ops.pop()))
                if not ops or ops[-1] != "(":
                    raise ValueError("Mismatched parentheses")
                ops.pop()
                prev_was_op = False
                continue

            # unary minus: "- 3/4" or "(- 2)" -> treat as 0 - x
            if val == "-" and prev_was_op:
                output.append(("NUM", "0"))
                # then treat '-' as binary
            while (ops and ops[-1] in _PRECEDENCE
                   and _PRECEDENCE[ops[-1]] >= _PRECEDENCE[val]):
                output.append(("OP", ops.pop()))
            ops.append(val)
            prev_was_op = True
            continue

    while ops:
        top = ops.pop()
        if top in ("(", ")"):
            raise ValueError("Mismatched parentheses")
        output.append(("OP", top))
    return output


def _fmt(fr: Fraction) -> str:
    """Format a fraction as a mixed number string."""
    sign = -1 if fr < 0 else 1
    fr = abs(fr)
    whole = fr.numerator // fr.denominator
    rem = fr.numerator % fr.denominator
    if rem == 0:
        return str(sign * whole)
    if whole == 0:
        s = f"{rem}/{fr.denominator}"
    else:
        s = f"{whole} {rem}/{fr.denominator}"
    return f"-{s}" if sign < 0 else s


def eval_rpn(rpn):
    stack = []
    steps = []

    for kind, val in rpn:
        if kind == "NUM":
            stack.append(_to_fraction(val))
        else:
            b = stack.pop()
            a = stack.pop()
            op = val
            if op == "+":
                res = a + b
            elif op == "-":
                res = a - b
            elif op == "*":
                res = a * b
            elif op == "/":
                if b == 0:
                    raise ValueError("Cannot divide by zero")
                res = a / b
            else:
                raise ValueError("Unknown operator")

            steps.append({
                "instruction": f"Compute {_fmt(a)} {op} {_fmt(b)}",
                "result": _fmt(res)
            })
            stack.append(res)

    if len(stack) != 1:
        raise ValueError("Invalid expression")
    final = stack[0]
    return steps, final


def simplify_expression(expr: str):
    tokens = tokenize(expr)
    rpn = to_rpn(tokens)
    steps, final = eval_rpn(rpn)

    # fraction form
    if final.denominator != 1:
        final_fraction = f"{final.numerator}/{final.denominator}"
    else:
        final_fraction = str(final.numerator)

    # mixed display
    sign = -1 if final < 0 else 1
    fr = abs(final)
    whole = fr.numerator // fr.denominator
    rem = fr.numerator % fr.denominator
    if rem == 0:
        mixed = str(sign * whole)
    elif whole == 0:
        mixed = f"{'-' if sign < 0 else ''}{rem}/{fr.denominator}"
    else:
        mixed = f"{'-' if sign < 0 else ''}{whole} {rem}/{fr.denominator}"

    return {
        "input": expr,
        "steps": steps,
        "answer_mixed": mixed,
        "answer_fraction": final_fraction,
        "answer_decimal": float(final)
    }
