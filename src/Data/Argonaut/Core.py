# pypurs: raw
import json
import math


def _id(x):
    return x


fromBoolean = _id
fromNumber = _id
fromString = _id
fromArray = _id
fromObject = _id
jsonNull = None


def _sanitize_json(v):
    if v is None or isinstance(v, (bool, str)):
        return v
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return None
        if v == int(v) and abs(v) < 1e16:
            return int(v)
        return v
    if isinstance(v, int):
        return v
    if isinstance(v, list):
        return [_sanitize_json(x) for x in v]
    if isinstance(v, dict):
        return {k: _sanitize_json(val) for k, val in v.items()}
    return v


def stringify(j):
    return json.dumps(_sanitize_json(j), separators=(",", ":"), ensure_ascii=False)


def stringifyWithIndent(indent):
    def _g(j):
        if indent <= 0:
            return stringify(j)
        return json.dumps(_sanitize_json(j), indent=indent, ensure_ascii=False)

    return _g


def _caseJson(isNull, isBool, isNum, isStr, isArr, isObj, j):
    if j is None:
        return isNull(None)
    if isinstance(j, bool):
        return isBool(j)
    if isinstance(j, (int, float)):
        return isNum(float(j))
    if isinstance(j, str):
        return isStr(j)
    if isinstance(j, list):
        return isArr(j)
    return isObj(j)


def _rank(v):
    if v is None:
        return 0
    if isinstance(v, bool):
        return 1
    if isinstance(v, (int, float)):
        return 2
    if isinstance(v, str):
        return 3
    if isinstance(v, list):
        return 4
    return 5


def _compare(eq_val, gt_val, lt_val, a, b):
    ra = _rank(a)
    rb = _rank(b)
    if ra != rb:
        return lt_val if ra < rb else gt_val
    if ra == 0:
        return eq_val
    if ra == 1:
        if a == b:
            return eq_val
        return lt_val if (a is False) else gt_val
    if ra == 2:
        if a == b:
            return eq_val
        return lt_val if a < b else gt_val
    if ra == 3:
        if a == b:
            return eq_val
        return lt_val if a < b else gt_val
    if ra == 4:
        for x, y in zip(a, b, strict=False):
            c = _compare(eq_val, gt_val, lt_val, x, y)
            if c is not eq_val:
                return c
        if len(a) == len(b):
            return eq_val
        return lt_val if len(a) < len(b) else gt_val
    akeys = list(a.keys())
    bkeys = list(b.keys())
    if len(akeys) < len(bkeys):
        return lt_val
    if len(akeys) > len(bkeys):
        return gt_val
    for k in sorted(set(akeys) | set(bkeys)):
        if k not in a:
            return lt_val
        if k not in b:
            return gt_val
        c = _compare(eq_val, gt_val, lt_val, a[k], b[k])
        if c is not eq_val:
            return c
    return eq_val
