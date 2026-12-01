# tm_code.py
# Escritura de instrucciones para la máquina TM (equivalente a code.h / code.c del proyecto de referencia).
#
# cgen.py decide QUÉ emitir; este módulo se encarga de escribirlo: formato textual, numeración
# y ajuste de saltos. No ejecuta nada (eso lo hace tm.py).

PC = 7    # contador del programa
MP = 6    # referencia para los temporales (memoria alta, crece hacia abajo)
GP = 5    # referencia para las variables globales (memoria baja, crece hacia arriba)
AC = 0    # acumulador
AC1 = 1   # segundo acumulador


def formatear_numero(n):
    """Entero tal cual; decimal con punto (ej. 2.5)."""
    return repr(n) if isinstance(n, float) else str(n)


class Emisor:
    def __init__(self, trace_code=True):
        self.emit_loc = 0          # posición que se está escribiendo
        self.high_emit_loc = 0     # posición más alta alcanzada
        self.trace_code = trace_code
        self._ins = {}             # dirección -> (operación, operandos, comentario)
        self._cmt = []             # (dirección, texto) de los comentarios sueltos
        self._encabezado = []

    # ---- comentarios ----
    def emit_header(self, texto):
        self._encabezado.append(texto)

    def emit_comment(self, c):
        if self.trace_code:
            self._cmt.append((self.emit_loc, c))

    # ---- instrucciones ----
    def _registrar(self, op, operandos, c):
        self._ins[self.emit_loc] = (op, operandos, c if self.trace_code else "")
        self.emit_loc += 1
        if self.high_emit_loc < self.emit_loc:
            self.high_emit_loc = self.emit_loc

    def emit_RO(self, op, r, s, t, c=""):
        """Instrucción de tres registros:  op r,s,t   (ADD, SUB, MUL, DIV, IN, OUT, HALT)."""
        self._registrar(op, f"{r},{s},{t}", c)

    def emit_RM(self, op, r, d, s, c=""):
        """Instrucción con desplazamiento y registro base:  op r,d(s)   (LD, LDA, LDC, ST, saltos)."""
        self._registrar(op, f"{r},{formatear_numero(d)}({s})", c)

    # ---- saltos ----
    def emit_skip(self, how_many):
        """Reserva posiciones para completarlas después y devuelve la primera."""
        i = self.emit_loc
        self.emit_loc += how_many
        if self.high_emit_loc < self.emit_loc:
            self.high_emit_loc = self.emit_loc
        return i

    def emit_backup(self, loc):
        """Regresa a una posición reservada para escribir en ella."""
        if loc > self.high_emit_loc:
            raise ValueError("emit_backup: posición fuera de rango")
        self.emit_loc = loc

    def emit_restore(self):
        """Devuelve el punto de escritura al final del código."""
        self.emit_loc = self.high_emit_loc

    def emit_RM_Abs(self, op, r, a, c=""):
        """Instrucción RM con dirección absoluta a: calcula el desplazamiento relativo al contador del programa,
        a - (emit_loc + 1)."""
        self.emit_RM(op, r, a - (self.emit_loc + 1), PC, c)

    # ---- salida ----
    def texto(self):
        """Contenido del archivo .tm (instrucciones ordenadas por dirección)."""
        lineas = [f"* {h}" for h in self._encabezado]
        comentarios = {}
        for loc, c in self._cmt:
            comentarios.setdefault(loc, []).append(c)
        for loc in sorted(self._ins):
            for c in comentarios.pop(loc, []):
                lineas.append(f"* {c}")
            op, operandos, c = self._ins[loc]
            linea = f"{loc:3d}:  {op:>5}  {operandos}"
            if c:
                linea += f"\t{c}"
            lineas.append(linea)
        for loc in sorted(comentarios):          # comentarios después de la última instrucción
            for c in comentarios[loc]:
                lineas.append(f"* {c}")
        return "\n".join(lineas) + "\n"
