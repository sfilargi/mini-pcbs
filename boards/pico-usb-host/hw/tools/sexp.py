"""Minimal S-expression reader/writer for KiCad files.

Atoms are kept as `Sym` (bare tokens) or `str` (quoted strings) so they round-trip.
"""
import re


class Sym(str):
    """Bare (unquoted) token."""


_tok = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)


def parse(text):
    stack = [[]]
    pos = 0
    n = len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise ValueError(f"parse error at {pos}: {text[pos:pos+40]!r}")
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            lst = stack.pop()
            stack[-1].append(lst)
        elif m.group(3) is not None:
            stack[-1].append(m.group(3).replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(Sym(m.group(4)))
    assert len(stack) == 1, "unbalanced"
    return stack[0][0] if len(stack[0]) == 1 else stack[0]


def _atom(a):
    if isinstance(a, Sym):
        return str(a)
    if isinstance(a, bool):
        return "yes" if a else "no"
    if isinstance(a, (int,)):
        return str(a)
    if isinstance(a, float):
        s = f"{a:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s
    s = str(a).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{s}"'


# lists whose children are short enough to keep on one line
_INLINE = {"at", "xy", "size", "font", "stroke", "width", "type", "length", "diameter", "color",
           "start", "end", "mid", "center", "offset", "scale", "rotate", "justify", "hide", "uuid",
           "unit", "in_bom", "on_board", "dnp", "exclude_from_sim", "fields_autoplaced", "page",
           "reference", "pin_numbers", "pin_names", "fill", "number", "name", "radius", "thickness",
           "bold", "italic", "layer", "layers", "net", "drill", "rect_delta", "roundrect_rratio",
           "lib_id", "body_style", "embedded_fonts", "embedded_files", "duplicate_pin_numbers_are_jumpers"}


def dumps(e, indent=0):
    if not isinstance(e, list):
        return _atom(e)
    if not e:
        return "()"
    head = e[0]
    simple = all(not isinstance(x, list) for x in e)
    if simple or (isinstance(head, str) and head in _INLINE and all(
            not isinstance(x, list) or all(not isinstance(y, list) for y in x) for x in e)):
        return "(" + " ".join(dumps(x) for x in e) + ")"
    pad = "\t" * (indent + 1)
    parts = []
    i = 0
    # keep leading atoms on the first line
    first = []
    while i < len(e) and not isinstance(e[i], list):
        first.append(_atom(e[i]))
        i += 1
    out = "(" + " ".join(first)
    for x in e[i:]:
        out += "\n" + pad + dumps(x, indent + 1)
    out += "\n" + "\t" * indent + ")"
    return out


def find(e, key):
    """First direct child list with head == key."""
    for x in e:
        if isinstance(x, list) and x and x[0] == key:
            return x
    return None


def findall(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


def walk(e):
    yield e
    for x in e:
        if isinstance(x, list):
            yield from walk(x)
