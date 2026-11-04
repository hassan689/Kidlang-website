from dataclasses import dataclass
from enum import Enum, auto
from typing import Any
class TokenType(Enum):
    INT = auto()
    FLOAT = auto()
    STRING = auto()
    IDENTIFIER = auto()



    MAKE = auto()        # make x 0:       -> declare a variable
    CHANGE = auto()      # change x to 5:  -> assign
    TO = auto()          # change x TO ... / to add with ...
    WITH = auto()        # to add WITH a and b:
    SAY = auto()         # say "hello":    -> print
    GIVE = auto()        # give back ...:  -> return
    BACK = auto()
    IF = auto()
    OTHERWISE = auto()   # the "else" branch
    REPEAT = auto()      # repeat while ... / repeat N times
    WHILE = auto()
    TIMES = auto()
    END = auto()        
    AND_KW = auto()
    OR_KW = auto()
    NOT_KW = auto()
    TRUE = auto()
    FALSE = auto()
    NIL = auto()
    
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    POWER = auto()
    # assignment operators 
    ASSIGN = auto()
    ADD_ASSIGN = auto()
    SUB_ASSIGN = auto()
    MUL_ASSIGN = auto()
    DIV_ASSIGN = auto()
    # these are the operaters 
    EQUAL = auto()
    NOT_EQUAL = auto()
    LESS_THAN = auto()
    GREATER_THAN = auto()
    LESS_EQUAL = auto()
    GREATER_EQUAL = auto()

    AND = auto()
    OR = auto()
    NOT = auto()
    # these are the brackets 
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    SEMICOLON = auto()
    COLON = auto()
    DOT = auto()

    EOF = auto()


@dataclass
class Token:
    type: TokenType
    lexeme: str = ""
    literal: Any = None
    line: int = 0
