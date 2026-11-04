try:
    from compiler.token import Token, TokenType
    from compiler.lexer.constants import OPERATORS, PUNCTUATION, KEYWORDS
except ImportError:
    import os
    import sys
    sys.path.append(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    from compiler.token import Token, TokenType
    from compiler.lexer.constants import OPERATORS, PUNCTUATION, KEYWORDS
class TokenizerLexer:
    def __init__(self):
        self.tokens = []
        self.operators = OPERATORS
        self.punctuation = PUNCTUATION
        self.keywords = KEYWORDS

    def tokenize(self, code):
        self.tokens = []
        # Some editors (and PowerShell) save files with a leading byte-order
        # mark: skip it so the first real character lexes correctly.
        if code.startswith("\ufeff"):
            code = code[1:]
        i = 0
        line = 1
        while i < len(code):
            char = code[i]

            if char == "\n":
                line += 1
                i += 1
                continue
            if char.isspace():
                i += 1
                continue
            if char == "#":
                while i < len(code) and code[i] != "\n":
                    i += 1
                continue

            # numbers int or floats
            if char.isdigit():
                num = char
                i += 1
                is_float = False
                while i < len(code) and (code[i].isdigit() or code[i] == "."):
                    if code[i] == ".":
                        if is_float:
                            break
                        is_float = True
                    num += code[i]
                    i += 1
                if is_float:   #if they got the float then handle them accordingly 
                    self.tokens.append(Token(TokenType.FLOAT, num, float(num), line))
                else:
                    self.tokens.append(Token(TokenType.INT, num, int(num), line))
                continue

            # identifiers or keywords 
            if char.isalpha() or char == "_":
                ident = char
                i += 1
                while i < len(code) and (code[i].isalnum() or code[i] == "_"):
                    ident += code[i]
                    i += 1
                if ident in self.keywords:
                    token_type = TokenType[self.keywords[ident]]
                    self.tokens.append(Token(token_type, ident, None, line))
                else:
                    self.tokens.append(Token(TokenType.IDENTIFIER, ident, None, line))
                continue

            # strings
            if char in ('"', "'"):
                quote = char
                string_val = ""
                i += 1
                while i < len(code) and code[i] != quote:
                    if code[i] == "\n":
                        line += 1
                    string_val += code[i]
                    i += 1
                i += 1  # consume the closing quote
                self.tokens.append(Token(TokenType.STRING, string_val, string_val, line))
                continue

            # two-character operators (e.g. ==, !=, <=, >=, **, +=)
            if i + 1 < len(code):   # this will check the complete code length 
                two_char = code[i:i + 2] 
                if two_char in self.operators:
                    token_type = TokenType[self.operators[two_char]]
                    self.tokens.append(Token(token_type, two_char, None, line))   # append it to the main tree 
                    i += 2
                    continue
            # handling the single characters 
            if char in self.operators:
                token_type = TokenType[self.operators[char]]
                self.tokens.append(Token(token_type, char, None, line))
                i += 1
                continue
            if char in self.punctuation:   # checking for the punctuation 
                token_type = TokenType[self.punctuation[char]]
                self.tokens.append(Token(token_type, char, None, line))
                i += 1
                continue
            raise Exception(f"Invalid character {char!r} on line {line} :( ")
        self.tokens.append(Token(TokenType.EOF, "", None, line))
        return self.tokens
# you can use this to test the lexer but i prefer use your own main()
""" python -c "from compiler.lexer.lexer import TokenizerLexer; [print(t) for t in TokenizerLexer().tokenize('make x 1 + 2 * 3:')]" """
""" if __name__ == "__main__":
    lexer = TokenizerLexer()

    code = '''
    var x = 10;
    var y = x + 20.5;
    if (y >= 30) {
        print("Hello World");
    }
    '''

    for token in lexer.tokenize(code):
        print(token)
 """
 