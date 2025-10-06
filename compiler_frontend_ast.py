import re
from dataclasses import dataclass
from typing import List, Optional, Tuple
from ast_nodes import *    # requires ast_nodes.py in same directory

# -------------------------
# Token codes (según PDF)
# -------------------------
TOKEN_CODES = {
    "IDENTIFIER": 0,
    "INT": 1,
    "REAL": 2,
    "STRING": 3,
    "TYPE": 4,
    "OP_SUMA": 5,
    "OP_MUL": 6,
    "OP_REL": 7,
    "OP_OR": 8,
    "OP_AND": 9,
    "OP_NOT": 10,
    "OP_IGUAL": 11,
    "SEMICOLON": 12,
    "COMMA": 13,
    "LPAREN": 14,
    "RPAREN": 15,
    "LBRACE": 16,
    "RBRACE": 17,
    "ASSIGN": 18,
    "IF": 19,
    "WHILE": 20,
    "RETURN": 21,
    "ELSE": 22,
    "DOLLAR": 23
}

RESERVED = {
    "if": ("IF", TOKEN_CODES["IF"]),
    "while": ("WHILE", TOKEN_CODES["WHILE"]),
    "return": ("RETURN", TOKEN_CODES["RETURN"]),
    "else": ("ELSE", TOKEN_CODES["ELSE"]),
    "int": ("TYPE", TOKEN_CODES["TYPE"]),
    "float": ("TYPE", TOKEN_CODES["TYPE"]),
    "void": ("TYPE", TOKEN_CODES["TYPE"])
}

OPERATORS = {
    "+": ("OP_SUMA", TOKEN_CODES["OP_SUMA"]),
    "-": ("OP_SUMA", TOKEN_CODES["OP_SUMA"]),
    "*": ("OP_MUL", TOKEN_CODES["OP_MUL"]),
    "/": ("OP_MUL", TOKEN_CODES["OP_MUL"]),
    "=": ("ASSIGN", TOKEN_CODES["ASSIGN"]),
    "==": ("OP_IGUAL", TOKEN_CODES["OP_IGUAL"]),
    "!=": ("OP_IGUAL", TOKEN_CODES["OP_IGUAL"]),
    "<": ("OP_REL", TOKEN_CODES["OP_REL"]),
    "<=": ("OP_REL", TOKEN_CODES["OP_REL"]),
    ">": ("OP_REL", TOKEN_CODES["OP_REL"]),
    ">=": ("OP_REL", TOKEN_CODES["OP_REL"]),
    "&&": ("OP_AND", TOKEN_CODES["OP_AND"]),
    "||": ("OP_OR", TOKEN_CODES["OP_OR"]),
    "!": ("OP_NOT", TOKEN_CODES["OP_NOT"]),
    ";": ("SEMICOLON", TOKEN_CODES["SEMICOLON"]),
    ",": ("COMMA", TOKEN_CODES["COMMA"]),
    "(": ("LPAREN", TOKEN_CODES["LPAREN"]),
    ")": ("RPAREN", TOKEN_CODES["RPAREN"]),
    "{": ("LBRACE", TOKEN_CODES["LBRACE"]),
    "}": ("RBRACE", TOKEN_CODES["RBRACE"])
}

# -------------------------
# Token dataclass
# -------------------------
@dataclass
class Token:
    lexeme: str
    type_name: str
    code: int
    line: int
    column: int

    def __repr__(self):
        return f"{self.lexeme!r} | {self.type_name} | {self.code} (Ln {self.line}, Col {self.column})"

# -------------------------
# Lexer
# -------------------------
class LexerError(Exception):
    pass

class Lexer:
    """
    Analizador léxico:
    - Identificadores, enteros, reales, strings
    - Comentarios // y /* */
    - Operadores multi-char detectados primero (==, !=, <=, >=, &&, ||)
    """
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.length = len(text)
        self._re_whitespace = re.compile(r"\s+")
        self._re_identifier = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
        self._re_int = re.compile(r"\d+")
        self._re_real = re.compile(r"\d+\.\d+")
        self._re_string = re.compile(r'"([^"\\]|\\.)*"')
        self._multi_ops = ["==", "!=", "<=", ">=", "&&", "||"]

    def _peek(self, n=1) -> str:
        if self.pos + n - 1 >= self.length:
            return ''
        return self.text[self.pos:self.pos + n]

    def _advance(self, n=1):
        for _ in range(n):
            if self.pos >= self.length:
                return
            ch = self.text[self.pos]
            self.pos += 1
            if ch == '\n':
                self.line += 1
                self.col = 1
            else:
                self.col += 1

    def _skip_whitespace_and_comments(self):
        while self.pos < self.length:
            m = self._re_whitespace.match(self.text, self.pos)
            if m:
                adv = m.end() - m.start()
                chunk = self.text[self.pos:self.pos+adv]
                lines = chunk.splitlines(True)
                if len(lines) > 1:
                    self.line += len(lines) - 1
                    self.col = 1 + len(lines[-1])
                else:
                    self.col += adv
                self.pos += adv
                continue
            if self._peek(2) == "//":
                while self.pos < self.length and self.text[self.pos] != '\n':
                    self.pos += 1
                continue
            if self._peek(2) == "/*":
                self.pos += 2
                while self.pos < self.length and self._peek(2) != "*/":
                    if self.text[self.pos] == '\n':
                        self.line += 1
                        self.col = 1
                        self.pos += 1
                    else:
                        self.pos += 1
                if self._peek(2) == "*/":
                    self.pos += 2
                else:
                    raise LexerError(f"Comentario sin cerrar (línea {self.line})")
                continue
            break

    def next_token(self) -> Optional[Token]:
        self._skip_whitespace_and_comments()
        if self.pos >= self.length:
            return None

        start_line = self.line
        start_col = self.col

        # multi-char ops first
        for op in self._multi_ops:
            if self._peek(len(op)) == op:
                self._advance(len(op))
                tname, code = OPERATORS[op]
                return Token(op, tname, code, start_line, start_col)

        ch = self._peek(1)
        # string literal
        if ch == '"':
            m = self._re_string.match(self.text, self.pos)
            if not m:
                raise LexerError(f"String mal formado en línea {start_line}, columna {start_col}")
            lex = m.group(0)
            self._advance(len(lex))
            return Token(lex, "STRING", TOKEN_CODES["STRING"], start_line, start_col)

        # real before int
        m_real = self._re_real.match(self.text, self.pos)
        if m_real:
            lex = m_real.group(0)
            self._advance(len(lex))
            return Token(lex, "REAL", TOKEN_CODES["REAL"], start_line, start_col)

        m_int = self._re_int.match(self.text, self.pos)
        if m_int:
            lex = m_int.group(0)
            self._advance(len(lex))
            return Token(lex, "INT", TOKEN_CODES["INT"], start_line, start_col)

        m_id = self._re_identifier.match(self.text, self.pos)
        if m_id:
            lex = m_id.group(0)
            self._advance(len(lex))
            lower = lex.lower()
            if lower in RESERVED:
                type_name, code = RESERVED[lower]
                return Token(lex, type_name, code, start_line, start_col)
            else:
                return Token(lex, "IDENTIFIER", TOKEN_CODES["IDENTIFIER"], start_line, start_col)

        # single-char operators / punctuation
        ch1 = self._peek(1)
        if ch1 and ch1 in OPERATORS:
            self._advance(1)
            tname, code = OPERATORS[ch1]
            return Token(ch1, tname, code, start_line, start_col)

        # invalid char
        raise LexerError(f"Carácter inválido '{ch}' en línea {start_line}, columna {start_col}")

    def tokenize(self) -> List[Token]:
        tokens = []
        while True:
            tok = self.next_token()
            if tok is None:
                break
            tokens.append(tok)
        tokens.append(Token("$", "DOLLAR", TOKEN_CODES["DOLLAR"], self.line, self.col))
        return tokens

# -------------------------
# Parser -> construye AST
# -------------------------
class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errors: List[str] = []

    def _peek(self) -> Token:
        if self.pos >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.pos]

    def _advance(self):
        if self.pos < len(self.tokens):
            self.pos += 1

    def _expect(self, type_name: str) -> Token:
        tok = self._peek()
        if tok.type_name == type_name:
            self._advance()
            return tok
        raise ParseError(f"Se esperaba {type_name} en línea {tok.line}, columna {tok.column}, se obtuvo '{tok.lexeme}'")

    def parse_ast(self) -> Tuple[Program, List[str]]:
        try:
            stmts = self.stmt_list_collect()
            if self._peek().type_name != "DOLLAR":
                t = self._peek()
                raise ParseError(f"Token inesperado {t.lexeme!r} en línea {t.line}, columna {t.column}")
            return Program(stmts), self.errors
        except ParseError as e:
            self.errors.append(str(e))
            return Program([]), self.errors

    def stmt_list_collect(self) -> List[ASTNode]:
        stmts = []
        while True:
            tok = self._peek()
            if tok.type_name in ("RBRACE", "DOLLAR"):
                return stmts
            stmts.append(self.stmt())
        # unreachable

    def stmt(self) -> ASTNode:
        tok = self._peek()
        if tok.type_name == "TYPE":
            node = self.decl()
            self._expect("SEMICOLON")
            return node
        elif tok.type_name == "IDENTIFIER":
            if self._lookahead_is_assign():
                node = self.assign()
                self._expect("SEMICOLON")
                return node
            else:
                raise ParseError(f"Uso de identificador inesperado '{tok.lexeme}' en línea {tok.line}, col {tok.column}")
        elif tok.type_name == "IF":
            return self.if_stmt()
        elif tok.type_name == "WHILE":
            return self.while_stmt()
        elif tok.type_name == "RETURN":
            node = self.return_stmt()
            self._expect("SEMICOLON")
            return node
        elif tok.type_name == "LBRACE":
            return self.block()
        else:
            raise ParseError(f"Sentencia inválida que comienza con '{tok.lexeme}' en línea {tok.line}, col {tok.column}")

    def decl(self) -> Decl:
        type_tok = self._expect("TYPE")
        ident_tok = self._expect("IDENTIFIER")
        value = None
        if self._peek().type_name == "ASSIGN":
            self._advance()
            value = self.expr()
        return Decl(type_tok.lexeme, ident_tok.lexeme, value)

    def _lookahead_is_assign(self) -> bool:
        if self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].type_name == "ASSIGN":
            return True
        return False

    def assign(self) -> Assign:
        ident = self._expect("IDENTIFIER")
        self._expect("ASSIGN")
        value = self.expr()
        return Assign(ident.lexeme, value)

    def if_stmt(self) -> If:
        self._expect("IF")
        self._expect("LPAREN")
        cond = self.expr()
        self._expect("RPAREN")
        then_branch = self.stmt()
        else_branch = None
        if self._peek().type_name == "ELSE":
            self._advance()
            else_branch = self.stmt()
        return If(cond, then_branch, else_branch)

    def while_stmt(self) -> While:
        self._expect("WHILE")
        self._expect("LPAREN")
        cond = self.expr()
        self._expect("RPAREN")
        body = self.stmt()
        return While(cond, body)

    def return_stmt(self) -> Return:
        self._expect("RETURN")
        if self._peek().type_name not in ("SEMICOLON", "RBRACE", "DOLLAR"):
            val = self.expr()
            return Return(val)
        return Return(None)

    def block(self) -> Block:
        self._expect("LBRACE")
        stmts = self.stmt_list_collect()
        self._expect("RBRACE")
        return Block(stmts)

    # Expressions -> construyen nodos AST
    def expr(self):
        return self.equality()

    def equality(self):
        node = self.relational()
        while self._peek().type_name == "OP_IGUAL":
            op_tok = self._peek(); self._advance()
            right = self.relational()
            node = BinOp(op_tok.lexeme, node, right)
        return node

    def relational(self):
        node = self.sum_expr()
        while self._peek().type_name == "OP_REL":
            op_tok = self._peek(); self._advance()
            right = self.sum_expr()
            node = BinOp(op_tok.lexeme, node, right)
        return node

    def sum_expr(self):
        node = self.term()
        while self._peek().type_name == "OP_SUMA":
            op_tok = self._peek(); self._advance()
            right = self.term()
            node = BinOp(op_tok.lexeme, node, right)
        return node

    def term(self):
        node = self.factor()
        while self._peek().type_name == "OP_MUL":
            op_tok = self._peek(); self._advance()
            right = self.factor()
            node = BinOp(op_tok.lexeme, node, right)
        return node

    def factor(self):
        tok = self._peek()
        # unary + - !
        if tok.lexeme in ("+", "-", "!") and tok.type_name in ("OP_SUMA", "OP_NOT"):
            op = tok.lexeme
            self._advance()
            operand = self.factor()
            return UnaryOp(op, operand)
        if tok.type_name == "INT":
            self._advance()
            return Literal(int(tok.lexeme))
        if tok.type_name == "REAL":
            self._advance()
            return Literal(float(tok.lexeme))
        if tok.type_name == "STRING":
            self._advance()
            s = tok.lexeme[1:-1]  # strip quotes
            return Literal(s)
        if tok.type_name == "IDENTIFIER":
            self._advance()
            return Identifier(tok.lexeme)
        if tok.type_name == "LPAREN":
            self._advance()
            node = self.expr()
            self._expect("RPAREN")
            return node
        raise ParseError(f"Factor inesperado '{tok.lexeme}' en línea {tok.line}, col {tok.column}")

# -------------------------
# Utilities
# -------------------------
def analyze_text(text: str) -> Tuple[List[Token], Optional[Program], List[str]]:
    lexer = Lexer(text)
    try:
        tokens = lexer.tokenize()
    except LexerError as le:
        return [], None, [str(le)]
    parser = Parser(tokens)
    ast, errors = parser.parse_ast()
    return tokens, ast, errors

def print_ast(node, indent=0):
    prefix = ' ' * indent
    if isinstance(node, Program):
        print(f"{prefix}Program")
        for s in node.statements:
            print_ast(s, indent+2)
    elif isinstance(node, Decl):
        print(f"{prefix}Decl(type={node.type_name}, id={node.identifier})")
        if node.value:
            print_ast(node.value, indent+4)
    elif isinstance(node, Assign):
        print(f"{prefix}Assign(id={node.identifier})")
        print_ast(node.value, indent+4)
    elif isinstance(node, If):
        print(f"{prefix}If")
        print(f"{prefix}  Condition:")
        print_ast(node.condition, indent+4)
        print(f"{prefix}  Then:")
        print_ast(node.then_branch, indent+4)
        if node.else_branch:
            print(f"{prefix}  Else:")
            print_ast(node.else_branch, indent+4)
    elif isinstance(node, While):
        print(f"{prefix}While")
        print(f"{prefix}  Condition:")
        print_ast(node.condition, indent+4)
        print(f"{prefix}  Body:")
        print_ast(node.body, indent+4)
    elif isinstance(node, Return):
        print(f"{prefix}Return")
        if node.value:
            print_ast(node.value, indent+4)
    elif isinstance(node, Block):
        print(f"{prefix}Block")
        for s in node.statements:
            print_ast(s, indent+4)
    elif isinstance(node, BinOp):
        print(f"{prefix}BinOp(op={node.op})")
        print_ast(node.left, indent+4)
        print_ast(node.right, indent+4)
    elif isinstance(node, UnaryOp):
        print(f"{prefix}UnaryOp(op={node.op})")
        print_ast(node.operand, indent+4)
    elif isinstance(node, Literal):
        print(f"{prefix}Literal(value={node.value})")
    elif isinstance(node, Identifier):
        print(f"{prefix}Identifier(name={node.name})")
    else:
        print(f"{prefix}{node}")

# -------------------------
# Ejemplo ejecutable
# -------------------------
if __name__ == '__main__':
    example = """
    int x = 10;
    float y = 2.5;
    x = x + y * 3;
    if (x > 0) {
        return x;
    } else {
        x = x - 1;
    }
    """

    tokens, ast, errors = analyze_text(example)
    print("---- TOKENS ----")
    for t in tokens:
        print(t)
    print("\n---- AST ----")
    if ast:
        print_ast(ast)
    print("\n---- ERRORS ----")
    print(errors)