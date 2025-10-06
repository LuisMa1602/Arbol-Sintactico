# Mini Compilador - Análisis Léxico, Sintáctico y Árbol Sintáctico Abstracto (AST)

Este proyecto implementa las dos primeras fases de un compilador: el **análisis léxico y sintáctico**, además de la **construcción del Árbol Sintáctico Abstracto (AST)**.  
El código está completamente escrito en **Python**, y sirve como base para desarrollar un **compilador o intérprete educativo**.


## Características principales

- **Analizador léxico (Lexer)**:
  - Identifica identificadores, números enteros, reales, cadenas de texto y operadores.
  - Soporta comentarios de línea (`//`) y bloque (`/* ... */`).
  - Reporta errores léxicos claros con línea y columna.

- **Analizador sintáctico (Parser)**:
  - Implementa un **descenso recursivo** basado en una gramática simplificada tipo C.
  - Reconoce declaraciones, asignaciones, estructuras de control (`if`, `while`, `return`, `else`).
  - Construye un **Árbol Sintáctico Abstracto (AST)** a partir de las reglas gramaticales.

- **Árbol Sintáctico Abstracto (AST)**:
  - Representa la jerarquía lógica del código fuente.
  - Utiliza `@dataclass` para definir nodos limpios y legibles.
  - Incluye nodos como `Program`, `Decl`, `Assign`, `If`, `While`, `BinOp`, `Literal`, `Identifier`, etc.

## Estructura del proyecto
├── ast_nodes.py # Definición de los nodos del AST
├── compiler_frontend_ast.py # Analizador léxico y sintáctico con generación del AST
