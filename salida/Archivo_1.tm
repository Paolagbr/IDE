* Compilación a código TM  |  programa fuente: Archivo_1
* Registros: pc=7  mp=6 (temporales)  gp=5 (variables)  ac=0  ac1=1
* variable base : float  ->  0(gp)
* variable altura : float  ->  1(gp)
* variable perimetro : float  ->  2(gp)
* variable area : float  ->  3(gp)
* Prelude estándar:
  0:     LD  6,0(0)	cargar maxaddress desde la ubicación 0
  1:     ST  0,0(0)	limpiar la ubicación 0
* Fin del prelude estándar.
* -> lectura de base
  2:     IN  0,0,0	leer base (float)
  3:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en base, que es float)
  4:    ADD  0,0,1	coerción int -> float
  5:     ST  0,0(5)	leer: guardar el valor en base
* <- lectura de base
* -> lectura de altura
  6:     IN  0,0,0	leer altura (float)
  7:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en altura, que es float)
  8:    ADD  0,0,1	coerción int -> float
  9:     ST  0,1(5)	leer: guardar el valor en altura
* <- lectura de altura
* -> asignación a perimetro
* -> op *
 10:    LDC  0,2(0)	cargar constante 2
 11:     ST  0,0(6)	op: guardar el operando izquierdo
* -> op +
 12:     LD  0,0(5)	cargar valor de base
 13:     ST  0,-1(6)	op: guardar el operando izquierdo
 14:     LD  0,1(5)	cargar valor de altura
 15:     LD  1,-1(6)	op: recuperar el operando izquierdo en ac1
 16:    ADD  0,1,0	op +
* <- op +
 17:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 18:    MUL  0,1,0	op *
* <- op *
 19:     ST  0,2(5)	asignar: guardar el valor en perimetro
* <- asignación a perimetro
* -> asignación a area
* -> op *
 20:     LD  0,0(5)	cargar valor de base
 21:     ST  0,0(6)	op: guardar el operando izquierdo
 22:     LD  0,1(5)	cargar valor de altura
 23:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 24:    MUL  0,1,0	op *
* <- op *
 25:     ST  0,3(5)	asignar: guardar el valor en area
* <- asignación a area
* -> escritura
 26:     LD  0,2(5)	cargar valor de perimetro
 27:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
 28:     LD  0,3(5)	cargar valor de area
 29:    OUT  0,0,0	escribir ac
* <- escritura
* Fin de la ejecución.
 30:   HALT  0,0,0
