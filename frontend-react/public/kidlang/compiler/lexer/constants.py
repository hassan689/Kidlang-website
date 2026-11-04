OPERATORS = {
    "+": "PLUS", "-": "MINUS", "*": "MULTIPLY", "/": "DIVIDE",
    "%": "MODULO", "**": "POWER",
    "=": "ASSIGN", "+=": "ADD_ASSIGN", "-=": "SUB_ASSIGN",
    "*=": "MUL_ASSIGN", "/=": "DIV_ASSIGN",
    "==": "EQUAL", "!=": "NOT_EQUAL",
    "<": "LESS_THAN", ">": "GREATER_THAN",
    "<=": "LESS_EQUAL", ">=": "GREATER_EQUAL",
    "&&": "AND", "||": "OR", "!": "NOT"
}

PUNCTUATION = {
    "(": "LPAREN", ")": "RPAREN",
    "{": "LBRACE", "}": "RBRACE",
    "[": "LBRACKET", "]": "RBRACKET",
    ",": "COMMA", ";": "SEMICOLON",
    ":": "COLON", ".": "DOT"
}

KEYWORDS = {
    "make": "MAKE", "change": "CHANGE", "to": "TO", "with": "WITH",
    "say": "SAY", "give": "GIVE", "back": "BACK",
    "if": "IF", "otherwise": "OTHERWISE",
    "repeat": "REPEAT", "while": "WHILE", "times": "TIMES", "end": "END",
    "and": "AND_KW", "or": "OR_KW", "not": "NOT_KW",
    "true": "TRUE", "false": "FALSE", "nil": "NIL"
}