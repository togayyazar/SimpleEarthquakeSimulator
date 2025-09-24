import json
import re
import numpy as np
from sympy import symbols, sympify, Piecewise, lambdify
from sympy.core.relational import Relational
from sympy.logic.boolalg import Boolean


class EventGeneratorConfiguration:
    pass


class EarthquakeGeneratorConfiguration(EventGeneratorConfiguration):
    def __init__(self, events=None, periodic=False, city=None, arrival_rate=None):
        self.events = events
        self.periodic = periodic
        self.city = city
        self.arrival_rate = arrival_rate

    @classmethod
    def load_from_file(cls, file_path: str):
        with open(file_path) as f:
            config_j = json.load(f)
        obj = cls(config_j["events"], config_j["periodic"])
        if "city" in config_j:
            obj.city = config_j["city"]
        arrival_rate_def = "{ " + config_j['arrival_rate'] + " }"
        arrival_rate, _ = EarthquakeGeneratorConfiguration.piecewise_from_string(arrival_rate_def)
        obj.arrival_rate = arrival_rate
        return obj

    @staticmethod
    def _expand_chain(cond_str: str, var: str) -> str:
        s = cond_str.strip()
        s = s.replace("&&", "&").replace("||", "|")
        pat = rf"^\s*(?P<a>.+?)\s*(?P<op1><=|<|>=|>)\s*{re.escape(var)}\s*(?P<op2><=|<|>=|>)\s*(?P<b>.+?)\s*$"
        m = re.match(pat, s)
        if m:
            a, op1, op2, b = m.group("a", "op1", "op2", "b")
            return f"({a} {op1} {var}) & ({var} {op2} {b})"
        return s

    @staticmethod
    def piecewise_from_string(spec: str, var: str = "x", modules=("numpy",)):

        x = symbols(var, real=True)

        s = spec.strip()
        s = re.sub(rf"^\s*f\(\s*{re.escape(var)}\s*\)\s*=\s*", "", s)
        if s.startswith("{") and s.endswith("}"):
            s = s[1:-1]
        parts = [p.strip() for p in re.split(r"[;\n]+", s) if p.strip()]

        pairs = []
        for p in parts:
            if ":" in p and " if " not in p:
                cond_str, expr_str = p.split(":", 1)
                cond_str, expr_str = cond_str.strip(), expr_str.strip()
            elif " if " in p:
                expr_str, cond_str = p.split(" if ", 1)
                expr_str, cond_str = expr_str.strip(), cond_str.strip()
            else:
                raise ValueError(f"Can't parse clause: {p!r}")

            if cond_str.lower() == "else":
                cond = True
            else:
                cond_text = EarthquakeGeneratorConfiguration._expand_chain(cond_str, var)
                cond = sympify(cond_text, locals={var: x})

            expr = sympify(expr_str, locals={var: x})

            if cond is not True and not isinstance(cond, (Relational, Boolean)):
                raise ValueError(f"Not a valid condition: {cond_str!r}")

            pairs.append((expr, cond))

        pw = Piecewise(*pairs)
        f = lambdify((x,), pw, modules=modules)
        return f, pw
