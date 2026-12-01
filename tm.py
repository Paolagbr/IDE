# tm.py
# Simulador de la máquina TM (Tiny Machine). Equivale a tm.c del proyecto de referencia.
#
# Recibe el TEXTO DEL ARCHIVO .tm generado por cgen.py (no el programa fuente ni el .ci), lo carga en la
# memoria de instrucciones y lo ejecuta. Solo carga y ejecuta: no hace análisis semántico ni genera código.
#
# Máquina: 8 registros (pc = registro 7), memoria de instrucciones y de datos de 1024 celdas.
#   RO (tres registros):          HALT  IN  OUT  ADD  SUB  MUL  DIV
#   RM (desplazamiento + base):   LD  LDA  LDC  ST  JLT  JLE  JGE  JGT  JEQ  JNE
# Diferencia respecto de la TM original: como el lenguaje tiene float, las celdas y los registros guardan
# números (enteros o decimales) en lugar de solo enteros; LDC acepta una constante decimal y DIV divide como
# entero cuando ambos operandos son enteros y como decimal en los demás casos.
import re

IADDR_SIZE = 1024
DADDR_SIZE = 1024
NO_REGS = 8
PC_REG = 7

OPS_RO = {"HALT", "IN", "OUT", "ADD", "SUB", "MUL", "DIV"}
OPS_RM = {"LD", "LDA", "LDC", "ST", "JLT", "JLE", "JGE", "JGT", "JEQ", "JNE"}

_RE_LINEA = re.compile(r"^\s*(\d+):\s+([A-Z]+)\s+(.*)$")
_RE_RO = re.compile(r"^\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*(.*)$")
_RE_RM = re.compile(r"^\s*(-?\d+)\s*,\s*(-?\d+(?:\.\d+)?)\s*\(\s*(-?\d+)\s*\)\s*(.*)$")
_RE_LEER = re.compile(r"leer\s+(\w+)\s*\((\w+)\)")


class ErrorTM(Exception):
    """Error al cargar o ejecutar un programa TM."""


class EjecucionCancelada(ErrorTM):
    """El usuario canceló una entrada solicitada por IN."""


def separar_linea(linea):
    """Descompone una línea del .tm en dirección, instrucción, operandos y comentario (None si es comentario)."""
    m = _RE_LINEA.match(linea)
    if not m:
        return None
    resto = m.group(3)
    mm = _RE_RO.match(resto) if m.group(2) in OPS_RO else _RE_RM.match(resto)
    if not mm:
        return None
    n_ops = len(mm.groups()) - 1
    operandos = resto[:len(resto) - len(mm.group(n_ops + 1))].strip()
    return {'dir': int(m.group(1)), 'op': m.group(2), 'operandos': operandos,
            'comentario': mm.group(n_ops + 1).strip()}


def formatear_valor(v):
    """Texto de un valor para mostrarlo (OUT)."""
    if isinstance(v, float):
        return repr(round(v, 10))
    return str(v)


def convertir_entrada(texto, tipo):
    """Convierte lo que escribió el usuario al tipo pedido por IN. Lanza ValueError si no es válido."""
    texto = str(texto).strip()
    if tipo == 'int':
        return int(texto)
    if tipo == 'float':
        return float(texto)
    if tipo == 'bool':
        bajo = texto.lower()
        if bajo in ('true', '1'):
            return 1
        if bajo in ('false', '0'):
            return 0
        raise ValueError(texto)
    try:                                   # tipo desconocido: entero si se puede, si no decimal
        return int(texto)
    except ValueError:
        return float(texto)


class Resultado:
    def __init__(self, pasos, regs, dmem):
        self.pasos, self.regs, self.dmem = pasos, regs, dmem


class Simulador:
    def __init__(self, texto_tm):
        self.imem = {}          # dirección -> (op, a, b, c, comentario)
        self._cargar(texto_tm)

    @property
    def num_instrucciones(self):
        return len(self.imem)

    def _cargar(self, texto):
        for n, linea in enumerate(texto.splitlines(), 1):
            if not linea.strip() or linea.lstrip().startswith("*"):
                continue
            m = _RE_LINEA.match(linea)
            if not m:
                raise ErrorTM(f"Línea {n} del .tm con formato inválido: {linea.strip()!r}")
            loc, op, resto = int(m.group(1)), m.group(2), m.group(3)
            if loc < 0 or loc >= IADDR_SIZE:
                raise ErrorTM(f"Línea {n}: la dirección {loc} está fuera de la memoria de instrucciones.")
            if op in OPS_RO:
                mm = _RE_RO.match(resto)
                if not mm:
                    raise ErrorTM(f"Línea {n}: operandos inválidos para {op}: {resto.strip()!r}")
                r, s, t = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
                self.imem[loc] = (op, r, s, t, mm.group(4).strip())
            elif op in OPS_RM:
                mm = _RE_RM.match(resto)
                if not mm:
                    raise ErrorTM(f"Línea {n}: operandos inválidos para {op}: {resto.strip()!r}")
                d = float(mm.group(2)) if '.' in mm.group(2) else int(mm.group(2))
                if isinstance(d, float) and op != "LDC":
                    raise ErrorTM(f"Línea {n}: solo LDC admite una constante decimal.")
                self.imem[loc] = (op, int(mm.group(1)), d, int(mm.group(3)), mm.group(4).strip())
            else:
                raise ErrorTM(f"Línea {n}: instrucción desconocida: {op}")
            for registro in [int(x) for x in re.findall(r"\(\s*(\d+)\s*\)", resto)]:
                if registro >= NO_REGS:
                    raise ErrorTM(f"Línea {n}: registro inválido {registro}.")

    # ------------------------------------------------------------------
    def ejecutar(self, leer, escribir, max_pasos=1_000_000_000, tick=None):
        """Ejecuta hasta HALT.
        leer(nombre, tipo) -> valor numérico   (lo invoca la instrucción IN)
        escribir(valor)                        (lo invoca la instrucción OUT)
        tick()                                 (opcional: se llama cada cierto número de pasos)"""
        regs = [0] * NO_REGS
        dmem = [0] * DADDR_SIZE
        dmem[0] = DADDR_SIZE - 1               # maxaddress (lo carga el prelude en mp)
        pasos = 0

        def direccion(d, s):
            a = d + regs[s]
            if isinstance(a, float) or a < 0 or a >= DADDR_SIZE:
                raise ErrorTM(f"Dirección de datos fuera de rango: {a} (pc={regs[PC_REG] - 1})")
            return a

        while True:
            pc = regs[PC_REG]
            if pc not in self.imem:
                raise ErrorTM(f"Dirección de instrucción inválida: {pc}")
            op, a, b, c, comentario = self.imem[pc]
            regs[PC_REG] = pc + 1
            pasos += 1
            if pasos > max_pasos:
                raise ErrorTM("Se superó el límite de instrucciones (posible ciclo infinito).")
            if tick and pasos % 50_000 == 0:
                tick()

            if op == "HALT":
                return Resultado(pasos, regs, dmem)
            elif op == "IN":
                m = _RE_LEER.search(comentario)
                nombre, tipo = (m.group(1), m.group(2)) if m else ("", "")
                regs[a] = leer(nombre, tipo)
            elif op == "OUT":
                escribir(regs[a])
            elif op == "ADD":
                regs[a] = regs[b] + regs[c]
            elif op == "SUB":
                regs[a] = regs[b] - regs[c]
            elif op == "MUL":
                regs[a] = regs[b] * regs[c]
            elif op == "DIV":
                if regs[c] == 0:
                    raise ErrorTM(f"División entre cero (pc={pc}).")
                if isinstance(regs[b], int) and isinstance(regs[c], int):
                    q = abs(regs[b]) // abs(regs[c])                 # entera, truncando hacia cero
                    regs[a] = q if (regs[b] >= 0) == (regs[c] > 0) else -q
                else:
                    regs[a] = regs[b] / regs[c]
            elif op == "LD":
                regs[a] = dmem[direccion(b, c)]
            elif op == "LDA":
                regs[a] = b + regs[c]
            elif op == "LDC":
                regs[a] = b
            elif op == "ST":
                dmem[direccion(b, c)] = regs[a]
            else:                                                     # saltos condicionales
                v = regs[a]
                condicion = {"JLT": v < 0, "JLE": v <= 0, "JGE": v >= 0,
                             "JGT": v > 0, "JEQ": v == 0, "JNE": v != 0}[op]
                if condicion:
                    regs[PC_REG] = b + regs[c]
