# Coding standards — irohscript-mini

1. All runtime failures surface as `IrohRuntimeError`. Raw host-language
   exceptions must never escape the interpreter.
2. Keep the interpreter in one module; helper tables live at module level.
