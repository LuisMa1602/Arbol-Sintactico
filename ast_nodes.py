from dataclasses import dataclass
from typing import List, Optional, Union

@dataclass
class ASTNode:
    pass

@dataclass
class Program(ASTNode):
    statements: List[ASTNode]

@dataclass
class Decl(ASTNode):
    type_name: str
    identifier: str
    value: Optional[ASTNode]

@dataclass
class Assign(ASTNode):
    identifier: str
    value: ASTNode

@dataclass
class If(ASTNode):
    condition: ASTNode
    then_branch: ASTNode
    else_branch: Optional[ASTNode]

@dataclass
class While(ASTNode):
    condition: ASTNode
    body: ASTNode

@dataclass
class Return(ASTNode):
    value: Optional[ASTNode]

@dataclass
class Block(ASTNode):
    statements: List[ASTNode]

@dataclass
class BinOp(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

@dataclass
class UnaryOp(ASTNode):
    op: str
    operand: ASTNode

@dataclass
class Literal(ASTNode):
    value: Union[int, float, str]

@dataclass
class Identifier(ASTNode):
    name: str