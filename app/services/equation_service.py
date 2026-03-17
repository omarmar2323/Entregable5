import re

import numpy as np
import sympy as sp


x = sp.symbols("x")


def _normalize_equation(raw_equation: str) -> str:
    clean_equation = raw_equation.strip().lower().replace(" ", "")
    clean_equation = clean_equation.replace("^", "**")
    clean_equation = clean_equation.replace("x*x", "x**2")
    clean_equation = re.sub(r"(\d)x", r"\1*x", clean_equation)

    if "=" in clean_equation:
        left_side, right_side = clean_equation.split("=", maxsplit=1)
        return f"({left_side})-({right_side})"

    return clean_equation


def solve_equation(raw_equation: str) -> dict:
    original = raw_equation.strip()

    # Validar que sea una ecuación completa (debe contener "=")
    if "=" not in raw_equation:
        return {
            "x1": None,
            "x2": None,
            "description": "expresion incompleta",
            "latex": "",
            "status": "incomplete",
            "normalized": original,
            "original": original,
        }

    normalized = _normalize_equation(raw_equation)

    try:
        expr = sp.expand(sp.sympify(normalized))
    except (sp.SympifyError, TypeError, ValueError):
        return {
            "x1": None,
            "x2": None,
            "description": "ecuacion inconsistente",
            "latex": "",
            "status": "error",
            "normalized": normalized,
            "original": original,
        }

    polynomial = sp.Poly(expr, x)
    if polynomial is None:
        return {
            "x1": None,
            "x2": None,
            "description": "ecuacion inconsistente",
            "latex": "",
            "status": "error",
            "normalized": normalized,
            "original": original,
        }

    degree = polynomial.degree()
    if degree > 2:
        return {
            "x1": None,
            "x2": None,
            "description": "ecuacion fuera de alcance",
            "latex": "",
            "status": "out_of_scope",
            "normalized": normalized,
            "original": original,
        }

    coeffs = polynomial.all_coeffs()
    if degree == 2:
        a, b, c = [sp.N(v) for v in coeffs]
    elif degree == 1:
        a, b = 0, sp.N(coeffs[0])
        c = sp.N(coeffs[1])
    else:
        a, b, c = 0, 0, sp.N(coeffs[0])

    if a == 0 and b == 0:
        return {
            "x1": None,
            "x2": None,
            "description": "ecuacion inconsistente",
            "latex": "",
            "status": "inconsistent",
            "normalized": normalized,
            "original": original,
        }

    solutions = sp.solve(sp.Eq(expr, 0), x)

    if a != 0:
        discriminant = (b**2) - (4 * a * c)
        discriminant_float = float(sp.N(discriminant))

        if discriminant_float < 0 or not np.isreal(discriminant_float):
            description = "solucion de dos raices imaginarias"
        elif discriminant_float == 0:
            description = "solucion de dos raices reales iguales"
        else:
            description = "solucion de dos raices reales diferentes"

        x1 = str(sp.simplify(solutions[0])) if len(solutions) > 0 else None
        x2 = str(sp.simplify(solutions[1])) if len(solutions) > 1 else None
    else:
        description = "solucion unica"
        x1 = str(sp.simplify(solutions[0])) if len(solutions) > 0 else None
        x2 = None

    latex_result = ""
    if x1 is not None:
        latex_result = f"x_1 = {sp.latex(sp.sympify(x1))}"
    if x2 is not None:
        latex_result = f"{latex_result}\\quad x_2 = {sp.latex(sp.sympify(x2))}"

    return {
        "x1": x1,
        "x2": x2,
        "description": description,
        "latex": latex_result,
        "status": "ok",
        "normalized": normalized,
        "original": original,
    }
