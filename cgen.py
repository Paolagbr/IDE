# cgen.py
# Generador de código para la máquina TM (equivalente a cgen.c / cgen.h del proyecto de referencia).
#
# Recorre el árbol sintáctico ANOTADO (el que deja el análisis semántico) y para cada nodo emite las
# instrucciones TM correspondientes mediante las funciones de tm_code.py.
#   - Para variables consulta la tabla de símbolos (lookup(...).tm_loc  ==  st_lookup de la referencia).
#   - Las expresiones dejan su resultado en el acumulador ac (registro 0); el operando izquierdo se guarda
#     temporalmente en memoria (referida a mp) y se recupera en ac1 (registro 1).
#
# Construcciones de TINY que se adaptaron o se agregaron para este lenguaje:
#   + - * /  y  < ==  (como en la referencia)  +  % ^ <= > >= != && || !  ++ --
#   if/else, while, do...until y do...while(cond)   (TINY solo tiene if y repeat)
#   tipos int / float / bool  (bool = 0/1; las conversiones int -> float se hacen con coerciones explícitas)
import re
from tm_code import Emisor, PC, MP, GP, AC, AC1


class ErrorGeneracion(Exception):
    """Construcción que el generador no soporta (se informa al usuario; no se presenta como implementada)."""


ARITMETICOS = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV'}
RELACIONALES = {'<': 'JLT', '<=': 'JLE', '>': 'JGT', '>=': 'JGE', '==': 'JEQ', '!=': 'JNE'}
SECUENCIAS = ("Raiz_Programa", "Cuerpo_Instrucciones", "Rama_True_Then", "Rama_False_Else",
              "Cuerpo_Ciclo", "Bloque_Repetir")


def _valor_etiqueta(etiqueta):
    """'Literal: 10' -> '10'   |   'Op_Aritmetico: +' -> '+'"""
    return etiqueta.split(":", 1)[1].strip() if ":" in etiqueta else etiqueta


class GeneradorTM:
    def __init__(self, raiz, tabla, nombre_fuente="programa"):
        self.raiz = raiz
        self.tabla = tabla
        self.nombre_fuente = nombre_fuente
        self.e = Emisor(trace_code=True)
        self.tmp_offset = 0        # siguiente temporal (referido a mp, decrece)

    # ------------------------------------------------------------------
    def generar(self):
        """Devuelve el texto del archivo .tm."""
        e = self.e
        e.emit_header(f"Compilación a código TM  |  programa fuente: {self.nombre_fuente}")
        e.emit_header("Registros: pc=7  mp=6 (temporales)  gp=5 (variables)  ac=0  ac1=1")
        for sym in self.tabla.get_all_symbols():
            e.emit_header(f"variable {sym.name} : {sym.data_type}  ->  {sym.tm_loc}(gp)")
        e.emit_comment("Prelude estándar:")
        e.emit_RM("LD", MP, 0, AC, "cargar maxaddress desde la ubicación 0")
        e.emit_RM("ST", AC, 0, AC, "limpiar la ubicación 0")
        e.emit_comment("Fin del prelude estándar.")
        self.gen(self.raiz)
        e.emit_comment("Fin de la ejecución.")
        e.emit_RO("HALT", 0, 0, 0)
        return e.texto()

    # ------------------------------------------------------------------
    # utilidades
    def _loc(self, nombre):
        sym = self.tabla.lookup(nombre)
        if sym is None:
            raise ErrorGeneracion(f"El identificador '{nombre}' no está en la tabla de símbolos.")
        return sym.tm_loc

    def _tipo(self, nodo):
        return getattr(nodo, 'data_type', None)

    @staticmethod
    def _nombre_en_etiqueta(etiqueta):
        m = re.search(r"id:\s*(\w+)", etiqueta)
        return m.group(1) if m else None

    def _a_float(self, motivo):
        """Coerción int -> float: se suma 0.0 (int + float = float)."""
        self.e.emit_RM("LDC", AC1, 0.0, 0, f"coerción: constante 0.0 ({motivo})")
        self.e.emit_RO("ADD", AC, AC, AC1, "coerción int -> float")

    def _normalizar_bool(self, reg, motivo):
        """Deja en el registro 0 si valía 0 y 1 en cualquier otro caso."""
        self.e.emit_RM("JEQ", reg, 1, PC, f"{motivo}: si es 0 se queda en 0")
        self.e.emit_RM("LDC", reg, 1, 0, f"{motivo}: distinto de 0 -> 1")

    # ------------------------------------------------------------------
    # sentencias
    def gen(self, n):
        t = str(n.tipo)
        if t in SECUENCIAS:
            for h in n.children:
                self.gen(h)
        elif t.startswith("Decl_Variable"):
            pass                                  # la memoria se reserva en la tabla de símbolos; no emite código
        elif t.startswith("Nodo_Asignar"):
            self._asignacion(n)
        elif t.startswith("Nodo_Modificar"):
            self._incremento(n)
        elif t.startswith("Stream_Entrada"):
            self._lectura(n)
        elif t.startswith("Stream_Salida"):
            self._escritura(n)
        elif t == "Sentencia_Control_IF":
            self._if(n)
        elif t == "Sentencia_Bucle_WHILE":
            self._while(n)
        elif t == "Sentencia_Bucle_DO_WHILE":
            self._do(n)
        elif t.startswith(("Op_", "Literal", "Id_Token")):
            self.gen_exp(n)                       # expresión suelta como sentencia: se evalúa y se descarta
        else:
            raise ErrorGeneracion(f"Nodo no soportado por el generador de código TM: {t}")

    def _asignacion(self, n):
        nombre = self._nombre_en_etiqueta(str(n.tipo))
        loc = self._loc(nombre)
        self.e.emit_comment(f"-> asignación a {nombre}")
        if not n.children:
            raise ErrorGeneracion(f"La asignación a '{nombre}' no tiene expresión.")
        expr = n.children[0]
        self.gen_exp(expr)
        if self.tabla.lookup(nombre).data_type == 'float' and self._tipo(expr) == 'int':
            self._a_float(f"se guarda en {nombre}, que es float")
        self.e.emit_RM("ST", AC, loc, GP, f"asignar: guardar el valor en {nombre}")
        self.e.emit_comment(f"<- asignación a {nombre}")

    def _incremento(self, n):
        nombre = self._nombre_en_etiqueta(str(n.tipo))
        loc = self._loc(nombre)
        texto = " ".join(f"{h.tipo} {h.valor or ''}" for h in n.children)
        op = "ADD" if "++" in texto else "SUB"
        self.e.emit_comment(f"-> {nombre}{'++' if op == 'ADD' else '--'}")
        self.e.emit_RM("LD", AC, loc, GP, f"cargar {nombre}")
        self.e.emit_RM("LDC", AC1, 1, 0, "constante 1")
        self.e.emit_RO(op, AC, AC, AC1, "sumar 1" if op == "ADD" else "restar 1")
        self.e.emit_RM("ST", AC, loc, GP, f"guardar {nombre}")
        self.e.emit_comment(f"<- {nombre}{'++' if op == 'ADD' else '--'}")

    def _lectura(self, n):
        for h in n.children:
            if ":" not in str(h.tipo):
                continue
            nombre = _valor_etiqueta(str(h.tipo))
            sym = self.tabla.lookup(nombre)
            if sym is None:
                raise ErrorGeneracion(f"El identificador '{nombre}' no está en la tabla de símbolos.")
            self.e.emit_comment(f"-> lectura de {nombre}")
            self.e.emit_RO("IN", AC, 0, 0, f"leer {nombre} ({sym.data_type})")
            if sym.data_type == 'float':
                self._a_float(f"lo leído se guarda en {nombre}, que es float")
            elif sym.data_type == 'bool':
                self._normalizar_bool(AC, "bool")
            self.e.emit_RM("ST", AC, sym.tm_loc, GP, f"leer: guardar el valor en {nombre}")
            self.e.emit_comment(f"<- lectura de {nombre}")

    def _escritura(self, n):
        self.e.emit_comment("-> escritura")
        for imp in n.children:
            for h in imp.children:
                if str(h.tipo).startswith("Cadena"):
                    raise ErrorGeneracion("Las cadenas de texto en cout no están soportadas por el generador TM.")
                self.gen_exp(h)
                self.e.emit_RO("OUT", AC, 0, 0, "escribir ac")
        self.e.emit_comment("<- escritura")

    def _hijo(self, n, tipo):
        return next((h for h in n.children if str(h.tipo) == tipo), None)

    def _condicion(self, nodo_cond):
        """Evalúa la condición dejando su valor en ac."""
        if nodo_cond is None or not nodo_cond.children:
            raise ErrorGeneracion("Falta la condición de la sentencia de control.")
        self.gen_exp(nodo_cond.children[0])

    def _if(self, n):
        e = self.e
        e.emit_comment("-> if")
        self._condicion(self._hijo(n, "Eval_Condicion"))
        saltar_else = e.emit_skip(1)
        e.emit_comment("if: el salto a else se completa después")
        rama_then = self._hijo(n, "Rama_True_Then")
        if rama_then is not None:
            self.gen(rama_then)
        rama_else = self._hijo(n, "Rama_False_Else")
        if rama_else is not None:
            saltar_fin = e.emit_skip(1)
            e.emit_comment("if: el salto al final se completa después")
            destino_else = e.emit_skip(0)
            e.emit_backup(saltar_else)
            e.emit_RM_Abs("JEQ", AC, destino_else, "if: si es falso, saltar a else")
            e.emit_restore()
            self.gen(rama_else)
            destino_fin = e.emit_skip(0)
            e.emit_backup(saltar_fin)
            e.emit_RM_Abs("LDA", PC, destino_fin, "if: saltar al final")
            e.emit_restore()
        else:
            destino_fin = e.emit_skip(0)
            e.emit_backup(saltar_else)
            e.emit_RM_Abs("JEQ", AC, destino_fin, "if: si es falso, saltar al final")
            e.emit_restore()
        e.emit_comment("<- if")

    def _while(self, n):
        e = self.e
        e.emit_comment("-> while")
        inicio = e.emit_skip(0)
        self._condicion(self._hijo(n, "Condicion_Ciclo"))
        salir = e.emit_skip(1)
        e.emit_comment("while: el salto de salida se completa después")
        cuerpo = self._hijo(n, "Cuerpo_Ciclo")
        if cuerpo is not None:
            self.gen(cuerpo)
        e.emit_RM_Abs("LDA", PC, inicio, "while: volver a evaluar la condición")
        destino = e.emit_skip(0)
        e.emit_backup(salir)
        e.emit_RM_Abs("JEQ", AC, destino, "while: si es falso, salir del ciclo")
        e.emit_restore()
        e.emit_comment("<- while")

    def _do(self, n):
        e = self.e
        until = (getattr(n, 'forma', None) != "while")      # por defecto: do ... until
        e.emit_comment("-> do-until" if until else "-> do-while")
        inicio = e.emit_skip(0)
        cuerpo = self._hijo(n, "Bloque_Repetir")
        if cuerpo is not None:
            self.gen(cuerpo)
        self._condicion(self._hijo(n, "Condicion_Termino"))
        if until:
            e.emit_RM_Abs("JEQ", AC, inicio, "until: si la condición es falsa, repetir el cuerpo")
        else:
            e.emit_RM_Abs("JNE", AC, inicio, "while: si la condición es verdadera, repetir el cuerpo")
        e.emit_comment("<- do-until" if until else "<- do-while")

    # ------------------------------------------------------------------
    # expresiones: dejan su valor en ac
    def gen_exp(self, n):
        t = str(n.tipo)
        e = self.e
        if t.startswith("Literal"):
            txt = _valor_etiqueta(t)
            if txt == 'true':
                e.emit_RM("LDC", AC, 1, 0, "cargar constante true (1)")
            elif txt == 'false':
                e.emit_RM("LDC", AC, 0, 0, "cargar constante false (0)")
            elif '.' in txt:
                e.emit_RM("LDC", AC, float(txt), 0, f"cargar constante {txt}")
            else:
                e.emit_RM("LDC", AC, int(txt), 0, f"cargar constante {txt}")
        elif t.startswith("Id_Token"):
            nombre = _valor_etiqueta(t)
            e.emit_RM("LD", AC, self._loc(nombre), GP, f"cargar valor de {nombre}")
        elif t.startswith("Op_Logico") and _valor_etiqueta(t) == '!':
            e.emit_comment("-> op !")
            self.gen_exp(n.children[0])
            e.emit_RM("JEQ", AC, 2, PC, "!: si es 0, el resultado es verdadero")
            e.emit_RM("LDC", AC, 0, 0, "caso falso")
            e.emit_RM("LDA", PC, 1, PC, "salto incondicional")
            e.emit_RM("LDC", AC, 1, 0, "caso verdadero")
            e.emit_comment("<- op !")
        elif t.startswith(("Op_Aritmetico", "Op_Multiplicativo", "Op_Potencia", "Op_Relacional", "Op_Logico")):
            self._binaria(n, _valor_etiqueta(t))
        else:
            raise ErrorGeneracion(f"Expresión no soportada por el generador de código TM: {t}")

    def _binaria(self, n, op):
            e = self.e
            # 1. Primero verificamos si es menos unario (ej. -5, -x)
            if op == '-' and len(n.children) == 1:
                e.emit_comment("-> op - (unario)")
                self.gen_exp(n.children[0])
                cero = 0.0 if self._tipo(n.children[0]) == 'float' else 0
                e.emit_RM("LDC", AC1, cero, 0, "cargar 0 en ac1")
                e.emit_RO("SUB", AC, AC1, AC, "negación unaria: 0 - ac")
                e.emit_comment("<- op - (unario)")
                return

            # 2. Después exigimos dos operandos para los operadores binarios
            if len(n.children) != 2:
                raise ErrorGeneracion(f"El operador '{op}' necesita dos operandos.")

            izq, der = n.children
            e.emit_comment(f"-> op {op}")
            self.gen_exp(izq)
            e.emit_RM("ST", AC, self.tmp_offset, MP, "op: guardar el operando izquierdo")
            self.tmp_offset -= 1
            self.gen_exp(der)
            self.tmp_offset += 1
            e.emit_RM("LD", AC1, self.tmp_offset, MP, "op: recuperar el operando izquierdo en ac1")

            if op in ARITMETICOS:
                e.emit_RO(ARITMETICOS[op], AC, AC1, AC, f"op {op}")
            elif op == '%':
                if 'float' in (self._tipo(izq), self._tipo(der)):
                    raise ErrorGeneracion("El operador % con operandos float no está soportado por el generador TM "
                                        "(la TM no tiene residuo; solo se genera para enteros).")
                e.emit_RO("DIV", 2, AC1, AC, "%: cociente entero (ac1 / ac)")
                e.emit_RO("MUL", 2, 2, AC, "%: cociente * divisor")
                e.emit_RO("SUB", AC, AC1, 2, "%: residuo = dividendo - cociente * divisor")
            elif op == '^':
                if self._tipo(der) != 'int':
                    raise ErrorGeneracion("El operador ^ solo está soportado con exponente entero.")
                e.emit_RM("LDC", 2, 1, 0, "^: resultado = 1")
                e.emit_RM("LDC", 3, 1, 0, "^: constante 1")
                inicio = e.emit_skip(0)
                salir = e.emit_skip(1)
                e.emit_RO("MUL", 2, 2, AC1, "^: resultado = resultado * base")
                e.emit_RO("SUB", AC, AC, 3, "^: exponente = exponente - 1")
                e.emit_RM_Abs("LDA", PC, inicio, "^: repetir")
                destino = e.emit_skip(0)
                e.emit_backup(salir)
                e.emit_RM_Abs("JLE", AC, destino, "^: salir cuando el exponente llegue a 0")
                e.emit_restore()
                e.emit_RM("LDA", AC, 0, 2, "^: ac = resultado")
            elif op in RELACIONALES:
                e.emit_RO("SUB", AC, AC1, AC, f"op {op}: izquierdo - derecho")
                e.emit_RM(RELACIONALES[op], AC, 2, PC, "salto si es verdadero")
                e.emit_RM("LDC", AC, 0, 0, "caso falso")
                e.emit_RM("LDA", PC, 1, PC, "salto incondicional")
                e.emit_RM("LDC", AC, 1, 0, "caso verdadero")
            elif op == '&&':
                self._normalizar_bool(AC1, "&&: operando izquierdo")
                self._normalizar_bool(AC, "&&: operando derecho")
                e.emit_RO("MUL", AC, AC1, AC, "&&: 1 solo si ambos son 1")
            elif op == '||':
                self._normalizar_bool(AC1, "||: operando izquierdo")
                self._normalizar_bool(AC, "||: operando derecho")
                e.emit_RO("ADD", AC, AC1, AC, "||: suma de ambos")
                self._normalizar_bool(AC, "||: resultado")
            else:
                raise ErrorGeneracion(f"Operador no soportado por el generador de código TM: {op}")
            e.emit_comment(f"<- op {op}")
