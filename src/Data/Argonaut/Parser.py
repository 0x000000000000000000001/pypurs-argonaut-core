# pypurs: raw
import json


def _reject_const(val):
    raise ValueError(f"Invalid JSON constant: {val}")


def _jsonParser(fail, succ, s):
    try:
        return succ(json.loads(s, parse_constant=_reject_const))
    except Exception as exc:
        return fail(str(exc))
