# tema.py
# Paletas de colores y estilos del IDE.
#
#   >>> Para cambiar el aspecto de TODO el programa cambia esta línea: <<<
#       "lila"  = gris oscuro con acentos lila (pestañas moradas y bordes neón)
#       "nord"  = tus colores de siempre (azul grisáceo + cian)

TEMA_ACTIVO = "lila"

TEMAS = {
    # ------------------------------------------------------------------
    # Gris oscuro + lila
    # ------------------------------------------------------------------
    "lila": {
        "fondo":        "#1F2028",   # ventana y barra de menús
        "superficie":   "#272833",   # barra de herramientas, paneles
        "editor":       "#1A1B22",   # área de código y consolas (lo más oscuro)
        "gutter":       "#1F2029",   # números de línea
        "elevado":      "#33344A",   # hover de botones y encabezados
        "borde":        "#8C7DD7",   # líneas y bordes (morado firme)
        "neon":         "#A66BFF",   # bordes de paneles y pestaña activa (neón)
        "texto":        "#E6E6F0",
        "texto_suave":  "#9B9DB3",
        "acento":       "#B9A4F5",   # lila claro
        "acento_fuerte": "#A48BEF",
        "acento_boton": "#8B6FE0",   # fondo del botón principal (Ejecutar)
        "acento_boton_hover": "#9C83EA",
        "acento_boton_texto": "#FFFFFF",
        # pestañas: moradito claro
        "tab_fondo":     "#2B2650",   # pestaña inactiva (morado oscuro)
        "tab_texto":     "#CDBDFB",   # texto de pestaña inactiva (morado claro)
        "tab_hover":     "#3A3363",
        "tab_sel_fondo": "#B9A4F5",   # pestaña activa (morado claro)
        "tab_sel_texto": "#1A1B22",
        "seleccion":    "#3D3764",
        "linea_activa": "#23242E",
        "ok":           "#8ED1A6",
        "error":        "#F28B9C",
        "error_fondo":  "#4A2530",
        "aviso":        "#EBCB8B",
        "info":         "#8FC1F0",
        # colores del código (editor y tabla léxica)
        "num":          "#F2A98C",   # números
        "ident":        "#8FD6E8",   # identificadores
        "coment":       "#6C6F88",   # comentarios
        "reserv":       "#C4A7F7",   # palabras reservadas de control (if, while, main...)
        "arit":         "#A8DF8E",   # operadores aritméticos
        "relac":        "#8DB9F2",   # operadores relacionales
        "tipo":         "#FF8FB1",   # tipos de dato (int, float, bool)
        "es":           "#6FD6C5",   # entrada/salida (cin, cout, <<, >>)
        "const":        "#F2D38A",   # true / false
        "logic":        "#F2A65A",   # lógicos (&&, ||, !)
        "asig":         "#E28AF0",   # asignación (=)
        "simb":         "#A6A8C4",   # símbolos ( ) { } ; ,
        "rojo":         "#F2788C",   # errores léxicos
    },
    # ------------------------------------------------------------------
    # Tus colores actuales (Nord)
    # ------------------------------------------------------------------
    "nord": {
        "fondo":        "#2E3440",
        "superficie":   "#3B4252",
        "editor":       "#3B4252",
        "gutter":       "#2E3440",
        "elevado":      "#434C5E",
        "borde":        "#5E81AC",
        "neon":         "#6CD4F0",
        "texto":        "#ECEFF4",
        "texto_suave":  "#A7B1C4",
        "acento":       "#88C0D0",
        "acento_fuerte": "#81A1C1",
        "acento_boton": "#88C0D0",
        "acento_boton_hover": "#8FBCBB",
        "acento_boton_texto": "#2E3440",
        "tab_fondo":     "#343B4A",
        "tab_texto":     "#A9C4E0",
        "tab_hover":     "#434C5E",
        "tab_sel_fondo": "#88C0D0",
        "tab_sel_texto": "#2E3440",
        "seleccion":    "#4C566A",
        "linea_activa": "#434C5E",
        "ok":           "#A3BE8C",
        "error":        "#FF5555",
        "error_fondo":  "#4A2A2A",
        "aviso":        "#EBCB8B",
        "info":         "#81A1C1",
        "num":          "#D08770",
        "ident":        "#8FBCBB",
        "coment":       "#6B7690",
        "reserv":       "#B48EAD",
        "arit":         "#A3BE8C",
        "relac":        "#81A1C1",
        "tipo":         "#EBCB8B",
        "es":           "#88C0D0",
        "const":        "#E5A9A0",
        "logic":        "#E0A458",
        "asig":         "#D4A5C7",
        "simb":         "#9AA5B8",
        "rojo":         "#E72438",
    },
}

# Nombre de etiqueta (la que asigna el scanner) -> clave de color de la paleta
ETIQUETAS_CODIGO = {
    "color1": "num",      # números
    "color2": "ident",    # identificadores
    "color3": "coment",   # comentarios
    "color4": "reserv",   # palabras reservadas de control
    "color5": "arit",     # operadores aritméticos
    "color6": "relac",    # operadores relacionales
    "color7": "tipo",     # tipos de dato
    "color8": "es",       # entrada / salida
    "color9": "const",    # true / false
    "color10": "logic",   # operadores lógicos
    "color11": "asig",    # asignación
    "color12": "simb",    # símbolos
    "red": "rojo",        # errores
}


def paleta():
    """Devuelve el diccionario de colores del tema activo."""
    return TEMAS.get(TEMA_ACTIVO, TEMAS["lila"])


def configurar_etiquetas_codigo(widget, P):
    """Pinta las etiquetas de color del código en un Text (editor) o en un Treeview (tabla léxica)."""
    for etiqueta, clave in ETIQUETAS_CODIGO.items():
        try:
            widget.tag_configure(etiqueta, foreground=P[clave])
        except Exception:
            pass


def aplicar_estilos_ttk(estilo, P, fuente):
    """Estilo moderno y plano para pestañas, tablas/árboles y barras de desplazamiento."""
    estilo.theme_use("clam")      # 'clam' permite personalizar colores y bordes

    fuente_negrita = (fuente[0], fuente[1], "bold")

    # ---------- Pestañas (moradito claro) y borde neón del panel ----------
    estilo.configure("TNotebook", background=P["fondo"], borderwidth=1,
                     bordercolor=P["neon"], lightcolor=P["borde"], darkcolor=P["borde"],
                     tabmargins=[2, 6, 2, 0])
    estilo.configure("TNotebook.Tab", background=P["tab_fondo"], foreground=P["tab_texto"],
                     padding=[16, 7], font=fuente, borderwidth=1,
                     bordercolor=P["borde"], lightcolor=P["tab_fondo"], darkcolor=P["tab_fondo"],
                     focuscolor=P["tab_fondo"])
    estilo.map("TNotebook.Tab",
               background=[("selected", P["tab_sel_fondo"]), ("active", P["tab_hover"])],
               foreground=[("selected", P["tab_sel_texto"]), ("active", P["texto"])],
               bordercolor=[("selected", P["neon"]), ("active", P["neon"])],
               lightcolor=[("selected", P["tab_sel_fondo"])],
               darkcolor=[("selected", P["tab_sel_fondo"])])

    # ---------- Árboles y tablas ----------
    estilo.configure("Treeview", background=P["superficie"], fieldbackground=P["superficie"],
                     foreground=P["texto"], rowheight=26, borderwidth=0, relief="flat",
                     font=fuente, bordercolor=P["superficie"],
                     lightcolor=P["superficie"], darkcolor=P["superficie"])
    estilo.map("Treeview",
               background=[("selected", P["seleccion"])],
               foreground=[("selected", P["texto"])])
    estilo.configure("Treeview.Heading", background=P["elevado"], foreground=P["tab_texto"],
                     relief="flat", borderwidth=0, padding=[8, 6], font=fuente_negrita,
                     bordercolor=P["elevado"], lightcolor=P["elevado"], darkcolor=P["elevado"])
    estilo.map("Treeview.Heading", background=[("active", P["borde"])])

    # ---------- Barras de desplazamiento ----------
    for orientacion in ("Vertical", "Horizontal"):
        nombre = f"{orientacion}.TScrollbar"
        estilo.configure(nombre, background=P["borde"], troughcolor=P["superficie"],
                         bordercolor=P["superficie"], lightcolor=P["borde"],
                         darkcolor=P["borde"], arrowcolor=P["tab_texto"],
                         arrowsize=12, relief="flat", gripcount=0)
        estilo.map(nombre, background=[("active", P["neon"]), ("pressed", P["acento"])])
