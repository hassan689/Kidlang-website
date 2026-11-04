# The parser turns a flat list of tokens into a tree of statements and
# rule is a method, the precedence chain is encoded by which method calls
# which, and errors are reported via ParseError 
# synchronize(). Binary rules loop (left-associative); power recurse
""" calculates a number raised to a given exponent by continually multiplying the base by 
itself and reducing the exponent, utilizing the recurrence relation  """
""" Simple working steps """
""" 
1. parse() -> calls safe_statement()
2. statement() -> sees TokenType.MAKE
3. make_statement():
   - Not a window/sprite declaration
   - Consumes IDENTIFIER "total"
   - No initializer (next token is COLON)
4. Returns VarDeclaration("total", None)
5. Program contains this statement
"""
# (right-associative).
try:
    from compiler.token import Token, TokenType
except ImportError:
    import os
    import sys

    sys.path.append(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    from compiler.token import Token, TokenType
from compiler.abstract_syntax_tree import (Program,Block,Literal,Variable,Grouping,Unary,
    Power,
    Factor,
    Term,
    Comparison,
    Equality,
    LogicAnd,
    LogicOr,
    Assignment,
    Call,
    Get,
    Index,
    ListLiteral,
    DictLiteral,
    VarDeclaration,
    ExpressionStatement,
    IfStatement,
    WhileStatement,
    RepeatStatement,
    SayStatement,
    ReturnStatement,
    FunctionDeclaration,
    WindowDeclaration,
    SpriteDeclaration,
    CollisionRule,
    BackgroundStatement,
    MoveStatement,
    SpeedStatement,
    BounceStatement,
    PlayStatement,
    StopSoundStatement,
    RecordStatement,
    BeepStatement,
    PlayNoteStatement,
)
import sys
from compiler.parser.parser_error import ParseError
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
    def parse(self):
        statements = []
        while not self.is_at_end():
            stmt = self.safe_statement()
            if stmt is not None:
                statements.append(stmt)
        return Program(statements)

    def safe_statement(self):
        # Parse one statement, but recover from errors so one mistake
        # doesn't stop the whole program from parsing.
        try:
            return self.statement()
        except ParseError as err:
            token = err.token
            where = f"'{token.lexeme}'" if token.lexeme else "end of program"
            print(
                f"Oops! Parse error on line {token.line} near {where}: {err.message}",
                file=sys.stderr,
            )
            self.synchronize()
            return None
    def statement(self):
        if self.match(TokenType.MAKE):
            return self.make_statement()
        if self.match(TokenType.CHANGE):
            return self.change_statement()
        if self.match(TokenType.SAY):
            return self.say_statement()
        if self.match(TokenType.GIVE):
            return self.give_back_statement()
        if self.match(TokenType.TO):
            return self.function_definition()
        if self.match(TokenType.IF):
            return self.if_statement()
        if self.match(TokenType.REPEAT):
            return self.repeat_statement()
        # sound commands start with a plain word (kept usable as names elsewhere)
        if self.match_word("play"):
            return self.play_statement()
        if self.match_word("beep"):
            return self.beep_statement()
        if self.match_word("record"):
            return self.record_statement()
        if self.match_word("stop"):
            return self.stop_sound_statement()
        return self.expression_statement()
    # -- simple statements (end with ':') -----------------------------------
    def make_statement(self):
        # 'window' and 'sprite' are special only right after 'make'; elsewhere
        # they are ordinary names, so we match them by word (not as keywords).
        if self.match_word("window"):
            return self.window_declaration()
        if self.match_word("sprite"):
            return self.sprite_declaration()

        name = self.consume(TokenType.IDENTIFIER, "Expected a name after 'make'.")
        initializer = None
        if not self.check(TokenType.COLON):
            initializer = self.expression()
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'make' statement.")
        return VarDeclaration(name.lexeme, initializer)
# this one is the game block 
    def window_declaration(self):
        width = self.expression()
        height = self.expression()
        title = self.expression()
        self.consume(TokenType.COLON, "Expected ':' after 'make window <w> <h> <title>'.")
        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.window_item())
        self.consume(TokenType.END, "Expected 'end' to close the window.")
        return WindowDeclaration(width, height, title, body)

    def window_item(self):
        if self.match_word("background"):
            color = self.expression()
            self.consume(TokenType.COLON, "Expected ':' after 'background <color>'.")
            return BackgroundStatement(color)
        if self.match(TokenType.SAY):
            return self.say_statement()
        if self.match_word("when"):
            return self.collision_rule()
        if self.match(TokenType.MAKE):
            self.consume_word("sprite", "Inside a window you can only 'make sprite ...'.")
            return self.sprite_declaration()
        raise ParseError(
            self.peek(),
            "Inside a window, use 'background <color>:', 'make sprite ...', "
            "'say <text> at <x> <y> ...:', or 'when <a> hits <b>:'.",
        )

    def sprite_declaration(self):
        name = self.consume(
            TokenType.IDENTIFIER, "Expected a name for the sprite (like 'player')."
        )
        image = self.expression()
        self.consume_word("at", "Expected 'at' after the sprite picture.")
        x = self.expression()
        y = self.expression()
        self.consume(
            TokenType.COLON, "Expected ':' after 'make sprite <name> <pic> at <x> <y>'."
        )
        behaviors = []
        while not self.check(TokenType.END) and not self.is_at_end():
            behaviors.append(self.sprite_behavior())
        self.consume(TokenType.END, "Expected 'end' to close the sprite.")
        return SpriteDeclaration(name.lexeme, image, x, y, behaviors)
    def collision_rule(self):
        a = self.consume(TokenType.IDENTIFIER, "Expected a sprite name after 'when'.")
        self.consume_word("hits", "Expected 'hits' between the two sprite names.")
        b = self.consume(TokenType.IDENTIFIER, "Expected a sprite name after 'hits'.")
        self.consume(TokenType.COLON, "Expected ':' after 'when <a> hits <b>'.")
        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())
        self.consume(TokenType.END, "Expected 'end' to close the 'when'.")
        return CollisionRule(a.lexeme, b.lexeme, body)
    def sprite_behavior(self):
        if self.match_word("move"):
            self.consume(TokenType.WITH, "Expected 'with' after 'move'.")
            self.consume_word("arrows", "Expected 'arrows' after 'move with'.")
            self.consume(TokenType.COLON, "Expected ':' after 'move with arrows'.")
            return MoveStatement("arrows")
        if self.match_word("speed"):
            value = self.expression()
            self.consume(TokenType.COLON, "Expected ':' after 'speed <number>'.")
            return SpeedStatement(value)
        if self.match_word("bounce"):
            self.consume_word("around", "Expected 'around' after 'bounce'.")
            self.consume(TokenType.COLON, "Expected ':' after 'bounce around'.")
            return BounceStatement()
        raise ParseError(
            self.peek(),
            "Inside a sprite, use 'move with arrows:', 'speed <n>:', or 'bounce around:'.",
        )
    def change_statement(self):
        target = self.call()
        self.consume(TokenType.TO, "Expected 'to' after the name in a 'change' statement.")
        value = self.expression()
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'change' statement.")
        if not isinstance(target, (Variable, Get, Index)):
            raise ParseError(self.previous(), "You can only change a variable, property, or list item.")
        return ExpressionStatement(Assignment(target, value))
    def say_statement(self):
        value = self.expression()
        x = y = color = size = font = None
        # optional styling, in any order:  at <x> <y>  in <color>  size <n>  font <name>
        while True:
            if self.match_word("at"):
                x = self.expression()
                y = self.expression()
            elif self.match_word("in"):
                color = self.expression()
            elif self.match_word("size"):
                size = self.expression()
            elif self.match_word("font"):
                font = self.expression()
            else:
                break
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'say' statement.")
        return SayStatement(value, x, y, color, size, font)
    def give_back_statement(self):
        self.consume(TokenType.BACK, "Expected 'back' after 'give'.")
        value = None
        if not self.check(TokenType.COLON):
            value = self.expression()
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'give back' statement.")
        return ReturnStatement(value)
    def expression_statement(self):
        expr = self.expression()
        self.consume(TokenType.COLON, "Expected ':' at the end of the statement.")
        return ExpressionStatement(expr)
    #  sound statements 
    def optional_seconds(self):
        # 'seconds' / 'second' after a number is friendly flavor; ignore it
        if not self.match_word("seconds"):
            self.match_word("second")
    def play_statement(self):
        if self.match_word("note"):
            note = self.expression()
            duration = None
            if self.match_word("for"):
                duration = self.expression()
                self.optional_seconds()
            self.consume(TokenType.COLON, "Expected ':' after 'play note ...'.")
            return PlayNoteStatement(note, duration)
        filename = self.expression()
        volume = None
        loop = False
        while True:
            if self.match_word("at"):
                volume = self.expression()
            elif self.match_word("looping"):
                loop = True
            else:
                break
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'play' statement.")
        return PlayStatement(filename, volume, loop)
    def beep_statement(self):
        self.consume_word("at", "Expected 'at' after 'beep', like 'beep at 440'.")
        frequency = self.expression()
        duration = None
        if self.match_word("for"):
            duration = self.expression()
            self.optional_seconds()
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'beep' statement.")
        return BeepStatement(frequency, duration)
    def record_statement(self):
        self.consume_word("for", "Expected 'for' after 'record', like 'record for 3 seconds'.")
        seconds = self.expression()
        self.optional_seconds()
        save_as = None
        if self.match_word("save"):
            self.consume_word("as", "Expected 'as' after 'save'.")
            save_as = self.expression()
        self.consume(TokenType.COLON, "Expected ':' at the end of a 'record' statement.")
        return RecordStatement(seconds, save_as)
    def stop_sound_statement(self):
        self.consume_word("sound", "Expected 'sound' after 'stop' (write 'stop sound:').")
        self.consume(TokenType.COLON, "Expected ':' after 'stop sound'.")
        return StopSoundStatement()        
    # block statements (header ends with ':', closed with 'end') 
    def function_definition(self):
        name = self.consume(TokenType.IDENTIFIER, "Expected a function name after 'to'.")
        params = []
        if self.match(TokenType.WITH):
            params.append(
                self.consume(TokenType.IDENTIFIER, "Expected a parameter name.").lexeme
            )
            while self.match(TokenType.AND_KW):
                params.append(
                    self.consume(TokenType.IDENTIFIER, "Expected a parameter name.").lexeme
                )
        self.consume(TokenType.COLON, "Expected ':' after the function header.")
        body = self.block()
        self.consume(TokenType.END, "Expected 'end' to close the function.")
        return FunctionDeclaration(name.lexeme, params, body)

    def if_statement(self):
        condition = self.expression()
        self.consume(TokenType.COLON, "Expected ':' after the 'if' condition.")
        then_branch = self.block()
        else_branch = None
        if self.match(TokenType.OTHERWISE):
            self.consume(TokenType.COLON, "Expected ':' after 'otherwise'.")
            else_branch = self.block()
        self.consume(TokenType.END, "Expected 'end' to close the 'if'.")
        return IfStatement(condition, then_branch, else_branch)

    def repeat_statement(self):
        if self.match(TokenType.WHILE):
            condition = self.expression()
            self.consume(TokenType.COLON, "Expected ':' after the 'repeat while' condition.")
            body = self.block()
            self.consume(TokenType.END, "Expected 'end' to close the loop.")
            return WhileStatement(condition, body)

        count = self.expression()
        self.consume(TokenType.TIMES, "Expected 'times' after the repeat count.")
        self.consume(TokenType.COLON, "Expected ':' after 'repeat ... times'.")
        body = self.block()
        self.consume(TokenType.END, "Expected 'end' to close the loop.")
        return RepeatStatement(count, body)

    def block(self):
        # A block runs until 'end' or 'otherwise' (the caller consumes those).
        statements = []
        while (
            not self.check(TokenType.END)
            and not self.check(TokenType.OTHERWISE)
            and not self.is_at_end()
        ):
            statements.append(self.statement())
        return Block(statements)

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.logic_or()
        if self.match(TokenType.ASSIGN):
            equals = self.previous()
            value = self.assignment()  # right-associative
            if isinstance(expr, (Variable, Get, Index)):
                return Assignment(expr, value)
            raise ParseError(equals, "Invalid assignment target.")
        return expr

    def logic_or(self):
        expr = self.logic_and()
        while self.match(TokenType.OR, TokenType.OR_KW):
            operator = self.previous()
            right = self.logic_and()
            expr = LogicOr(expr, operator, right)
        return expr

    def logic_and(self):
        expr = self.equality()
        while self.match(TokenType.AND, TokenType.AND_KW):
            operator = self.previous()
            right = self.equality()
            expr = LogicAnd(expr, operator, right)
        return expr

    def equality(self):
        expr = self.comparison()
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expr = Equality(expr, operator, right)
        return expr

    def comparison(self):
        expr = self.term()
        while self.match(
            TokenType.LESS_THAN,
            TokenType.GREATER_THAN,
            TokenType.LESS_EQUAL,
            TokenType.GREATER_EQUAL,
        ):
            operator = self.previous()
            right = self.term()
            expr = Comparison(expr, operator, right)
        return expr

    def term(self):
        # left-associative: (2 - 1) + 1, not 2 - (1 + 1)
        expr = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            expr = Term(expr, operator, right)
        return expr

    def factor(self):
        # * / %
        expr = self.unary()
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            operator = self.previous()
            right = self.unary()
            expr = Factor(expr, operator, right)
        return expr

    def unary(self):
        if self.match(TokenType.NOT, TokenType.NOT_KW, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return Unary(operator, right)
        return self.power()

    def power(self):
        # ** is right-associative and binds tighter than unary minus
        expr = self.call()
        if self.match(TokenType.POWER):
            operator = self.previous()
            right = self.unary()
            return Power(expr, operator, right)
        return expr

    def call(self):
        expr = self.primary()
        while True:
            if self.match(TokenType.LPAREN):
                expr = self.finish_call(expr)
            elif self.match(TokenType.LBRACKET):
                index = self.expression()
                self.consume(TokenType.RBRACKET, "Expected ']' after the index.")
                expr = Index(expr, index)
            elif self.match(TokenType.DOT):
                name = self.consume(
                    TokenType.IDENTIFIER, "Expected a property name after '.'." # checking if the proper name is called after ().name() like this
                )
                expr = Get(expr, name.lexeme)
            else:
                break
        return expr
    
    def finish_call(self, callee):
        arguments = []
        if not self.check(TokenType.RPAREN):
            arguments.append(self.expression())
            while self.match(TokenType.COMMA):
                arguments.append(self.expression())
        self.consume(TokenType.RPAREN, "Expected ')' after arguments.")
        return Call(callee, arguments)
    # TRUE /FALSE / NIL
    def primary(self):
        if self.match(TokenType.TRUE):
            return Literal(True)
        if self.match(TokenType.FALSE):
            return Literal(False)
        if self.match(TokenType.NIL):
            return Literal(None)
        if self.match(TokenType.INT, TokenType.FLOAT, TokenType.STRING):
            return Literal(self.previous().literal)
        if self.match(TokenType.LBRACKET):
            return self.list_literal()
        if self.match(TokenType.LBRACE):
            return self.dict_literal()
        if self.match(TokenType.IDENTIFIER):
            return Variable(self.previous().lexeme)
        if self.match(TokenType.LPAREN):    # checking the parenthesis
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression.")
            return Grouping(expr)
        raise ParseError(self.peek(), "Expected an expression.")

    def list_literal(self):
        elements = []
        if not self.check(TokenType.RBRACKET):
            elements.append(self.expression())
            while self.match(TokenType.COMMA):
                if self.check(TokenType.RBRACKET):
                    break
                elements.append(self.expression())
        self.consume(TokenType.RBRACKET, "Expected ']' after the list.")
        return ListLiteral(elements)

    def dict_literal(self):
        entries = []
        if not self.check(TokenType.RBRACE):
            entries.append(self.dict_entry())
            while self.match(TokenType.COMMA):
                if self.check(TokenType.RBRACE):
                    break
                entries.append(self.dict_entry())
        self.consume(TokenType.RBRACE, "Expected '}' after the dictionary.")
        return DictLiteral(entries)

    def dict_entry(self):
        if self.match(TokenType.IDENTIFIER):
            key = Literal(self.previous().lexeme)
        else:
            key = self.expression()
        self.consume(TokenType.COLON, "Expected ':' between a dictionary key and value.")
        value = self.expression()
        return (key, value)

    # this one is the helper fucntion to help the program to match
    def match(self, *types) -> bool:
        for token_type in types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def check(self, token_type) -> bool:
        if self.is_at_end():
            return False
        return self.peek().type == token_type

    def check_word(self, word) -> bool:
        # a plain identifier whose text is `word` (context-sensitive keyword)
        return self.check(TokenType.IDENTIFIER) and self.peek().lexeme == word

    def match_word(self, word) -> bool:
        if self.check_word(word):
            self.advance()
            return True
        return False

    def consume_word(self, word, message) -> Token:
        if self.check_word(word):
            return self.advance()
        raise ParseError(self.peek(), message)

    def advance(self) -> Token:
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def peek(self) -> Token:
        return self.tokens[self.current]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]

    def consume(self, token_type, message) -> Token:
        if self.check(token_type):
            return self.advance()
        raise ParseError(self.peek(), message)

    def is_at_end(self) -> bool:
        return self.peek().type == TokenType.EOF

    def error(self, token, message):
        raise ParseError(token, message)

    def synchronize(self):
        # discard tokens until we are likely at the start of the next
        # statement, so one error doesn't cascade into many. A statement
        # ends with ':' (so the next one starts after it) or begins with a
        # statement keyword.
        self.advance()
        while not self.is_at_end():
            if self.previous().type == TokenType.COLON:
                return
            if self.peek().type in (
                TokenType.MAKE,
                TokenType.CHANGE,
                TokenType.SAY,
                TokenType.GIVE,
                TokenType.TO,
                TokenType.IF,
                TokenType.REPEAT,
                TokenType.END,
            ):
                return
            self.advance()


if __name__ == "__main__":
    from compiler.lexer.lexer import TokenizerLexer
    source = "make total 23 + 2 * 11:"
    tokens = TokenizerLexer().tokenize(source)
    print(Parser(tokens).parse())