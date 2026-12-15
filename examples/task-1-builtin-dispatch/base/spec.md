# Spec — math builtins

Add three builtins callable from programs: `Sqrt(x)`, `Log(x)`, `Exp(x)`.

Errors from builtins (for example `Sqrt` of a negative number, or `Log` of zero)
must be reported as Iroh runtime errors, consistent with how other operations
in the interpreter report failures.
