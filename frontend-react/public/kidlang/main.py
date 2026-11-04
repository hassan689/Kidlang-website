import sys
from dataclasses import fields, is_dataclass
from enum import Enum
from compiler.lexer.lexer import TokenizerLexer
from compiler.parser.parser import Parser
from compiler.parser.parser_error import ParseError
from compiler.interpreter.interpreter import Interpreter
from compiler.interpreter.environment import KidlangRuntimeError
from compiler.token import Token, TokenType
STATEMENT_STARTERS = {
    TokenType.MAKE,
    TokenType.CHANGE,
    TokenType.SAY,
    TokenType.GIVE,
    TokenType.TO,
    TokenType.IF,
    TokenType.REPEAT,
}
BLOCK_OPENERS = {TokenType.TO, TokenType.IF, TokenType.REPEAT}
def format_ast(node, indent=0):
    pad = "  " * indent
    if is_dataclass(node) and not isinstance(node, Token):
        lines = [f"{type(node).__name__}"]
        for f in fields(node):
            value = getattr(node, f.name)
            lines.append(f"{pad}  {f.name}: {format_ast(value, indent + 2)}")
        return "\n".join(lines)
    if isinstance(node, Token):
        return f"{node.type.name}('{node.lexeme}')"
    if isinstance(node, list):
        if not node:
            return "[]"
        lines = []
        for item in node:
            lines.append(f"{pad}  - {format_ast(item, indent + 2)}")
        return "\n" + "\n".join(lines)
    if isinstance(node, Enum):
        return node.name
    return repr(node)
def run_file(path, debug=False):
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    tokens = TokenizerLexer().tokenize(source)
    program = Parser(tokens).parse()
    if debug:
        print(f"=== Source ({path}) ===")
        print(source)
        print("=== Tokens ===")
        for token in tokens:
            print(f"  {token.type.name:<14} {token.lexeme!r}")
        print("\n=== AST ===")
        print(format_ast(program))
        print("\n=== Output ===")
    Interpreter().interpret(program)
def block_depth(source):
    try:
        tokens = TokenizerLexer().tokenize(source)
    except Exception:
        return 0 
    depth = 0
    for token in tokens:
        if token.type in BLOCK_OPENERS:
            depth += 1
        elif token.type == TokenType.END:
            depth -= 1
    return depth
def is_expression_only(tokens):
    meaningful = [t for t in tokens if t.type != TokenType.EOF]
    if not meaningful:
        return False
    if meaningful[0].type in STATEMENT_STARTERS:
        return False
    types = {t.type for t in meaningful}
    if TokenType.COLON in types or TokenType.END in types:
        return False
    return True
def run_console_chunk(interpreter, source):
    tokens = TokenizerLexer().tokenize(source)
    if is_expression_only(tokens):
        parser = Parser(tokens)
        try:
            expr = parser.expression()
        except ParseError as err:
            print(f"Oops! {err.message}", file=sys.stderr)
            return
        if parser.is_at_end():
            try:
                value = interpreter.evaluate(expr)
            except KidlangRuntimeError as err:
                print(f"Uh oh :( {err.message}", file=sys.stderr)
                return
            if value is not None:
                print(interpreter.stringify(value))
            return
    program = Parser(tokens).parse()
    interpreter.interpret(program)
def run_console():
    interpreter = Interpreter()
    buffer = []
    while True:
        prompt = ">>> " if not buffer else "...  "
        try:
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not buffer and line.strip() in ("exit", "quit"):
            break
        if not buffer and line.strip() == "":
            continue
        buffer.append(line)
        source = "\n".join(buffer)
        if block_depth(source) > 0:
            continue 
        buffer = []
        run_console_chunk(interpreter, source)
def main():
    args = sys.argv[1:]
    debug = "--debug" in args
    paths = [a for a in args if not a.startswith("--")]
    if paths:
        run_file(paths[0], debug=debug)
    else:
        run_console()
if __name__ == "__main__":
    main()
