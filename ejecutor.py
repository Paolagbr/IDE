import threading
import queue

class EjecutorAST:
    def __init__(self, symbol_table, on_output, on_request_input, on_finish):
        self.symbol_table = symbol_table
        self.on_output = on_output
        self.on_request_input = on_request_input
        self.on_finish = on_finish
        self.memory = {}
        self.input_queue = queue.Queue()
        self.running = False

    def start(self, ast_root):
        self.running = True
        self._init_memory()
        thread = threading.Thread(target=self._run, args=(ast_root,), daemon=True)
        thread.start()

    def stop(self):
        self.running = False
        self.input_queue.put("")

    def provide_input(self, text):
        self.input_queue.put(text)

    def _init_memory(self):
        # Inicializa variables declaradas en la tabla de símbolos
        symbols = getattr(self.symbol_table, 'symbols', {})
        for name, sym in symbols.items():
            var_type = getattr(sym, 'type', getattr(sym, 'tipo', 'int'))
            if var_type in ('float', 'real'):
                self.memory[name] = 0.0
            elif var_type in ('bool', 'boolean'):
                self.memory[name] = False
            else:
                self.memory[name] = 0

    def _run(self, ast_root):
        try:
            self._exec_node(ast_root)
            if self.running:
                self.on_finish(0, None)
        except Exception as e:
            if self.running:
                self.on_finish(1, str(e))

    def _get_children(self, node):
        if node is None:
            return []
        if isinstance(node, list):
            return node
        for attr in ('children', 'hijos', 'statements', 'sentencias', 'body'):
            val = getattr(node, attr, None)
            if isinstance(val, list):
                return val
        return []

    def _get_kind(self, node):
        for attr in ('kind', 'type', 'node_type', 'tipo', 'etiqueta', 'label'):
            val = getattr(node, attr, None)
            if val is not None:
                return str(val).lower()
        return type(node).__name__.lower()

    def _get_val(self, node):
        for attr in ('value', 'valor', 'name', 'nombre', 'lexeme', 'lexema', 'op', 'operador'):
            val = getattr(node, attr, None)
            if val is not None:
                return val
        return None

    def _exec_node(self, node):
        if not self.running or node is None:
            return

        if isinstance(node, list):
            for item in node:
                self._exec_node(item)
            return

        kind = self._get_kind(node)
        children = self._get_children(node)

        # Raíz o bloque
        if any(k in kind for k in ('program', 'programa', 'block', 'bloque', 'stmt_seq', 'lista')):
            for child in children:
                self._exec_node(child)

        # Declaraciones (ya inicializadas en memoria)
        elif any(k in kind for k in ('decl', 'declaracion', 'var')):
            return

        # Asignación
        elif any(k in kind for k in ('assign', 'asignacion', '=')) and kind not in ('==', '!=', '<=', '>='):
            var_name = getattr(node, 'name', None) or getattr(node, 'id', None) or self._get_val(node)
            expr_node = None
            if len(children) >= 2 and var_name in (None, '=', 'assign', 'asignacion'):
                var_name = self._get_val(children[0])
                expr_node = children[1]
            elif len(children) >= 1:
                expr_node = children[-1]

            if var_name is not None and expr_node is not None:
                val = self._eval_expr(expr_node)
                # Respetar tipo int vs float si está registrado
                if isinstance(self.memory.get(var_name), int) and not isinstance(self.memory.get(var_name), bool):
                    val = int(val)
                self.memory[var_name] = val

        # Entrada de datos (cin / read)
        elif any(k in kind for k in ('read', 'cin', 'input', 'leer')):
            var_name = getattr(node, 'name', None) or self._get_val(node)
            if (var_name is None or var_name in ('read', 'cin', 'leer')) and children:
                var_name = self._get_val(children[0])

            if var_name:
                self.on_request_input()
                raw = self.input_queue.get()
                if not self.running:
                    return
                raw = raw.strip()
                current = self.memory.get(var_name, 0)
                try:
                    if isinstance(current, bool):
                        self.memory[var_name] = raw.lower() in ('true', '1', 'verdadero')
                    elif isinstance(current, float) or '.' in raw:
                        self.memory[var_name] = float(raw)
                    else:
                        self.memory[var_name] = int(raw)
                except ValueError:
                    raise RuntimeError(f"Entrada inválida '{raw}' para la variable '{var_name}'")

        # Salida de datos (cout / write)
        elif any(k in kind for k in ('write', 'cout', 'print', 'escribir')):
            if children:
                parts = []
                for ch in children:
                    val = self._eval_expr(ch)
                    parts.append(str(val))
                self.on_output("".join(parts) + "\n")
            else:
                val = self._get_val(node)
                if val is not None:
                    self.on_output(str(val) + "\n")

        # Condicional IF
        elif kind in ('if', 'if_stmt', 'si'):
            cond = self._eval_expr(children[0])
            if cond:
                if len(children) > 1:
                    self._exec_node(children[1])
            else:
                if len(children) > 2:
                    self._exec_node(children[2])

        # Ciclo WHILE
        elif kind in ('while', 'while_stmt', 'mientras'):
            while self.running and self._eval_expr(children[0]):
                if len(children) > 1:
                    self._exec_node(children[1])

        # Ciclo REPEAT / DO-UNTIL / DO-WHILE
        elif any(k in kind for k in ('repeat', 'do', 'hacer')):
            while self.running:
                self._exec_node(children[0])
                if len(children) > 1:
                    cond = self._eval_expr(children[1])
                    # En Tiny 'repeat ... until cond' termina cuando cond es True
                    if 'repeat' in kind or 'until' in kind:
                        if cond:
                            break
                    else:
                        if not cond:
                            break

        else:
            for child in children:
                self._exec_node(child)

    def _eval_expr(self, node):
        if node is None:
            return 0
        if isinstance(node, (int, float, bool, str)):
            return node

        kind = self._get_kind(node)
        val = self._get_val(node)
        children = self._get_children(node)

        # Literales numéricos / booleanos / cadenas
        if any(k in kind for k in ('num', 'const', 'literal', 'entero', 'flotante', 'real')):
            if isinstance(val, (int, float, bool)):
                return val
            s = str(val)
            return float(s) if '.' in s else int(s)

        if 'bool' in kind:
            if isinstance(val, bool):
                return val
            return str(val).lower() in ('true', '1', 'verdadero')

        if any(k in kind for k in ('str', 'cadena', 'text')):
            return str(val).strip('"').strip("'")

        # Identificador (variable)
        if any(k in kind for k in ('id', 'ident', 'var')) and not children:
            if val in self.memory:
                return self.memory[val]
            raise RuntimeError(f"Variable '{val}' no definida en tiempo de ejecución.")

        # Operadores binarios o unarios
        op = getattr(node, 'op', None) or str(val)
        if len(children) == 1:
            a = self._eval_expr(children[0])
            if op in ('-', 'neg'):
                return -a
            if op in ('!', 'not'):
                return not bool(a)
            return a

        if len(children) >= 2:
            a = self._eval_expr(children[0])
            b = self._eval_expr(children[1])
            if op == '+': return a + b
            if op == '-': return a - b
            if op == '*': return a * b
            if op == '/':
                if b == 0:
                    raise RuntimeError("División entre cero.")
                return a / b if isinstance(a, float) or isinstance(b, float) else a // b
            if op == '%': return a % b
            if op == '<': return a < b
            if op == '<=': return a <= b
            if op == '>': return a > b
            if op == '>=': return a >= b
            if op in ('==', '='): return a == b
            if op in ('!=', '<>'): return a != b
            if op in ('&&', 'and'): return bool(a) and bool(b)
            if op in ('||', 'or'): return bool(a) or bool(b)

        return val