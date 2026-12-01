import ctypes
import parser_sintactico
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

import tkinter as tk
from tkinter import ttk, Menu, messagebox, filedialog, simpledialog
import funcionArchivos
import FunCompilacion
from PIL import Image, ImageTk
import os

# ==========================================
# 1. CONFIGURACIÓN Y VARIABLES GLOBALES
# ==========================================
# VARIABLES
tabla_tokens = None
consola_errores_lexicos = None

# VENTANA
root = tk.Tk()
root.title("Editor de Código")
root.geometry("1280x820")

import tema
import indentacion
P = tema.paleta()          # colores del tema activo (cámbialo en tema.py)

COLOR_FONDO = P["fondo"]
COLOR_EDITOR = P["superficie"]        # marcos y paneles
COLOR_TEXTO = P["texto"]
COLOR_BARRA = P["acento"]
COLOR_HIGHLIGHT = P["linea_activa"]

root.configure(bg=COLOR_FONDO)
FUENTE_SISTEMA = ('Segoe UI', 10)
FUENTE_EDITOR = ('Consolas', 11)

estilo = ttk.Style()
tema.aplicar_estilos_ttk(estilo, P, FUENTE_SISTEMA)

# Función de abrir archivos
def abrir_archivo_flujo():
    ruta = filedialog.askopenfilename(
        filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
    )
    if ruta:
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
            nombre = os.path.basename(ruta)
            agregar_pestana(nombre, contenido, ruta)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo: {e}")

# ==========================================
# 2. CARGA DE ICONOS
# ==========================================
directorio_actual = os.path.dirname(__file__)
ruta_iconos = os.path.join(directorio_actual, "iconos")

def cargar_icono(nombre, size=(20, 20), tinte=None):
    ruta = os.path.join(ruta_iconos, nombre)
    try:
        imagen = Image.open(ruta).convert("RGBA")
        imagen = imagen.resize(size, Image.Resampling.LANCZOS)
        if tinte:   # pinta el icono de otro color conservando su forma
            color = Image.new("RGBA", size, tinte)
            color.putalpha(imagen.getchannel("A"))
            imagen = color
        return ImageTk.PhotoImage(imagen)
    except:
        return None

# Iconos para menús y botones
img_nuevo = cargar_icono("nuevo.png")
img_abrir = cargar_icono("abrir.png")
img_guardar = cargar_icono("guardar.png")
img_lexico = cargar_icono("lexico.png")
img_sintatico = cargar_icono("sintatico.png") 
img_semantico = cargar_icono("semantico.png")
img_play = cargar_icono("play.png")
img_errores = cargar_icono("errores.png")
img_resultado = cargar_icono("resultado.png")
img_archivos = cargar_icono("archivos.png")
img_salir = cargar_icono("salir.png")
img_guardarComo = cargar_icono("guardarComo.png")
img_play_principal = cargar_icono("play.png", tinte=P["acento_boton_texto"])   # icono del botón Ejecutar

# ==========================================
# 3. LÓGICA DE PESTAÑAS Y ARCHIVOS
# ==========================================
estados_modificados = {}

def obtener_editor_actual():
    try:
        pestana_id = notebook_editor.select()
        if not pestana_id:
            return None
        return notebook_editor.nametowidget(pestana_id).editor_text
    except:
        return None

def marcar_como_modificado(event, editor):
    if event.keysym in ('Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R', 'Up', 'Down', 'Left', 'Right'):
        return
    id_p = notebook_editor.select()
    if id_p and not estados_modificados.get(id_p, False):
        estados_modificados[id_p] = True
        nombre = notebook_editor.tab(id_p, "text")
        if not nombre.endswith("*"):
            notebook_editor.tab(id_p, text=nombre + " *")

def guardar_como():
    editor = obtener_editor_actual()
    if not editor:
        return

    archivo = filedialog.asksaveasfilename(
        defaultextension=".txt", 
        filetypes=[("Archivos de texto", "*.txt"), ("Todos", "*.*")]
    )
    
    if archivo:
        try:
            with open(archivo, "w", encoding="utf-8") as f:
                f.write(editor.get("1.0", tk.END))
            
            # Actualizar el nombre de la pestaña y quitar el asterisco
            id_p = notebook_editor.select()
            notebook_editor.tab(id_p, text=os.path.basename(archivo))
            
            frame_actual = notebook_editor.nametowidget(id_p)
            frame_actual.ruta_archivo = archivo
            
            estados_modificados[id_p] = False
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

def guardar_simple():
    pestana_id = notebook_editor.select()
    if not pestana_id:
        return
    
    frame_actual = notebook_editor.nametowidget(pestana_id)
    editor = frame_actual.editor_text

    ruta = getattr(frame_actual, 'ruta_archivo', None)

    if ruta:
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(editor.get("1.0", tk.END))
            
            nombre_actual = notebook_editor.tab(pestana_id, "text")
            if nombre_actual.endswith(" *"):
                notebook_editor.tab(pestana_id, text=nombre_actual.replace(" *", ""))
            
            estados_modificados[pestana_id] = False
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")
    else:
        guardar_como()

def cerrar_pestana_actual(index=None):
    try:
        if index is None:
            index = notebook_editor.index("current")
        
        id_p = notebook_editor.tabs()[index]

        if estados_modificados.get(id_p, False):
            res = messagebox.askyesnocancel("Guardar cambios", "¿Deseas guardar los cambios antes de cerrar?")
            if res is True:
                guardar_simple() 
            elif res is None:
                return

        notebook_editor.forget(id_p)
        
    except tk.TclError:
        pass

def agregar_pestana(nombre="Nuevo", contenido="", ruta=None):
    frame_pestana = tk.Frame(notebook_editor, bg=P["editor"])
    editor_container = tk.Frame(frame_pestana, bg=P["editor"])
    editor_container.pack(fill=tk.BOTH, expand=True)
    
    frame_pestana.ruta_archivo = ruta

    # 1. Widget de números de línea
    line_numbers = tk.Text(editor_container, width=4, padx=8, takefocus=0, border=0,
                           bg=P["gutter"], fg=P["texto_suave"], state="disabled", font=FUENTE_EDITOR,
                           highlightthickness=0, spacing1=2, spacing3=2)
    line_numbers.pack(side=tk.LEFT, fill=tk.Y)

    # 2. Widget del editor de texto
    editor_text = tk.Text(editor_container, undo=True, wrap="none",
                          bg=P["editor"], fg=P["texto"], insertbackground=P["acento"],
                          insertwidth=2, selectbackground=P["seleccion"], selectforeground=P["texto"],
                          inactiveselectbackground=P["seleccion"],
                          borderwidth=0, highlightthickness=0, padx=10, spacing1=2, spacing3=2,
                          font=FUENTE_EDITOR)
    editor_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    editor_text.insert("1.0", contenido)
    # Colores para cada tokens.
    tema.configurar_etiquetas_codigo(editor_text, P)    # un color para cada cosa (ver tema.py)
    editor_text.tag_configure("color3", font=(FUENTE_EDITOR[0], FUENTE_EDITOR[1], "italic"))   # comentarios en cursiva
    # Referencias necesarias para funciones externas
    frame_pestana.editor_text = editor_text
    frame_pestana.line_numbers = line_numbers
    editor_text.tag_configure("active_line", background=COLOR_HIGHLIGHT)

    # --- LÓGICA DE SINCRONIZACIÓN CRÍTICA ---
    def sincronizar_vistas(*args):
        line_numbers.yview(*args)
        editor_text.yview(*args)

    def al_hacer_scroll(*args):
        scrollbar.set(*args)
        line_numbers.yview_moveto(args[0])
        actualizar_todo_local(editor_text, line_numbers)

    # Configuración de Scrollbar
    scrollbar = ttk.Scrollbar(editor_container, command=sincronizar_vistas)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    editor_text.config(yscrollcommand=al_hacer_scroll)

    # Eventos de teclado y mouse
    editor_text.bind("<KeyRelease>", lambda e: [
        actualizar_todo_local(editor_text, line_numbers),
        marcar_como_modificado(e, editor_text),
        actualizar_estado_cursor(),
        ejecutar_resaltado_rapido(editor_text)
    ])

    def actualizar_tabla_visual(tokens):
        for item in tabla_tokens.get_children():
            tabla_tokens.delete(item)
        for t in tokens:
            tabla_tokens.insert('', tk.END, values=(t['tipo'], t['valor'], t['linea']), tags=(t['color'],))

    def ejecutar_resaltado_rapido(editor):
        editor.tag_remove("err_marca", "1.0", tk.END)
        from scanner import Scanner
        sc = Scanner()
        codigo = editor.get("1.0", tk.END)
        tokens_tabla, tokens_colores = sc.analizar(codigo)
        sc.aplicar_colores(editor, tokens_colores)
        actualizar_tabla_visual(tokens_tabla)

    editor_text.bind("<Button-1>", lambda e: root.after(10, lambda: actualizar_todo_local(editor_text, line_numbers)))
    editor_text.bind("<ButtonRelease>", actualizar_estado_cursor)
    
    editor_text.bind("<<Modified>>", lambda e: [
        actualizar_todo_local(editor_text, line_numbers),
        editor_text.edit_modified(False)
    ])

    def mouse_wheel(event):
        move = int(-1 * (event.delta / 120))
        editor_text.yview_scroll(move, "units")
        line_numbers.yview_scroll(move, "units")
        actualizar_todo_local(editor_text, line_numbers)
        return "break" 

    editor_text.bind("<MouseWheel>", mouse_wheel)
    notebook_editor.add(frame_pestana, text=nombre)
    notebook_editor.select(frame_pestana)
    
    estados_modificados[notebook_editor.select()] = False
    actualizar_todo_local(editor_text, line_numbers)

    # Al abrir un archivo (o pegar texto) también se pintan los colores, no solo al teclear
    editor_text.bind("<<Paste>>", lambda e: root.after(30, lambda: ejecutar_resaltado_rapido(editor_text)), add="+")

    # Sangría automática (como en los IDE tradicionales)
    editor_text.bind("<Return>", lambda e: indentacion.enter(editor_text))
    editor_text.bind("<KP_Enter>", lambda e: indentacion.enter(editor_text))
    editor_text.bind("<Tab>", lambda e: indentacion.tab(editor_text))
    editor_text.bind("<Shift-Tab>", lambda e: indentacion.shift_tab(editor_text))
    try:
        editor_text.bind("<ISO_Left_Tab>", lambda e: indentacion.shift_tab(editor_text))
    except tk.TclError:
        pass
    # Al terminar de escribir  }  end  else  until  la línea se alinea sola
    editor_text.bind("<KeyRelease>",
                     lambda e: indentacion.reducir_si_corresponde(editor_text) if e.char in ("}", "d", "e", "l") else None,
                     add="+")

    ejecutar_resaltado_rapido(editor_text)

# ==========================================
# 3.1 PUENTE ENTRE LOS BOTONES Y FunCompilacion
#     + TERMINAL INTERACTIVA EN RESULTADOS
# ==========================================
estado_terminal = {
    "run_id": 0,
    "esperando_input": False,
    "inicio_input": "1.0",
    "valor_recibido": None,
    "var_espera": tk.StringVar(value="")
}

class ProxyConsolaResultados:
    """Redirige únicamente las salidas reales del programa (out / error) hacia
    la pestaña Resultados estilo terminal, filtrando mensajes internos de compilación."""
    def __init__(self, widget_terminal, run_id):
        self.widget = widget_terminal
        self.run_id = run_id

    def config(self, **kwargs):
        pass

    configure = config

    def delete(self, inicio, fin):
        pass

    def insert(self, index, texto, tag=None):
        # Si esta ejecución ya fue reemplazada por una nueva, ignora cualquier salida tardía
        if self.run_id != estado_terminal["run_id"]:
            return
        if tag in ("titulo", "info"):
            return
        self.widget.config(state="normal")
        tag_final = "error" if tag == "error" else "normal"
        self.widget.insert("end", texto, tag_final)
        self.widget.see("end")
        if not estado_terminal["esperando_input"]:
            self.widget.config(state="disabled")

    def see(self, index):
        if self.run_id == estado_terminal["run_id"]:
            self.widget.see(index)

    def tag_config(self, *args, **kwargs):
        pass

    tag_configure = tag_config


def escribir_en_terminal_resultados(texto, tag="normal", run_id=None):
    if run_id is not None and run_id != estado_terminal["run_id"]:
        return
    consola_traza.config(state="normal")
    consola_traza.insert("end", texto, tag)
    consola_traza.see("end")
    if not estado_terminal["esperando_input"]:
        consola_traza.config(state="disabled")


def preparar_terminal_resultados(ruta_archivo):
    # Invalidar cualquier ejecución anterior
    estado_terminal["run_id"] += 1
    nuevo_id = estado_terminal["run_id"]

    if estado_terminal["esperando_input"]:
        estado_terminal["esperando_input"] = False
        estado_terminal["valor_recibido"] = None
        estado_terminal["var_espera"].set(f"CANCELADO_{nuevo_id}")

    consola_traza.config(state="normal")
    consola_traza.delete("1.0", "end")

    if ruta_archivo:
        ruta_abs = os.path.abspath(ruta_archivo)
        directorio = os.path.dirname(ruta_abs)
        nombre_arch = os.path.basename(ruta_abs)
    else:
        directorio = os.getcwd()
        nombre_arch = f"{nombre_programa_actual()}.txt"

    consola_traza.insert("end", f"PS {directorio}> ", "ruta")
    consola_traza.insert("end", f'./ejecutar "{nombre_arch}"\n\n', "comando")
    consola_traza.see("end")
    consola_traza.config(state="disabled")
    return nuevo_id

def _terminal_on_key(event):
    if not estado_terminal["esperando_input"]:
        return "break"
    if (event.state & 0x4) and event.keysym.lower() == "c":
        return None
    if event.keysym in ("Left", "Up", "Home"):
        if consola_traza.compare("insert", "<=", estado_terminal["inicio_input"]):
            return "break"
    if consola_traza.compare("insert", "<", estado_terminal["inicio_input"]):
        consola_traza.mark_set("insert", "end")



def _terminal_on_backspace(event):
    if not estado_terminal["esperando_input"]:
        return "break"
    if consola_traza.compare("insert", "<=", estado_terminal["inicio_input"]):
        return "break"


def _terminal_on_enter(event):
    if not estado_terminal["esperando_input"]:
        return "break"
    dato = consola_traza.get(estado_terminal["inicio_input"], "end-1c").strip()
    consola_traza.tag_add("input_usuario", estado_terminal["inicio_input"], "end-1c")
    consola_traza.insert("end", "\n")
    estado_terminal["esperando_input"] = False
    estado_terminal["valor_recibido"] = dato
    consola_traza.config(state="disabled")
    estado_terminal["var_espera"].set(f"OK_{estado_terminal['run_id']}")
    return "break"


def crear_pedir_entrada(run_id):
    def pedir_entrada(nombre, tipo):
        # Si ya arrancó otra ejecución, aborta esta inmediatamente (devuelve None -> EjecucionCancelada)
        if run_id != estado_terminal["run_id"]:
            return None

        tabs_consola.select(frame_resultados)
        consola_traza.config(state="normal")
        etiqueta = f"Ingresa {nombre} ({tipo}): " if nombre else "Ingresa valor: "
        consola_traza.insert("end", etiqueta, "prompt_in")
        consola_traza.mark_set("insert", "end")
        estado_terminal["inicio_input"] = consola_traza.index("insert")
        estado_terminal["esperando_input"] = True
        estado_terminal["valor_recibido"] = None
        consola_traza.focus_set()
        consola_traza.see("end")

        root.wait_variable(estado_terminal["var_espera"])

        if run_id != estado_terminal["run_id"]:
            return None
        return estado_terminal["valor_recibido"]
    return pedir_entrada


def obtener_ruta_actual():
    """Ruta del archivo de la pestaña activa. Si no se ha guardado nunca
    pide 'Guardar como'; si tiene cambios sin guardar los guarda primero."""
    id_p = notebook_editor.select()
    if not id_p:
        return None
    frame = notebook_editor.nametowidget(id_p)
    if estados_modificados.get(id_p, False) or not getattr(frame, 'ruta_archivo', None):
        guardar_simple()
    return getattr(frame, 'ruta_archivo', None)


def obtener_ruta_sin_forzar_guardado():
    """Devuelve la ruta del archivo activo si existe, sin abrir ventana de Guardar."""
    id_p = notebook_editor.select()
    if not id_p:
        return None
    frame = notebook_editor.nametowidget(id_p)
    return getattr(frame, 'ruta_archivo', None)


def lanzar_lexico():
    FunCompilacion.analisis_lexico(obtener_editor_actual(), tabla_tokens, consola_errores_lexicos)
    tabs_resultados.select(frame_lexico)
    tabs_consola.select(frame_err_lex)


def lanzar_sintactico():
    FunCompilacion.analisis_sintactico(obtener_editor_actual(), tree_ast, consola_errores_sintacticos)
    tabs_resultados.select(frame_sintactico)
    tabs_consola.select(frame_err_sin)


def ir_a_error(event):
    """Doble clic sobre un error: lleva el cursor del editor a la fila:columna del error."""
    fila_sel = consola_errores_semanticos.focus()
    if not fila_sel:
        return
    valores = consola_errores_semanticos.item(fila_sel, "values")
    editor = obtener_editor_actual()
    if editor and valores and str(valores[0]).isdigit():
        col = int(valores[1]) - 1 if str(valores[1]).isdigit() else 0
        pos = f"{valores[0]}.{col}"
        editor.mark_set("insert", pos)
        editor.see(pos)
        editor.focus_set()


def lanzar_semantico():
    consola_traza.config(state="normal")
    FunCompilacion.analisis_semantico(
        obtener_editor_actual(), 
        tree_ast_semantico, 
        tabla_simbolos_gui, 
        consola_errores_semanticos,
        consola_traza
    )
    tabs_resultados.select(frame_semantico)
    tabs_consola.select(frame_err_sem)


def nombre_programa_actual():
    """Nombre del programa que se está revisando (para nombrar el .tm y el .ci)."""
    id_p = notebook_editor.select()
    if not id_p:
        return "programa"
    frame = notebook_editor.nametowidget(id_p)
    ruta = getattr(frame, 'ruta_archivo', None)
    if ruta:
        return os.path.splitext(os.path.basename(ruta))[0]
    return notebook_editor.tab(id_p, "text").replace("*", "").strip() or "programa"


def construir_ui(modo_terminal=False, run_id=None):
    if modo_terminal:
        proxy = ProxyConsolaResultados(consola_traza, run_id)
        return {
            'arbol': tree_ast_semantico,
            'tabla': tabla_simbolos_gui,
            'errores': consola_errores_semanticos,
            'traza': proxy,
            'tm': tree_tm,
            'etiqueta_tm': etiqueta_tm,
            'ci': texto_ci,
            'ejec': proxy,
            'pedir_entrada': crear_pedir_entrada(run_id),
            'actualizar': root.update
        }
    return {
        'arbol': tree_ast_semantico,
        'tabla': tabla_simbolos_gui,
        'errores': consola_errores_semanticos,
        'traza': consola_traza,
        'tm': tree_tm,
        'etiqueta_tm': etiqueta_tm,
        'ci': texto_ci,
        'ejec': consola_ejecucion,
        'pedir_entrada': lambda n, t: simpledialog.askstring("Entrada de la TM", f"Ingresa {n} ({t}):", parent=root),
        'actualizar': root.update
    }


def lanzar_intermedio():
    """Compila el programa ACTUAL, genera el .tm y el .ci y los muestra en la pestaña Código Intermedio."""
    ruta = FunCompilacion.compilar_a_tm(obtener_editor_actual(), nombre_programa_actual(), construir_ui(modo_terminal=False))
    tabs_resultados.select(frame_intermedio)
    tabs_consola.select(frame_ejecucion)
    return ruta


def lanzar_ejecutar():
    """Compila el programa actual y ejecuta en la pestaña Resultados como una terminal integrada."""
    ruta_src = obtener_ruta_sin_forzar_guardado()
    run_id = preparar_terminal_resultados(ruta_src)
    tabs_consola.select(frame_resultados)

    ui_terminal = construir_ui(modo_terminal=True, run_id=run_id)
    ruta_tm = FunCompilacion.compilar_a_tm(obtener_editor_actual(), nombre_programa_actual(), ui_terminal)

    if run_id != estado_terminal["run_id"]:
        return

    directorio = os.path.dirname(os.path.abspath(ruta_src)) if ruta_src else os.getcwd()

    if ruta_tm:
        ok = FunCompilacion.ejecutar_en_tm(ruta_tm, ui_terminal)
        if run_id == estado_terminal["run_id"] and ok:
            escribir_en_terminal_resultados("\n[Proceso finalizado]\n", "info_fin", run_id=run_id)
            escribir_en_terminal_resultados(f"PS {directorio}> ", "ruta", run_id=run_id)
    else:
        escribir_en_terminal_resultados(
            "Error de compilación: no se pudo ejecutar el programa. Revisa las pestañas de errores.\n\n",
            "error",
            run_id=run_id
        )
        escribir_en_terminal_resultados(f"PS {directorio}> ", "ruta", run_id=run_id)


def lanzar_fase(fase):
    if fase == "semantico":
        lanzar_semantico()
    elif fase == "intermedio":
        lanzar_intermedio()
    else:
        lanzar_ejecutar()

# ==========================================
# 4. MENÚS Y BARRAS (DISEÑO MODERNO)
# ==========================================
class Tooltip:
    """Globito de ayuda para los botones que solo tienen icono."""
    def __init__(self, widget, texto):
        self.widget, self.texto, self.ventana = widget, texto, None
        widget.bind("<Enter>", self.mostrar, add="+")
        widget.bind("<Leave>", self.ocultar, add="+")
        widget.bind("<ButtonPress>", self.ocultar, add="+")

    def mostrar(self, _evento=None):
        if self.ventana or not self.texto:
            return
        x = self.widget.winfo_rootx() + 4
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.ventana = tk.Toplevel(self.widget)
        self.ventana.wm_overrideredirect(True)
        self.ventana.wm_geometry(f"+{x}+{y}")
        tk.Label(self.ventana, text=self.texto, bg=P["elevado"], fg=P["texto"], font=FUENTE_SISTEMA,
                 padx=8, pady=3, bd=0, highlightthickness=1, highlightbackground=P["neon"]).pack()

    def ocultar(self, _evento=None):
        if self.ventana:
            self.ventana.destroy()
            self.ventana = None


def aplicar_hover(boton, normal, hover):
    boton.bind("<Enter>", lambda e: boton.config(bg=hover), add="+")
    boton.bind("<Leave>", lambda e: boton.config(bg=normal), add="+")


def crear_boton(parent, texto, icono, comando, ayuda=None, principal=False):
    """Botón plano con hover. principal=True lo pinta con el color de acento."""
    if principal:
        normal, hover, fg = P["acento_boton"], P["acento_boton_hover"], P["acento_boton_texto"]
    else:
        normal, hover, fg = P["superficie"], P["elevado"], P["texto"]
    boton = tk.Button(parent, text=(" " + texto) if texto else "", image=icono, compound=tk.LEFT,
                      command=comando, bg=normal, fg=fg, activebackground=hover, activeforeground=fg,
                      relief=tk.FLAT, bd=0, highlightthickness=0, padx=14 if texto else 9, pady=6,
                      cursor="hand2", font=FUENTE_SISTEMA)
    aplicar_hover(boton, normal, hover)
    if ayuda:
        Tooltip(boton, ayuda)
    return boton


def crear_separador(parent):
    tk.Frame(parent, width=1, bg=P["borde"]).pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=11)


def crear_menu_btn(texto):
    boton = tk.Menubutton(barra_superior, text=texto, bg=P["fondo"], fg=P["texto"],
                          activebackground=P["elevado"], activeforeground=P["texto"],
                          relief=tk.FLAT, bd=0, highlightthickness=0, padx=14, pady=7,
                          font=FUENTE_SISTEMA, cursor="hand2")
    boton.pack(side=tk.LEFT)
    return boton


def crear_menu(boton):
    return Menu(boton, tearoff=0, bg=P["superficie"], fg=P["texto"],
                activebackground=P["seleccion"], activeforeground=P["texto"],
                activeborderwidth=0, bd=0, relief=tk.FLAT, font=FUENTE_SISTEMA)


# ---- Fila 1: marca + menús ----
barra_superior = tk.Frame(root, bg=P["fondo"], height=38)
barra_superior.pack(side=tk.TOP, fill=tk.X)
barra_superior.pack_propagate(False)

tk.Label(barra_superior, text="◆  Compilador", bg=P["fondo"], fg=P["acento"],
         font=('Segoe UI Semibold', 11)).pack(side=tk.LEFT, padx=(16, 14))

# Menu Archivo
archivo_btn = crear_menu_btn("Archivo")
archivo_menu = crear_menu(archivo_btn)
archivo_menu.add_command(label=" Nuevo", image=img_nuevo, compound=tk.LEFT, command=lambda: agregar_pestana())
archivo_menu.add_command(label=" Abrir", image=img_abrir, compound=tk.LEFT, command=abrir_archivo_flujo)
archivo_menu.add_command(label=" Guardar", image=img_guardar, compound=tk.LEFT,
                         command=guardar_simple)
archivo_menu.add_command(label=" Guardar como...", image=img_guardarComo, compound=tk.LEFT,
                         command=guardar_como)
archivo_menu.add_separator()
archivo_menu.add_command(label=" Cerrar", image=img_salir, compound=tk.LEFT, command=cerrar_pestana_actual)
archivo_menu.add_command(label=" Salir", image=img_salir, compound=tk.LEFT, command=root.quit)
archivo_btn.config(menu=archivo_menu)

# Menu Compilar
compilar_btn = crear_menu_btn("Compilar")
compilar_menu = crear_menu(compilar_btn)
compilar_menu.add_command(label=" Análisis Léxico", image=img_lexico, compound=tk.LEFT, command=lanzar_lexico)
compilar_menu.add_command(label=" Análisis Sintáctico", image=img_sintatico, compound=tk.LEFT, command=lanzar_sintactico)
compilar_menu.add_command(label=" Análisis Semántico", image=img_semantico, compound=tk.LEFT, command=lanzar_semantico)
compilar_menu.add_command(label=" Intermedio", compound=tk.LEFT, command=lambda: lanzar_fase("intermedio"))
compilar_menu.add_command(label=" Ejecutar", image=img_play, compound=tk.LEFT, command=lambda: lanzar_fase("ejecutar"))
compilar_btn.config(menu=compilar_menu)

tk.Frame(root, bg=P["borde"], height=1).pack(side=tk.TOP, fill=tk.X)

# ---- Fila 2: barra de herramientas agrupada (archivo | fases | ejecutar) ----
barra_herramientas = tk.Frame(root, bg=P["superficie"], height=50)
barra_herramientas.pack(side=tk.TOP, fill=tk.X)
barra_herramientas.pack_propagate(False)

zona_botones = tk.Frame(barra_herramientas, bg=P["superficie"])
zona_botones.pack(fill=tk.BOTH, expand=True, padx=12)

# Grupo 1: archivo (solo iconos, con ayuda al pasar el mouse)
for icono, comando, ayuda in (
    (img_nuevo, lambda: agregar_pestana(), "Nuevo"),
    (img_abrir, abrir_archivo_flujo, "Abrir"),
    (img_guardar, lambda: guardar_simple(), "Guardar"),
    (img_guardarComo, lambda: guardar_como(), "Guardar como..."),
    (img_salir, cerrar_pestana_actual, "Cerrar pestaña"),
):
    crear_boton(zona_botones, "", icono, comando, ayuda).pack(side=tk.LEFT, padx=1, pady=7)

crear_separador(zona_botones)

# Grupo 2: fases del compilador
crear_boton(zona_botones, "Léxico", img_lexico, lanzar_lexico, "Análisis léxico").pack(side=tk.LEFT, padx=2, pady=7)
crear_boton(zona_botones, "Sintáctico", img_sintatico, lanzar_sintactico, "Análisis sintáctico").pack(side=tk.LEFT, padx=2, pady=7)
crear_boton(zona_botones, "Semántico", img_semantico, lanzar_semantico, "Análisis semántico").pack(side=tk.LEFT, padx=2, pady=7)
crear_boton(zona_botones, "Intermedio", None, lambda: lanzar_fase("intermedio"), "Código intermedio").pack(side=tk.LEFT, padx=2, pady=7)

# Acción principal, a la derecha y con color de acento
crear_boton(zona_botones, "Ejecutar", img_play_principal, lambda: lanzar_fase("ejecutar"), "Ejecutar el programa",
            principal=True).pack(side=tk.RIGHT, padx=2, pady=8)

tk.Frame(root, bg=P["borde"], height=1).pack(side=tk.TOP, fill=tk.X)

# ==========================================
# 5. ESTRUCTURA DE PANELES
# ==========================================
panel_vertical = tk.PanedWindow(root, orient=tk.VERTICAL, bg=COLOR_FONDO, sashwidth=5, sashrelief=tk.FLAT, bd=0)
panel_vertical.pack(fill=tk.BOTH, expand=True)

panel_horizontal = tk.PanedWindow(panel_vertical, orient=tk.HORIZONTAL, bg=COLOR_FONDO, sashwidth=5, sashrelief=tk.FLAT, bd=0)
panel_vertical.add(panel_horizontal, height=470, padx=8, pady=4)

notebook_editor = ttk.Notebook(panel_horizontal)
panel_horizontal.add(notebook_editor, width=760)

# Panel Derecho
resultados_frame = tk.Frame(panel_horizontal, bg=COLOR_FONDO)
panel_horizontal.add(resultados_frame, width=380)
tabs_resultados = ttk.Notebook(resultados_frame)
tabs_resultados.pack(fill=tk.BOTH, expand=True)

# Pestaña Léxico - Tabla
frame_lexico = tk.Frame(tabs_resultados, bg=COLOR_EDITOR)
tabs_resultados.add(frame_lexico, text="Léxico")

# Sintáctico 
frame_sintactico = tk.Frame(tabs_resultados, bg=COLOR_EDITOR)
tabs_resultados.add(frame_sintactico, text="Sintáctico")
tree_ast = ttk.Treeview(frame_sintactico, columns=("Pos",), show="tree headings")
tree_ast.heading("#0", text="Nodo")
tree_ast.heading("Pos", text="Fila:Col")
tree_ast.column("#0", width=320)
tree_ast.column("Pos", width=70, anchor="center", stretch=False)
tree_ast.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scroll_ast = ttk.Scrollbar(frame_sintactico, orient="vertical", command=tree_ast.yview)
scroll_ast.pack(side=tk.RIGHT, fill=tk.Y)
tree_ast.configure(yscrollcommand=scroll_ast.set)

# Semántico
frame_semantico = tk.Frame(tabs_resultados, bg=COLOR_EDITOR)
tabs_resultados.add(frame_semantico, text="Semántico")

tree_ast_semantico = ttk.Treeview(frame_semantico, columns=("Tipo", "Valor", "Atrib", "Pos"), show="tree headings")
tree_ast_semantico.heading("#0", text="Nodo")
tree_ast_semantico.heading("Tipo", text="Tipo")
tree_ast_semantico.heading("Valor", text="Valor")
tree_ast_semantico.heading("Atrib", text="Atributos (H/S)")
tree_ast_semantico.heading("Pos", text="Fila:Col")
tree_ast_semantico.column("#0", width=300)
tree_ast_semantico.column("Tipo", width=95, anchor="center", stretch=False)
tree_ast_semantico.column("Valor", width=70, anchor="center", stretch=False)
tree_ast_semantico.column("Atrib", width=150, anchor="center", stretch=False)
tree_ast_semantico.column("Pos", width=70, anchor="center", stretch=False)
tree_ast_semantico.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scroll_ast_sem = ttk.Scrollbar(frame_semantico, orient="vertical", command=tree_ast_semantico.yview)
scroll_ast_sem.pack(side=tk.RIGHT, fill=tk.Y)
tree_ast_semantico.configure(yscrollcommand=scroll_ast_sem.set)

# --- PESTAÑA TABLA DE SÍMBOLOS ---
frame_tabla_simbolos = tk.Frame(tabs_resultados, bg=COLOR_EDITOR)
tabs_resultados.add(frame_tabla_simbolos, text="Tabla Símbolos")

tabla_simbolos_gui = ttk.Treeview(frame_tabla_simbolos, columns=("Nombre", "Tipo", "Offset", "TM", "Línea"), show='headings')
tabla_simbolos_gui.heading("Nombre", text="Identificador")
tabla_simbolos_gui.heading("Tipo", text="Tipo Dato")
tabla_simbolos_gui.heading("Offset", text="Memoria")
tabla_simbolos_gui.heading("TM", text="Dir. TM (gp)")
tabla_simbolos_gui.heading("Línea", text="Líneas donde aparece")
tabla_simbolos_gui.column("Nombre", width=110, stretch=False)
tabla_simbolos_gui.column("Tipo", width=80, stretch=False)
tabla_simbolos_gui.column("Offset", width=80, stretch=False)
tabla_simbolos_gui.column("TM", width=95, stretch=False, anchor="center")
tabla_simbolos_gui.column("Línea", width=200, minwidth=120, stretch=False)

scroll_simbolos_x = ttk.Scrollbar(frame_tabla_simbolos, orient="horizontal", command=tabla_simbolos_gui.xview)
tabla_simbolos_gui.configure(xscrollcommand=scroll_simbolos_x.set)
scroll_simbolos_x.pack(side=tk.BOTTOM, fill=tk.X)
tabla_simbolos_gui.pack(fill=tk.BOTH, expand=True)

# --- PESTAÑA CÓDIGO INTERMEDIO: código TM (.tm) y código de tres direcciones (.ci) ---
frame_intermedio = tk.Frame(tabs_resultados, bg=COLOR_EDITOR)
tabs_resultados.add(frame_intermedio, text="Código Intermedio")

notebook_codigo = ttk.Notebook(frame_intermedio)
notebook_codigo.pack(fill=tk.BOTH, expand=True)

# Código TM: dirección, instrucción, operandos y comentario en columnas separadas
frame_tm = tk.Frame(notebook_codigo, bg=COLOR_EDITOR)
notebook_codigo.add(frame_tm, text="Código TM (.tm)")
etiqueta_tm = tk.Label(frame_tm, text="Sin código generado", bg=COLOR_EDITOR, fg=P["texto_suave"],
                       anchor="w", font=('Segoe UI', 9), padx=10, pady=6)
etiqueta_tm.pack(side=tk.TOP, fill=tk.X)
tree_tm = ttk.Treeview(frame_tm, columns=("Dir", "Instr", "Operandos", "Comentario"), show="headings")
tree_tm.heading("Dir", text="Dir.")
tree_tm.heading("Instr", text="Instrucción")
tree_tm.heading("Operandos", text="Operandos")
tree_tm.heading("Comentario", text="Comentario")
tree_tm.column("Dir", width=50, stretch=False, anchor="center")
tree_tm.column("Instr", width=90, stretch=False, anchor="center")
tree_tm.column("Operandos", width=110, stretch=False)
tree_tm.column("Comentario", width=360, stretch=False)
scroll_tm_y = ttk.Scrollbar(frame_tm, orient="vertical", command=tree_tm.yview)
scroll_tm_x = ttk.Scrollbar(frame_tm, orient="horizontal", command=tree_tm.xview)
tree_tm.configure(yscrollcommand=scroll_tm_y.set, xscrollcommand=scroll_tm_x.set)
scroll_tm_x.pack(side=tk.BOTTOM, fill=tk.X)
scroll_tm_y.pack(side=tk.RIGHT, fill=tk.Y)
tree_tm.pack(fill=tk.BOTH, expand=True)

# Código intermedio de tres direcciones (.ci)
frame_ci = tk.Frame(notebook_codigo, bg=COLOR_EDITOR)
notebook_codigo.add(frame_ci, text="Código intermedio de tres direcciones")
texto_ci = tk.Text(frame_ci, bg=P["editor"], fg=P["texto"], font=('Consolas', 10), wrap="none", state="disabled",
                   borderwidth=0, highlightthickness=0, padx=12, pady=8, selectbackground=P["seleccion"])
scroll_ci = ttk.Scrollbar(frame_ci, orient="vertical", command=texto_ci.yview)
texto_ci.configure(yscrollcommand=scroll_ci.set)
scroll_ci.pack(side=tk.RIGHT, fill=tk.Y)
texto_ci.pack(fill=tk.BOTH, expand=True)

# Tabla de tokens (pestaña Léxico)
tabla_tokens = ttk.Treeview(frame_lexico, columns=("Tipo", "Valor", "Línea"), show='headings')
tabla_tokens.heading("Tipo", text="Tipo")
tabla_tokens.heading("Valor", text="Valor")
tabla_tokens.heading("Línea", text="Línea")
tabla_tokens.column("Tipo", width=100)
tabla_tokens.column("Valor", width=150)
tabla_tokens.column("Línea", width=50)
tabla_tokens.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scroll_tokens = ttk.Scrollbar(frame_lexico, orient="vertical", command=tabla_tokens.yview)
scroll_tokens.pack(side=tk.RIGHT, fill=tk.Y)
tabla_tokens.configure(yscrollcommand=scroll_tokens.set)
tema.configurar_etiquetas_codigo(tabla_tokens, P)

# Panel Inferior
frame_inferior = tk.Frame(panel_vertical, bg=COLOR_FONDO)
panel_vertical.add(frame_inferior, height=190, padx=8, pady=4)
tabs_consola = ttk.Notebook(frame_inferior)
tabs_consola.pack(fill=tk.BOTH, expand=True)

# Errores léxicos
frame_err_lex = tk.Frame(tabs_consola, bg=COLOR_EDITOR)
tabs_consola.add(frame_err_lex, text="Errores Léxicos", image=img_errores, compound=tk.LEFT)
consola_errores_lexicos = tk.Text(frame_err_lex, bg=P["editor"], fg=P["error"], insertbackground=P["texto"], selectbackground=P["seleccion"],
                                    borderwidth=0, highlightthickness=0, padx=12, pady=8, font=('Consolas', 10))
consola_errores_lexicos.pack(fill=tk.BOTH, expand=True)

# Errores sintácticos
frame_err_sin = tk.Frame(tabs_consola, bg=COLOR_EDITOR)
tabs_consola.add(frame_err_sin, text="Errores Sintácticos", image=img_errores, compound=tk.LEFT)
consola_errores_sintacticos = tk.Text(frame_err_sin, bg=P["editor"], fg=P["error"], insertbackground=P["texto"], selectbackground=P["seleccion"],
                                    borderwidth=0, highlightthickness=0, padx=12, pady=8, font=('Consolas', 10))
consola_errores_sintacticos.pack(fill=tk.BOTH, expand=True)

# Errores semánticos
frame_err_sem = tk.Frame(tabs_consola, bg=COLOR_EDITOR)
tabs_consola.add(frame_err_sem, text="Errores Semánticos", image=img_errores, compound=tk.LEFT)

consola_errores_semanticos = ttk.Treeview(frame_err_sem, columns=("Línea", "Pos", "Tipo", "Mensaje"), show='headings')
consola_errores_semanticos.heading("Línea", text="Línea")
consola_errores_semanticos.heading("Pos", text="Posición")
consola_errores_semanticos.heading("Tipo", text="Fase")
consola_errores_semanticos.heading("Mensaje", text="Descripción del Error")

consola_errores_semanticos.column("Línea", width=50)
consola_errores_semanticos.column("Pos", width=40)
consola_errores_semanticos.column("Tipo", width=90)
consola_errores_semanticos.column("Mensaje", width=600)
consola_errores_semanticos.pack(fill=tk.BOTH, expand=True)

# Pestaña de Resultados (Terminal interactiva tipo VS Code)
frame_resultados = tk.Frame(tabs_consola, bg=COLOR_EDITOR)
tabs_consola.add(frame_resultados, text="Resultados", image=img_resultado, compound=tk.LEFT)

consola_traza = tk.Text(frame_resultados, bg=P["editor"], fg=P["texto"], insertbackground=P["acento"],
                        selectbackground=P["seleccion"], borderwidth=0, highlightthickness=0, padx=12, pady=8,
                        font=('Consolas', 10), wrap="word", state="disabled")
scroll_traza = ttk.Scrollbar(frame_resultados, orient="vertical", command=consola_traza.yview)
consola_traza.configure(yscrollcommand=scroll_traza.set)
scroll_traza.pack(side=tk.RIGHT, fill=tk.Y)
consola_traza.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Estilos de texto de la terminal
consola_traza.tag_config("titulo", foreground=P["acento"])
consola_traza.tag_config("decl", foreground=P["ok"])
consola_traza.tag_config("error", foreground=P["error"])
consola_traza.tag_config("normal", foreground=P["texto"])
consola_traza.tag_config("ruta", foreground=P["ok"], font=('Consolas', 10, 'bold'))
consola_traza.tag_config("comando", foreground=P["acento"])
consola_traza.tag_config("prompt_in", foreground=P["info"])
consola_traza.tag_config("input_usuario", foreground=P["acento"], font=('Consolas', 10, 'bold'))
consola_traza.tag_config("info_fin", foreground=P["texto_suave"])

# Eventos de teclado para entrada interactiva dentro de Resultados
consola_traza.bind("<Return>", _terminal_on_enter)
consola_traza.bind("<KP_Enter>", _terminal_on_enter)
consola_traza.bind("<BackSpace>", _terminal_on_backspace)
consola_traza.bind("<Key>", _terminal_on_key)

# --- CONSOLA DE EJECUCIÓN EN LA TM (entradas IN y salidas OUT) ---
frame_ejecucion = tk.Frame(tabs_consola, bg=COLOR_EDITOR)
tabs_consola.add(frame_ejecucion, text="Ejecución TM", image=img_resultado, compound=tk.LEFT)
consola_ejecucion = tk.Text(frame_ejecucion, bg=P["editor"], fg=P["texto"], insertbackground=P["texto"],
                            selectbackground=P["seleccion"], borderwidth=0, highlightthickness=0, padx=12, pady=8,
                            font=('Consolas', 10), wrap="none")
scroll_ejecucion = ttk.Scrollbar(frame_ejecucion, orient="vertical", command=consola_ejecucion.yview)
consola_ejecucion.configure(yscrollcommand=scroll_ejecucion.set)
scroll_ejecucion.pack(side=tk.RIGHT, fill=tk.Y)
consola_ejecucion.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
consola_ejecucion.tag_config("titulo", foreground=P["acento"])
consola_ejecucion.tag_config("info", foreground=P["texto_suave"])
consola_ejecucion.tag_config("in", foreground=P["info"])
consola_ejecucion.tag_config("out", foreground=P["ok"])
consola_ejecucion.tag_config("error", foreground=P["error"])

# Doble clic en un error semántico -> el cursor salta a esa fila:columna del editor
consola_errores_semanticos.bind("<Double-1>", ir_a_error)

# ==========================================
# 6. FUNCIONES DE APOYO
# ==========================================
def actualizar_todo_local(txt, line_w):
    line_w.config(state="normal")
    line_w.delete("1.0", tk.END)
    
    metrica_lineas = txt.index('end-1c').split('.')[0]
    lineas = "\n".join(str(i) for i in range(1, int(metrica_lineas) + 1))
    
    line_w.insert("1.0", lineas)
    line_w.yview_moveto(txt.yview()[0])
    
    line_w.config(state="disabled")
    
    txt.tag_remove("active_line", "1.0", tk.END)
    txt.tag_add("active_line", f"{txt.index('insert').split('.')[0]}.0", f"{txt.index('insert').split('.')[0]}.end+1c")

def resetear_modificado():
    id_p = notebook_editor.select()
    if id_p:
        estados_modificados[id_p] = False
        n = notebook_editor.tab(id_p, "text")
        if n.endswith("*"):
            notebook_editor.tab(id_p, text=n.replace(" *", ""))

def actualizar_estado_cursor(event=None):
    editor = obtener_editor_actual()
    if editor:
        posicion = editor.index(tk.INSERT)
        linea, columna = posicion.split(".")
        total_lineas = int(editor.index("end-1c").split(".")[0])

        label_lineas.config(
            text=f"Línea: {linea} | Columna: {int(columna)+1} | Total líneas: {total_lineas}"
        )

# ==========================================
# 7. BARRA DE ESTADO (LÍNEAS Y COLUMNA)
# ==========================================
barra_estado = tk.Frame(root, bg=P["fondo"], height=26)
barra_estado.pack(side=tk.BOTTOM, fill=tk.X)
tk.Frame(root, bg=P["borde"], height=1).pack(side=tk.BOTTOM, fill=tk.X)

label_lineas = tk.Label(
    barra_estado,
    text="Líneas: 1 | Columna: 1",
    bg=P["fondo"],
    fg=P["texto_suave"],
    font=('Segoe UI', 9)
)

label_lineas.pack(side=tk.RIGHT, padx=14)

agregar_pestana("Archivo 1")
root.mainloop()