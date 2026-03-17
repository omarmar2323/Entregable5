import pytest

from app.services.equation_service import solve_equation, _normalize_equation


class Test_normalize_equation:
    """Pruebas para la normalizacion de ecuaciones."""

    def test_normalize_simple_equation(self):
        result = _normalize_equation("x + 1 = 0")
        assert result == "(x+1)-(0)"

    def test_normalize_with_spaces(self):
        result = _normalize_equation("  2x + 3 = 5  ")
        assert result == "(2*x+3)-(5)"

    def test_normalize_with_caret(self):
        result = _normalize_equation("x^2 + 1 = 0")
        assert result == "(x**2+1)-(0)"

    def test_normalize_x_times_x(self):
        result = _normalize_equation("x*x + 2x + 1 = 0")
        assert result == "(x**2+2*x+1)-(0)"

    def test_normalize_uppercase(self):
        result = _normalize_equation("X + 1 = 0")
        assert result == "(x+1)-(0)"


class Test_solve_equation_linear:
    """Pruebas para ecuaciones lineales."""

    def test_solve_linear_simple(self):
        result = solve_equation("x + 1 = 0")
        assert result["status"] == "ok"
        assert result["x1"] == "-1"
        assert result["x2"] is None
        assert result["description"] == "solucion unica"

    def test_solve_linear_with_coefficient(self):
        result = solve_equation("2x = 4")
        assert result["status"] == "ok"
        assert result["x1"] == "2"
        assert result["x2"] is None
        assert result["description"] == "solucion unica"

    def test_solve_linear_negative(self):
        result = solve_equation("3x + 6 = 0")
        assert result["status"] == "ok"
        assert result["x1"] == "-2"
        assert result["description"] == "solucion unica"


class Test_solve_equation_quadratic:
    """Pruebas para ecuaciones cuadraticas."""

    def test_solve_quadratic_two_real_roots(self):
        result = solve_equation("x^2 - 4 = 0")
        assert result["status"] == "ok"
        assert result["x1"] in ["-2", "2"]
        assert result["x2"] in ["-2", "2"]
        assert result["description"] == "solucion de dos raices reales diferentes"

    def test_solve_quadratic_equal_roots(self):
        result = solve_equation("x^2 - 2x + 1 = 0")
        assert result["status"] == "ok"
        assert result["x1"] == "1"
        assert result["description"] == "solucion de dos raices reales iguales"

    def test_solve_quadratic_complex_roots(self):
        result = solve_equation("x^2 + 1 = 0")
        assert result["status"] == "ok"
        assert "I" in result["x1"] or "i" in result["x1"].lower()
        assert result["description"] == "solucion de dos raices imaginarias"

    def test_solve_quadratic_x_times_x_notation(self):
        result = solve_equation("x*x + 2x + 1 = 0")
        assert result["status"] == "ok"
        assert result["x1"] == "-1"
        assert result["description"] == "solucion de dos raices reales iguales"


class Test_solve_equation_edge_cases:
    """Pruebas para casos especiales."""

    def test_inconsistent_equation(self):
        result = solve_equation("5 = 0")
        assert result["status"] == "inconsistent"
        assert result["description"] == "ecuacion inconsistente"
        assert result["x1"] is None
        assert result["x2"] is None

    def test_out_of_scope_cubic(self):
        result = solve_equation("x^3 + x = 0")
        assert result["status"] == "out_of_scope"
        assert result["description"] == "ecuacion fuera de alcance"

    def test_out_of_scope_higher_degree(self):
        result = solve_equation("x^4 - 1 = 0")
        assert result["status"] == "out_of_scope"
        assert result["description"] == "ecuacion fuera de alcance"

    def test_latex_output_exists(self):
        result = solve_equation("x + 1 = 0")
        assert result["latex"] != ""
        assert "x_1" in result["latex"]


class Test_solve_equation_various_formats:
    """Pruebas para diferentes formatos de entrada."""

    def test_equation_without_equals_is_incomplete(self):
        result = solve_equation("x + 1")
        assert result["status"] == "incomplete"
        assert result["description"] == "expresion incompleta"
        assert result["x1"] is None

    def test_expression_without_equals(self):
        result = solve_equation("x + 2")
        assert result["status"] == "incomplete"
        assert result["description"] == "expresion incompleta"

    def test_equation_right_side_nonzero(self):
        result = solve_equation("x = 5")
        assert result["status"] == "ok"
        assert result["x1"] == "5"

    def test_equation_with_fractions_result(self):
        result = solve_equation("2x = 1")
        assert result["status"] == "ok"
        assert result["x1"] == "1/2" or result["x1"] == "0.5"
