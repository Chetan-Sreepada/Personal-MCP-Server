import ast
import logging
import operator

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

logger = logging.getLogger(__name__)

MAX_LENGTH = 200
MAX_VALUE = 1e100
MAX_EXPONENT = 100

BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _check(value):
    if isinstance(value, complex) or abs(value) > MAX_VALUE:
        raise ValueError("Result is not a real number or is too large")
    return value


def _evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return _check(node.value)

    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError("Exponent is too large")
        return _check(BINARY_OPS[type(node.op)](left, right))

    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return _check(UNARY_OPS[type(node.op)](_evaluate(node.operand)))

    raise ValueError("Only numbers, + - * / // % ** and brackets are allowed")


def calculate(expression: str) -> dict[str, str | int | float]:
    """Safely evaluate a basic math expression.

    Args:
        expression: For example "(2 + 3) * 4".
    """
    text = expression.strip()
    if not text or len(text) > MAX_LENGTH:
        raise ToolError(f"Expression must be 1 to {MAX_LENGTH} characters")

    try:
        result = _evaluate(ast.parse(text, mode="eval").body)
    except ZeroDivisionError as exc:
        raise ToolError("Cannot divide by zero") from exc
    except (SyntaxError, ValueError, OverflowError, RecursionError) as exc:
        logger.warning("Rejected expression: %r", text)
        raise ToolError(f"Invalid expression: {exc}") from exc

    return {"expression": text, "result": result}


def register(mcp: MCPServer) -> None:
    mcp.tool()(calculate)