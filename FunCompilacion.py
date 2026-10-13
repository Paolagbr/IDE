import os
import re
import tema
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox

# Módulos de tu compilador
from scanner import Scanner
from parser_sintactico import AnalizadorSintactico
from semantico import SemanticAnalyzer, formatear_valor
from ast_node import completar_posiciones

CARPETA = os.path.dirname(os.path.abspath(__file__))


def ejecutar_fase(fase, archivo):
    """archivo = ruta del archivo YA guardado de la pestaña activa."""
    if not archivo:
        messagebox.showwarning(
            "Aviso",
            "Debes guardar el archivo antes de compilar"
        )
        return

    try:
        resultado = subprocess.run(
            [sys.executable, os.path.join(CARPETA, "compilador.py"), fase, archivo],
            capture_output=True,
            text=True,
            cwd=CARPETA
        )

        salida = resultado.stdout.strip() or resultado.stderr.strip() or "(sin salida)"
        messagebox.showinfo("Salida del compilador", salida)

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ---- funciones llamadas por botones ----


# ---------------------------------------------------------------
# Marcas de error en el editor (subrayado rojo, como en Visual Studio)
# ---------------------------------------------------------------
def marcar_errores(editor, errores):
    """errores: lista de (fila, columna, largo). largo=None -> se calcula con la palabra bajo la marca.
    Pasa una lista vacía para limpiar las marcas."""
    P = tema.paleta()
    try:
        editor.tag_config("err_marca", underline=True, underlinefg=P["error"], background=P["error_fondo"])
    except tk.TclError:
        editor.tag_config("err_marca", underline=True, foreground=P["error"], background=P["error_fondo"])
    editor.tag_remove("err_marca", "1.0", "end")

    for fila, col, largo in errores:
        try:
            fila, col = int(fila), int(col)
        except (TypeError, ValueError):
            continue                      # p. ej. errores al final del archivo ("EOF")
        ini = f"{fila}.{col - 1}"
        if not largo:
            resto = editor.get(ini, f"{fila}.end")
            m = re.match(r"\w+|\S", resto)
            largo = len(m.group(0)) if m else 1
        editor.tag_add("err_marca", ini, f"{fila}.{col - 1 + largo}")
    editor.tag_raise("err_marca")


def _categoria(nodo):
    """Clasifica el nodo para pintarlo de un color según su papel en el árbol."""
    t = str(nodo.tipo)
    if (getattr(nodo, 'tiene_error', False) or getattr(nodo, 'data_type', None) == 'error'
            or t in ("ERROR_SINTACTICO", "Errores_Sintacticos") or t.startswith("Token_Omitido")):
        return "err"
    if t.startswith(("Decl_Variable", "id:")):
        return "decl"
    if t.startswith(("Nodo_Asignar", "Nodo_Modificar", "Stream_")):
        return "sent"
    if t.startswith(("Sentencia_", "Rama_", "Bloque_", "Cuerpo_Ciclo")):
        return "control"
    if t.startswith("Op_"):
        return "op"
    if t.startswith("Literal"):
        return "lit"
    if t.startswith(("Id_Token", "Destino_id")):
        return "ident"
    return "estructura"


def _configurar_etiquetas_arbol(arbol):
    """Colores del árbol (tomados del tema activo)."""
    P = tema.paleta()
    colores = {"err": P["error"], "decl": P["ok"], "sent": P["texto"], "control": P["acento"],
               "op": P["aviso"], "lit": P["num"], "ident": P["ident"], "estructura": P["texto_suave"]}
    for nombre, color in colores.items():
        try:
            arbol.tag_configure(nombre, foreground=color)
        except Exception:
            pass


def _atributos(nodo):
    """Texto de la columna Atributos: 'tipo (H), valor (S)'."""
    return ", ".join(f"{n} ({c})" for n, c in getattr(nodo, 'atributos', []))


def _posicion(nodo):
    return f"{nodo.line}:{nodo.col}" if getattr(nodo, 'col', None) else ""


def analisis_lexico(editor, tabla, consola):
    if not editor:
        return

    sc = Scanner()
    codigo = editor.get("1.0", "end-1c")

    tokens_validos, tokens_con_errores = sc.analizar(codigo)

    for i in tabla.get_children():
        tabla.delete(i)
    consola.delete("1.0", "end")

    tema.configurar_etiquetas_codigo(tabla, tema.paleta())
    for t in tokens_validos:
        tabla.insert('', 'end', values=(t['tipo'], t['valor'], t['linea']), tags=(t['color'],))

    marcas = []
    for t in tokens_con_errores:
        if t['tipo'] == 'ERROR':
            consola.insert("end", f">>> Error léxico: '{t['valor']}' en línea {t['linea']}, col {t['col']}\n")
            marcas.append((t['linea'], t['col'], len(t['valor'])))
    marcar_errores(editor, marcas)


def codigo_intermedio(archivo):
    ejecutar_fase("intermedio", archivo)


def ejecutar_programa(archivo):
    ejecutar_fase("ejecutar", archivo)


# Análisis sintáctico con visualización del AST en Treeview
def analisis_sintactico(editor, tree_sintactico, consola_errores_sintacticos):
    if not editor:
        messagebox.showwarning("Aviso", "No hay código activo para analizar.")
        return

    # 1. Análisis léxico previo
    sc = Scanner()
    codigo = editor.get("1.0", "end-1c")
    tokens_validos, _ = sc.analizar(codigo)

    # 2. Parser sintáctico
    parser = AnalizadorSintactico(tokens_validos)
    raiz_ast = parser.parsear()
    completar_posiciones(raiz_ast)

    # 3. Consola de errores sintácticos + marcas rojas en el editor
    consola_errores_sintacticos.delete("1.0", tk.END)
    if parser.errores:
        for err in parser.errores:
            consola_errores_sintacticos.insert(tk.END, f">>> {err['msg']}\n")
    else:
        consola_errores_sintacticos.insert(
            tk.END, ">>> Análisis Sintáctico completado con éxito. Estructura gramatical válida.\n")
    marcar_errores(editor, [(e['linea'], e['col'], None) for e in parser.errores])

    # 4. Dibujar el AST en el Treeview (con la columna Fila:Col)
    for item in tree_sintactico.get_children():
        tree_sintactico.delete(item)
    _configurar_etiquetas_arbol(tree_sintactico)

    def renderizar_nodo_treeview(nodo_ast, padre_id=""):
        if not nodo_ast:
            return
        texto_nodo = nodo_ast.tipo
        if nodo_ast.valor:
            texto_nodo += f" : '{nodo_ast.valor}'"
        etiquetas = (_categoria(nodo_ast),)
        nuevo_id = tree_sintactico.insert(padre_id, "end", text=texto_nodo, values=(_posicion(nodo_ast),),
                                          open=True, tags=etiquetas)
        for hijo in nodo_ast.hijos:
            renderizar_nodo_treeview(hijo, nuevo_id)

    renderizar_nodo_treeview(raiz_ast)


# --- SEMANTICO

def analisis_semantico(editor, tree_ast_widget, tabla_simbolos_widget, consola_errores_widget, consola_traza=None):
    if not editor:
        messagebox.showwarning("Aviso", "No hay un editor activo.")
        return

    # 1. Obtener código fuente del editor
    codigo = editor.get("1.0", "end-1c")

    # 2. Limpiar componentes gráficos de la GUI
    for item in consola_errores_widget.get_children():
        consola_errores_widget.delete(item)
    for item in tree_ast_widget.get_children():
        tree_ast_widget.delete(item)
    if tabla_simbolos_widget:
        for item in tabla_simbolos_widget.get_children():
            tabla_simbolos_widget.delete(item)
    if consola_traza is not None:
        consola_traza.delete("1.0", "end")

    # 3. Análisis Léxico y Sintáctico previo para obtener el AST
    sc = Scanner()
    tokens_validos, _ = sc.analizar(codigo)

    parser = AnalizadorSintactico(tokens_validos)
    raiz_ast = parser.parsear()
    completar_posiciones(raiz_ast)

    # Solo se detiene si no hay nada que analizar; con errores el árbol se muestra completo y los errores se marcan
    if not raiz_ast:
        messagebox.showerror("Análisis Semántico", "El programa está vacío.")
        return

    # 4. Ejecutar el Analizador Semántico
    analizador = SemanticAnalyzer()
    ast_anotado, tabla_simbolos, errores_semanticos = analizador.analyze(raiz_ast)

    # 4.1 Traza paso a paso: relación AST <-> tabla de símbolos (pestaña "Resultados")
    if consola_traza is not None:
        consola_traza.insert("end", "RECORRIDO DEL AST Y USO DE LA TABLA DE SÍMBOLOS   ([fila:columna] fase detalle)\n", "titulo")
        consola_traza.insert("end", "Declaración → INSERTAR | Uso → BUSCAR | Expresión → PROPAGAR tipo y valor | Asignación → COMPARAR tipos\n", "titulo")
        consola_traza.insert("end", "Atributos:  H = HEREDADO (baja del padre o de la tabla de símbolos)   S = SINTETIZADO (sube desde los hijos)\n\n", "titulo")
        if parser.errores:
            consola_traza.insert("end", f"AVISO: el programa tiene {len(parser.errores)} error(es) sintáctico(s); "
                                        "el árbol se muestra completo con los errores marcados en rojo.\n\n", "error")
        for linea_traza in analizador.trace:
            etiqueta = "error" if "ERROR" in linea_traza else ("decl" if "DECLARACIÓN" in linea_traza else "normal")
            consola_traza.insert("end", linea_traza + "\n", etiqueta)

    # 5. Mostrar los errores (sintácticos y semánticos) en el Treeview de errores
    for e in parser.errores:
        consola_errores_widget.insert("", "end", values=(e['linea'], e['col'], "Sintáctico", e['msg']))
    for err_msg in errores_semanticos:
        m = re.search(r"\[Línea (\d+)(?:, Col (\d+))?\]", err_msg)
        linea = m.group(1) if m else "-"
        col = m.group(2) if (m and m.group(2)) else "-"
        consola_errores_widget.insert("", "end", values=(linea, col, "Semántico", err_msg))

    total = len(parser.errores) + len(errores_semanticos)
    # if total:
    #     messagebox.showwarning(
    #         "Análisis Semántico",
    #         f"Se encontraron {len(parser.errores)} error(es) sintáctico(s) y {len(errores_semanticos)} semántico(s).\n"
    #        )
    # else:
    #     messagebox.showinfo("Análisis Semántico", "Análisis semántico completado con éxito sin errores.")

    # 5.1 Marcas rojas en el editor, en la posición exacta de cada error
    marcar_errores(editor,
                   [(e['linea'], e['col'], None) for e in parser.errores]
                   + [(e['linea'], e['col'], e['largo']) for e in analizador.error_info if e['col']])

    # 6. Llenar la Tabla de Símbolos en la GUI
    if tabla_simbolos_widget and tabla_simbolos:
        simbolos = tabla_simbolos.get_all_symbols()
        for sym in simbolos:
            tabla_simbolos_widget.insert("", "end", values=(
                sym.name,
                sym.data_type,
                sym.offset,
                sym.line
            ))
        # La columna de líneas se ensancha para mostrar TODAS las líneas donde aparece cada identificador
        if simbolos:
            ancho = max(len(sym.line) for sym in simbolos) * 8 + 30
            try:
                tabla_simbolos_widget.column("Línea", width=max(200, ancho), stretch=False)
            except Exception:
                pass

    # 7. Renderizar el AST Anotado: columnas Tipo, Valor y Fila:Col
    _configurar_etiquetas_arbol(tree_ast_widget)

    def renderizar_ast_anotado(nodo, padre_id=""):
        if not nodo:
            return
        texto_nodo = str(nodo.node_type)
        if nodo.value is not None and nodo.value != "":
            texto_nodo += f" : '{nodo.value}'"
        tipo = nodo.data_type or ""
        if getattr(nodo, 'coerce_a', None):
            tipo += f" → {nodo.coerce_a}"        # coerción implícita, ej. "int → float"
        valor = formatear_valor(nodo.valor_calc)
        etiquetas = (_categoria(nodo),)

        nuevo_id = tree_ast_widget.insert(padre_id, "end", text=texto_nodo,
                                          values=(tipo, valor, _atributos(nodo), _posicion(nodo)),
                                          open=True, tags=etiquetas)
        for hijo in nodo.children:
            renderizar_ast_anotado(hijo, nuevo_id)

    renderizar_ast_anotado(ast_anotado)
