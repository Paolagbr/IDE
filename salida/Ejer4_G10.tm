* Compilación a código TM  |  programa fuente: Ejer4_G10
* Registros: pc=7  mp=6 (temporales)  gp=5 (variables)  ac=0  ac1=1
* variable n : int  ->  0(gp)
* variable num : int  ->  1(gp)
* variable divisor : int  ->  2(gp)
* variable suma : int  ->  3(gp)
* variable cociente : int  ->  4(gp)
* variable residuo : int  ->  5(gp)
* Prelude estándar:
  0:     LD  6,0(0)	cargar maxaddress desde la ubicación 0
  1:     ST  0,0(0)	limpiar la ubicación 0
* Fin del prelude estándar.
* -> lectura de n
  2:     IN  0,0,0	leer n (int)
  3:     ST  0,0(5)	leer: guardar el valor en n
* <- lectura de n
* -> asignación a num
  4:    LDC  0,2(0)	cargar constante 2
  5:     ST  0,1(5)	asignar: guardar el valor en num
* <- asignación a num
* -> while
* -> op <=
  6:     LD  0,1(5)	cargar valor de num
  7:     ST  0,0(6)	op: guardar el operando izquierdo
  8:     LD  0,0(5)	cargar valor de n
  9:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 10:    SUB  0,1,0	op <=: izquierdo - derecho
 11:    JLE  0,2(7)	salto si es verdadero
 12:    LDC  0,0(0)	caso falso
 13:    LDA  7,1(7)	salto incondicional
 14:    LDC  0,1(0)	caso verdadero
* <- op <=
 15:    JEQ  0,92(7)	while: si es falso, salir del ciclo
* while: el salto de salida se completa después
* -> asignación a suma
 16:    LDC  0,1(0)	cargar constante 1
 17:     ST  0,3(5)	asignar: guardar el valor en suma
* <- asignación a suma
* -> asignación a divisor
 18:    LDC  0,2(0)	cargar constante 2
 19:     ST  0,2(5)	asignar: guardar el valor en divisor
* <- asignación a divisor
* -> while
* -> op <=
* -> op *
 20:     LD  0,2(5)	cargar valor de divisor
 21:     ST  0,0(6)	op: guardar el operando izquierdo
 22:     LD  0,2(5)	cargar valor de divisor
 23:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 24:    MUL  0,1,0	op *
* <- op *
 25:     ST  0,0(6)	op: guardar el operando izquierdo
 26:     LD  0,1(5)	cargar valor de num
 27:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 28:    SUB  0,1,0	op <=: izquierdo - derecho
 29:    JLE  0,2(7)	salto si es verdadero
 30:    LDC  0,0(0)	caso falso
 31:    LDA  7,1(7)	salto incondicional
 32:    LDC  0,1(0)	caso verdadero
* <- op <=
 33:    JEQ  0,55(7)	while: si es falso, salir del ciclo
* while: el salto de salida se completa después
* -> asignación a cociente
* -> op /
 34:     LD  0,1(5)	cargar valor de num
 35:     ST  0,0(6)	op: guardar el operando izquierdo
 36:     LD  0,2(5)	cargar valor de divisor
 37:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 38:    DIV  0,1,0	op /
* <- op /
 39:     ST  0,4(5)	asignar: guardar el valor en cociente
* <- asignación a cociente
* -> asignación a residuo
* -> op -
 40:     LD  0,1(5)	cargar valor de num
 41:     ST  0,0(6)	op: guardar el operando izquierdo
* -> op *
 42:     LD  0,4(5)	cargar valor de cociente
 43:     ST  0,-1(6)	op: guardar el operando izquierdo
 44:     LD  0,2(5)	cargar valor de divisor
 45:     LD  1,-1(6)	op: recuperar el operando izquierdo en ac1
 46:    MUL  0,1,0	op *
* <- op *
 47:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 48:    SUB  0,1,0	op -
* <- op -
 49:     ST  0,5(5)	asignar: guardar el valor en residuo
* <- asignación a residuo
* -> if
* -> op ==
 50:     LD  0,5(5)	cargar valor de residuo
 51:     ST  0,0(6)	op: guardar el operando izquierdo
 52:    LDC  0,0(0)	cargar constante 0
 53:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 54:    SUB  0,1,0	op ==: izquierdo - derecho
 55:    JEQ  0,2(7)	salto si es verdadero
 56:    LDC  0,0(0)	caso falso
 57:    LDA  7,1(7)	salto incondicional
 58:    LDC  0,1(0)	caso verdadero
* <- op ==
 59:    JEQ  0,22(7)	if: si es falso, saltar al final
* if: el salto a else se completa después
* -> asignación a suma
* -> op +
 60:     LD  0,3(5)	cargar valor de suma
 61:     ST  0,0(6)	op: guardar el operando izquierdo
 62:     LD  0,2(5)	cargar valor de divisor
 63:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 64:    ADD  0,1,0	op +
* <- op +
 65:     ST  0,3(5)	asignar: guardar el valor en suma
* <- asignación a suma
* -> if
* -> op !=
 66:     LD  0,2(5)	cargar valor de divisor
 67:     ST  0,0(6)	op: guardar el operando izquierdo
 68:     LD  0,4(5)	cargar valor de cociente
 69:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 70:    SUB  0,1,0	op !=: izquierdo - derecho
 71:    JNE  0,2(7)	salto si es verdadero
 72:    LDC  0,0(0)	caso falso
 73:    LDA  7,1(7)	salto incondicional
 74:    LDC  0,1(0)	caso verdadero
* <- op !=
 75:    JEQ  0,6(7)	if: si es falso, saltar al final
* if: el salto a else se completa después
* -> asignación a suma
* -> op +
 76:     LD  0,3(5)	cargar valor de suma
 77:     ST  0,0(6)	op: guardar el operando izquierdo
 78:     LD  0,4(5)	cargar valor de cociente
 79:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 80:    ADD  0,1,0	op +
* <- op +
 81:     ST  0,3(5)	asignar: guardar el valor en suma
* <- asignación a suma
* <- if
* <- if
* -> asignación a divisor
* -> op +
 82:     LD  0,2(5)	cargar valor de divisor
 83:     ST  0,0(6)	op: guardar el operando izquierdo
 84:    LDC  0,1(0)	cargar constante 1
 85:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 86:    ADD  0,1,0	op +
* <- op +
 87:     ST  0,2(5)	asignar: guardar el valor en divisor
* <- asignación a divisor
 88:    LDA  7,-69(7)	while: volver a evaluar la condición
* <- while
* -> if
* -> op ==
 89:     LD  0,3(5)	cargar valor de suma
 90:     ST  0,0(6)	op: guardar el operando izquierdo
 91:     LD  0,1(5)	cargar valor de num
 92:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 93:    SUB  0,1,0	op ==: izquierdo - derecho
 94:    JEQ  0,2(7)	salto si es verdadero
 95:    LDC  0,0(0)	caso falso
 96:    LDA  7,1(7)	salto incondicional
 97:    LDC  0,1(0)	caso verdadero
* <- op ==
 98:    JEQ  0,2(7)	if: si es falso, saltar al final
* if: el salto a else se completa después
* -> escritura
 99:     LD  0,1(5)	cargar valor de num
100:    OUT  0,0,0	escribir ac
* <- escritura
* <- if
* -> asignación a num
* -> op +
101:     LD  0,1(5)	cargar valor de num
102:     ST  0,0(6)	op: guardar el operando izquierdo
103:    LDC  0,1(0)	cargar constante 1
104:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
105:    ADD  0,1,0	op +
* <- op +
106:     ST  0,1(5)	asignar: guardar el valor en num
* <- asignación a num
107:    LDA  7,-102(7)	while: volver a evaluar la condición
* <- while
* Fin de la ejecución.
108:   HALT  0,0,0
