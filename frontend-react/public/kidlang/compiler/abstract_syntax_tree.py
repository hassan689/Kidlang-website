from dataclasses import dataclass
from typing import Any, List, Optional
from compiler.token import Token
class Expression:
    # this is the base class for all expressions
    # it is used to represent the different types of expressions in the language
    pass
class Statement:
    pass
class Declaration(Statement):
    pass
@dataclass
class Program:
    statements: List[Statement]
@dataclass
class Block(Statement):
    statements: List[Statement]
@dataclass
class Literal(Expression):
    value: Any
@dataclass
class Variable(Expression):
    name: str
@dataclass
class Grouping(Expression):
    expression: Expression
@dataclass
class Unary(Expression):
    operator: Token
    right: Expression
@dataclass
class Power(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class Factor(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class Term(Expression):
    left: Expression
    operator: Token
    right: Expression

@dataclass
class Comparison(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class Equality(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class LogicAnd(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class LogicOr(Expression):
    left: Expression
    operator: Token
    right: Expression
@dataclass
class Assignment(Expression):
    target: Expression
    value: Expression
@dataclass
class Call(Expression):
    callee: Expression
    arguments: List[Expression]
@dataclass
class Get(Expression):
    obj: Expression
    name: str
@dataclass
class Index(Expression):
    obj: Expression
    index: Expression
@dataclass
class ListLiteral(Expression):
    elements: List[Expression]
@dataclass
class DictLiteral(Expression):
    entries: List[tuple[Expression, Expression]]

# here we will define the declarations and statements
@dataclass
class VarDeclaration(Declaration):
    name: str
    initializer: Optional[Expression]
@dataclass
class ExpressionStatement(Statement):
    expression: Expression
@dataclass
class IfStatement(Statement):
    condition: Expression
    then_branch: Statement
    else_branch: Optional[Statement]
@dataclass
class WhileStatement(Statement):
    condition: Expression
    body: Statement
@dataclass
class ForStatement(Statement):
    initializer: Optional[Statement]
    condition: Optional[Expression]
    increment: Optional[Expression]
    body: Statement
@dataclass
class SayStatement(Statement):
    expression: Expression
    # Optional styling. When position (x/y) is given, the text is drawn on the
    # game window instead of (just) printed. All of these may be None.
    x: Optional[Expression] = None
    y: Optional[Expression] = None
    color: Optional[Expression] = None
    size: Optional[Expression] = None
    font: Optional[Expression] = None
@dataclass
class RepeatStatement(Statement):
    count: Expression
    body: Block
@dataclass
class ReturnStatement(Statement):
    value: Optional[Expression]
@dataclass
class FunctionDeclaration(Declaration):
    name: str
    params: List[str]
    body: Block
@dataclass
class ClassDeclaration(Declaration):
    name: str
    methods: List[FunctionDeclaration]

@dataclass
class WindowDeclaration(Statement):
    width: Expression
    height: Expression
    title: Expression
    body: List[Statement]
@dataclass
class SpriteDeclaration(Statement):
    name: str
    image: Expression
    x: Expression
    y: Expression
    behaviors: List[Statement]
@dataclass
class CollisionRule(Statement):
    sprite_a: str
    sprite_b: str
    body: List[Statement]
@dataclass
class PlayStatement(Statement):
    filename: Expression
    volume: Optional[Expression]  # 0-100
    loop: bool
@dataclass
class StopSoundStatement(Statement):
    pass
@dataclass
class RecordStatement(Statement):
    seconds: Expression
    save_as: Optional[Expression]
@dataclass
class BeepStatement(Statement):
    frequency: Expression  # a number in Hz, or a note name like "A4"
    duration: Optional[Expression]
@dataclass
class PlayNoteStatement(Statement):
    note: Expression
    duration: Optional[Expression]
@dataclass
class BackgroundStatement(Statement):
    color: Expression
@dataclass
class MoveStatement(Statement):
    mode: str  # currently only "arrows"
@dataclass
class SpeedStatement(Statement):
    value: Expression
@dataclass
class BounceStatement(Statement):
    pass
