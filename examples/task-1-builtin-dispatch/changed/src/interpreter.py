"""Mini interpreter core (fixed point)."""

import math


class IrohRuntimeError(Exception):
    pass


_BUILTIN_IMPLS = {
    "Sqrt": math.sqrt,
    "Log": math.log,
    "Exp": math.exp,
}


class Interpreter:
    def eval_binop(self, op, left, right):
        if op == "DIV":
            if right == 0:
                raise IrohRuntimeError("Division by zero")
            return left / right
        if op == "MOD":
            if right == 0:
                raise IrohRuntimeError("Modulo by zero")
            return left % right
        raise IrohRuntimeError("Unknown operator %r" % op)

    def call(self, name, args):
        if name in _BUILTIN_IMPLS:
            return _BUILTIN_IMPLS[name](*args)
        raise IrohRuntimeError("%r is not callable" % name)
