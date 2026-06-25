"""
==========================================================
Calculator Tool
==========================================================

Safe mathematical expression evaluator.
Supports: +, -, *, /, **, %, sqrt, sin, cos, tan, log, etc.
"""

import math
import re


# ==========================================================
# Allowed Names (safe math functions only)
# ==========================================================

SAFE_NAMES = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
    "pow": pow,
    "sqrt": math.sqrt,
    "ceil": math.ceil,
    "floor": math.floor,
    "log": math.log,
    "log2": math.log2,
    "log10": math.log10,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "pi": math.pi,
    "e": math.e,
    "inf": math.inf,
    "factorial": math.factorial,
    "gcd": math.gcd,
    "degrees": math.degrees,
    "radians": math.radians,
}


# ==========================================================
# Calculator Class
# ==========================================================

class Calculator:

    def calculate(self, expression: str) -> str:
        """
        Safely evaluate a mathematical expression.

        Args:
            expression: A math expression string e.g. "2 + 2", "sqrt(144)"

        Returns:
            Result as a string, or an error message.
        """

        try:

            # Clean the expression
            expression = expression.strip()

            # Block any dangerous patterns
            if re.search(r'(import|exec|eval|open|os|sys|__)', expression):
                return "Error: Invalid expression. Only mathematical operations are allowed."

            # Evaluate safely
            result = eval(
                expression,
                {"__builtins__": {}},
                SAFE_NAMES
            )

            # Format result
            if isinstance(result, float):
                if result == int(result):
                    return str(int(result))
                return f"{result:.6g}"

            return str(result)

        except ZeroDivisionError:
            return "Error: Division by zero."

        except ValueError as e:
            return f"Error: {str(e)}"

        except SyntaxError:
            return f"Error: Invalid mathematical expression: '{expression}'"

        except Exception as e:
            return f"Error: Could not evaluate expression. {str(e)}"


# ==========================================================
# Singleton Instance
# ==========================================================

calculator = Calculator()
