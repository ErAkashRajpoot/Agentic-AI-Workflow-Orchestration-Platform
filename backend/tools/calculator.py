"""
calculator.py
--------------
Safe mathematical expression evaluator using SymPy.
Does NOT use eval() — all parsing goes through SymPy's safe parser.

Can be used as:
1. A standalone function: calculate("2**10 + sqrt(144)")
2. A LangChain tool: calculator_tool (for agent bind_tools)
"""

from langchain_core.tools import tool
from utils.logger import log_info, log_error


def calculate(expression: str) -> str:
    """
    Safely evaluate a mathematical expression using SymPy.
    Supports: arithmetic, exponents, sqrt, trig, log, etc.
    """
    try:
        import sympy
        from sympy.parsing.sympy_parser import (
            parse_expr,
            standard_transformations,
            implicit_multiplication_application,
        )

        log_info(f"[Calculator] Evaluating: {expression}")

        # Clean the expression
        expr_clean = expression.strip()

        # Parse using SymPy's safe parser (NOT eval)
        transformations = standard_transformations + (implicit_multiplication_application,)
        parsed = parse_expr(expr_clean, transformations=transformations)

        # Evaluate numerically
        result = parsed.evalf()

        # If it's an integer result, show as int
        if result == int(result):
            result = int(result)

        output = f"**Expression:** `{expression}`\n**Result:** `{result}`"
        log_info(f"[Calculator] Result: {result}")
        return output

    except ImportError:
        return "[Calculator Error] sympy not installed. Run: pip install sympy"
    except Exception as e:
        log_error(f"[Calculator] Error: {e}")
        return f"[Calculator Error] Could not evaluate '{expression}': {str(e)}"


@tool
def calculator_tool(expression: str) -> str:
    """Evaluate a mathematical expression safely. Use this for any arithmetic, algebra, or math calculations. Input should be a mathematical expression like '2**10 + sqrt(144)' or '(3+5)*12/4'. Supports: +, -, *, /, **, sqrt, sin, cos, tan, log, pi, e."""
    return calculate(expression)
