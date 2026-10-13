# indentacion.py
# Sangría automática del editor, como en los IDE tradicionales:
import re

ANCHO = 4
ESPACIOS = " " * ANCHO
CIERRES = ("}", "end", "else", "until")
_ABRE_BLOQUE = re.compile(r"(\{|\b(?:then|else|do)\b)\s*$")


def sangria_de(linea):
    """Espacios/tabuladores con los que empieza una línea."""
    return re.match(r"[ \t]*", linea).group(0)


def sangria_nueva_linea(antes_del_cursor):
    """Sangría que debe llevar la línea nueva, según lo que hay antes del cursor."""
    sangria = sangria_de(antes_del_cursor)
    if _ABRE_BLOQUE.search(antes_del_cursor):
        sangria += ESPACIOS
    return sangria


def _fila(editor, indice):
    return int(editor.index(indice).split(".")[0])


def enter(editor):
    """Enter: salto de línea manteniendo la sangría. Devuelve 'break' para anular el Enter normal."""
    if editor.tag_ranges("sel"):
        editor.delete("sel.first", "sel.last")
    fila = _fila(editor, "insert")
    antes = editor.get(f"{fila}.0", "insert")
    editor.insert("insert", "\n" + sangria_nueva_linea(antes))
    editor.see("insert")
    return "break"


def _lineas_seleccion(editor):
    ini = _fila(editor, "sel.first")
    fin = _fila(editor, "sel.last")
    if fin > ini and editor.index("sel.last").endswith(".0"):
        fin -= 1
    return range(ini, fin + 1)


def _quitar_sangria(editor, fila):
    texto = editor.get(f"{fila}.0", f"{fila}.end")
    if texto.startswith("\t"):
        editor.delete(f"{fila}.0", f"{fila}.1")
    else:
        n = min(ANCHO, len(texto) - len(texto.lstrip(" ")))
        if n:
            editor.delete(f"{fila}.0", f"{fila}.{n}")


def tab(editor):
    """Tab: con selección sangra todas las líneas; sin selección inserta espacios hasta el siguiente múltiplo de 4."""
    if editor.tag_ranges("sel"):
        for fila in _lineas_seleccion(editor):
            editor.insert(f"{fila}.0", ESPACIOS)
    else:
        columna = int(editor.index("insert").split(".")[1])
        editor.insert("insert", " " * (ANCHO - columna % ANCHO))
    return "break"


def shift_tab(editor):
    """Shift+Tab: quita una sangría a la línea actual o a las líneas seleccionadas."""
    filas = _lineas_seleccion(editor) if editor.tag_ranges("sel") else [_fila(editor, "insert")]
    for fila in filas:
        _quitar_sangria(editor, fila)
    return "break"


def reducir_si_corresponde(editor):
    """Si la línea actual es solo  }  end  else  until  y el cursor está al final, la mueve una sangría a la izquierda."""
    fila = _fila(editor, "insert")
    texto = editor.get(f"{fila}.0", f"{fila}.end")
    if texto.strip() in CIERRES and sangria_de(texto) and editor.get("insert", f"{fila}.end").strip() == "":
        _quitar_sangria(editor, fila)
