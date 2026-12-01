# intermedio.py
# Código intermedio de TRES DIRECCIONES (.ci). Equivale a intermedio.c / intermedio.h de la referencia.
#
import re


class GeneradorCI:
    def __init__(self):
        self.n_temp = 0
        self.n_etiq = 0

    def newtemp(self):
        self.n_temp += 1
        return f"t{self.n_temp}"

    def newlabel(self):
        self.n_etiq += 1
        return f"L{self.n_etiq}"

    @staticmethod
    def _valor(etiqueta):
        return etiqueta.split(":", 1)[1].strip() if ":" in etiqueta else etiqueta

    @staticmethod
    def _nombre_id(etiqueta):
        m = re.search(r"id:\s*(\w+)", etiqueta)
        return m.group(1) if m else None

    # ------------------------------------------------------------------
    def generar(self, raiz, nombre_fuente="programa"):
        self.n_temp = 0
        self.n_etiq = 0
        lineas = [f"// Código intermedio de tres direcciones  |  programa fuente: {nombre_fuente}"]
        lineas += self.stmt(raiz)
        return self.formatear(lineas) + "\n"

    # ---- expresiones: devuelven (name, tacode) ----
    def exp(self, n):
        t = str(n.tipo)
        if t.startswith(("Literal", "Id_Token")):
            return self._valor(t), []                               # E.name = lexema ; E.tacode = vacío
        if t.startswith("Op_Logico") and self._valor(t) == '!':
            n1, c1 = self.exp(n.children[0])
            name = self.newtemp()
            return name, c1 + [f"{name} = ! {n1}"]
        if t.startswith("Op_"):
            op = self._valor(t)
            # Menos unario (ej. -5, -x)
            if op == "-" and len(n.children) == 1:
                n1, c1 = self.exp(n.children[0])
                name = self.newtemp()
                return name, c1 + [f"{name} = 0 - {n1}"]
            # Operadores binarios
            n1, c1 = self.exp(n.children[0])
            n2, c2 = self.exp(n.children[1])
            name = self.newtemp()                                   # E.name = newtemp()
            return name, c1 + c2 + [f"{name} = {n1} {op} {n2}"]     # E.tacode = E1.tacode || E2.tacode || gen(...)
        raise ValueError(f"Expresión sin traducción a tres direcciones: {t}")
    # ---- sentencias: devuelven tacode ----
    def stmt(self, n):
        t = str(n.tipo)
        if t in ("Raiz_Programa", "Cuerpo_Instrucciones", "Rama_True_Then", "Rama_False_Else",
                 "Cuerpo_Ciclo", "Bloque_Repetir"):
            codigo = []
            for h in n.children:
                codigo += self.stmt(h)
            return codigo
        if t.startswith("Decl_Variable"):
            return []
        if t.startswith("Nodo_Asignar"):
            destino = self._nombre_id(t)
            name, codigo = self.exp(n.children[0])
            if getattr(n, 'data_type', None) == 'float' and getattr(n.children[0], 'data_type', None) == 'int':
                name = f"(float) {name}"
            return codigo + [f"{destino} = {name}"]
        if t.startswith("Nodo_Modificar"):
            destino = self._nombre_id(t)
            texto = " ".join(f"{h.tipo} {h.valor or ''}" for h in n.children)
            return [f"{destino} = {destino} {'+' if '++' in texto else '-'} 1"]
        if t.startswith("Stream_Entrada"):
            return [f"read {self._valor(str(h.tipo))}" for h in n.children if ":" in str(h.tipo)]
        if t.startswith("Stream_Salida"):
            codigo = []
            for imp in n.children:
                for h in imp.children:
                    name, c = self.exp(h)
                    codigo += c + [f"write {name}"]
            return codigo
        if t == "Sentencia_Control_IF":
            return self._if(n)
        if t == "Sentencia_Bucle_WHILE":
            return self._while(n)
        if t == "Sentencia_Bucle_DO_WHILE":
            return self._do(n)
        if t.startswith(("Op_", "Literal", "Id_Token")):
            return self.exp(n)[1]
        raise ValueError(f"Sentencia sin traducción a tres direcciones: {t}")

    def _hijo(self, n, tipo):
        return next((h for h in n.children if str(h.tipo) == tipo), None)

    def _if(self, n):
        name, codigo = self.exp(self._hijo(n, "Eval_Condicion").children[0])
        rama_then, rama_else = self._hijo(n, "Rama_True_Then"), self._hijo(n, "Rama_False_Else")
        l_else = self.newlabel()
        codigo = codigo + [f"if_false {name} goto {l_else}"]
        if rama_then is not None:
            codigo += self.stmt(rama_then)
        if rama_else is not None:
            l_fin = self.newlabel()
            codigo += [f"goto {l_fin}", f"{l_else}:"] + self.stmt(rama_else) + [f"{l_fin}:"]
        else:
            codigo += [f"{l_else}:"]
        return codigo

    def _while(self, n):
        l_ini, l_fin = self.newlabel(), self.newlabel()
        name, cond = self.exp(self._hijo(n, "Condicion_Ciclo").children[0])
        cuerpo = self._hijo(n, "Cuerpo_Ciclo")
        return ([f"{l_ini}:"] + cond + [f"if_false {name} goto {l_fin}"]
                + (self.stmt(cuerpo) if cuerpo is not None else [])
                + [f"goto {l_ini}", f"{l_fin}:"])

    def _do(self, n):
        l_ini = self.newlabel()
        cuerpo = self._hijo(n, "Bloque_Repetir")
        codigo_cuerpo = self.stmt(cuerpo) if cuerpo is not None else []     # primero el cuerpo: temporales en orden
        name, cond = self.exp(self._hijo(n, "Condicion_Termino").children[0])
        salto = "if_true" if getattr(n, 'forma', None) == "while" else "if_false"
        return [f"{l_ini}:"] + codigo_cuerpo + cond + [f"{salto} {name} goto {l_ini}"]

    # ---- presentación ----
    @staticmethod
    def formatear(lineas):
        """Etiquetas pegadas al margen; instrucciones con sangría."""
        return "\n".join(l if (l.endswith(':') or l.startswith('//')) else f"    {l}" for l in lineas)
