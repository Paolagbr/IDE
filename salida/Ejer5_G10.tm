* Compilación a código TM  |  programa fuente: Ejer5_G10
* Registros: pc=7  mp=6 (temporales)  gp=5 (variables)  ac=0  ac1=1
* variable p1 : float  ->  0(gp)
* variable p2 : float  ->  1(gp)
* variable p3 : float  ->  2(gp)
* variable p4 : float  ->  3(gp)
* variable p5 : float  ->  4(gp)
* variable importe : float  ->  5(gp)
* variable recaudacionTotal : float  ->  6(gp)
* variable clave : int  ->  7(gp)
* variable cant : int  ->  8(gp)
* variable cant1 : int  ->  9(gp)
* variable cant2 : int  ->  10(gp)
* variable cant3 : int  ->  11(gp)
* variable cant4 : int  ->  12(gp)
* variable cant5 : int  ->  13(gp)
* Prelude estándar:
  0:     LD  6,0(0)	cargar maxaddress desde la ubicación 0
  1:     ST  0,0(0)	limpiar la ubicación 0
* Fin del prelude estándar.
* -> lectura de p1
  2:     IN  0,0,0	leer p1 (float)
  3:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en p1, que es float)
  4:    ADD  0,0,1	coerción int -> float
  5:     ST  0,0(5)	leer: guardar el valor en p1
* <- lectura de p1
* -> lectura de p2
  6:     IN  0,0,0	leer p2 (float)
  7:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en p2, que es float)
  8:    ADD  0,0,1	coerción int -> float
  9:     ST  0,1(5)	leer: guardar el valor en p2
* <- lectura de p2
* -> lectura de p3
 10:     IN  0,0,0	leer p3 (float)
 11:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en p3, que es float)
 12:    ADD  0,0,1	coerción int -> float
 13:     ST  0,2(5)	leer: guardar el valor en p3
* <- lectura de p3
* -> lectura de p4
 14:     IN  0,0,0	leer p4 (float)
 15:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en p4, que es float)
 16:    ADD  0,0,1	coerción int -> float
 17:     ST  0,3(5)	leer: guardar el valor en p4
* <- lectura de p4
* -> lectura de p5
 18:     IN  0,0,0	leer p5 (float)
 19:    LDC  1,0.0(0)	coerción: constante 0.0 (lo leído se guarda en p5, que es float)
 20:    ADD  0,0,1	coerción int -> float
 21:     ST  0,4(5)	leer: guardar el valor en p5
* <- lectura de p5
* -> asignación a cant1
 22:    LDC  0,0(0)	cargar constante 0
 23:     ST  0,9(5)	asignar: guardar el valor en cant1
* <- asignación a cant1
* -> asignación a cant2
 24:    LDC  0,0(0)	cargar constante 0
 25:     ST  0,10(5)	asignar: guardar el valor en cant2
* <- asignación a cant2
* -> asignación a cant3
 26:    LDC  0,0(0)	cargar constante 0
 27:     ST  0,11(5)	asignar: guardar el valor en cant3
* <- asignación a cant3
* -> asignación a cant4
 28:    LDC  0,0(0)	cargar constante 0
 29:     ST  0,12(5)	asignar: guardar el valor en cant4
* <- asignación a cant4
* -> asignación a cant5
 30:    LDC  0,0(0)	cargar constante 0
 31:     ST  0,13(5)	asignar: guardar el valor en cant5
* <- asignación a cant5
* -> asignación a recaudacionTotal
 32:    LDC  0,0.0(0)	cargar constante 0.0
 33:     ST  0,6(5)	asignar: guardar el valor en recaudacionTotal
* <- asignación a recaudacionTotal
* -> lectura de clave
 34:     IN  0,0,0	leer clave (int)
 35:     ST  0,7(5)	leer: guardar el valor en clave
* <- lectura de clave
* -> lectura de cant
 36:     IN  0,0,0	leer cant (int)
 37:     ST  0,8(5)	leer: guardar el valor en cant
* <- lectura de cant
* -> while
* -> op &&
* -> op !=
 38:     LD  0,7(5)	cargar valor de clave
 39:     ST  0,0(6)	op: guardar el operando izquierdo
* -> op - (unario)
 40:    LDC  0,1(0)	cargar constante 1
 41:    LDC  1,0(0)	cargar 0 en ac1
 42:    SUB  0,1,0	negación unaria: 0 - ac
* <- op - (unario)
 43:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 44:    SUB  0,1,0	op !=: izquierdo - derecho
 45:    JNE  0,2(7)	salto si es verdadero
 46:    LDC  0,0(0)	caso falso
 47:    LDA  7,1(7)	salto incondicional
 48:    LDC  0,1(0)	caso verdadero
* <- op !=
 49:     ST  0,0(6)	op: guardar el operando izquierdo
* -> op !=
 50:     LD  0,8(5)	cargar valor de cant
 51:     ST  0,-1(6)	op: guardar el operando izquierdo
* -> op - (unario)
 52:    LDC  0,1(0)	cargar constante 1
 53:    LDC  1,0(0)	cargar 0 en ac1
 54:    SUB  0,1,0	negación unaria: 0 - ac
* <- op - (unario)
 55:     LD  1,-1(6)	op: recuperar el operando izquierdo en ac1
 56:    SUB  0,1,0	op !=: izquierdo - derecho
 57:    JNE  0,2(7)	salto si es verdadero
 58:    LDC  0,0(0)	caso falso
 59:    LDA  7,1(7)	salto incondicional
 60:    LDC  0,1(0)	caso verdadero
* <- op !=
 61:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 62:    JEQ  1,1(7)	&&: operando izquierdo: si es 0 se queda en 0
 63:    LDC  1,1(0)	&&: operando izquierdo: distinto de 0 -> 1
 64:    JEQ  0,1(7)	&&: operando derecho: si es 0 se queda en 0
 65:    LDC  0,1(0)	&&: operando derecho: distinto de 0 -> 1
 66:    MUL  0,1,0	&&: 1 solo si ambos son 1
* <- op &&
 67:    JEQ  0,133(7)	while: si es falso, salir del ciclo
* while: el salto de salida se completa después
* -> asignación a importe
 68:    LDC  0,0.0(0)	cargar constante 0.0
 69:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> if
* -> op ==
 70:     LD  0,7(5)	cargar valor de clave
 71:     ST  0,0(6)	op: guardar el operando izquierdo
 72:    LDC  0,1(0)	cargar constante 1
 73:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 74:    SUB  0,1,0	op ==: izquierdo - derecho
 75:    JEQ  0,2(7)	salto si es verdadero
 76:    LDC  0,0(0)	caso falso
 77:    LDA  7,1(7)	salto incondicional
 78:    LDC  0,1(0)	caso verdadero
* <- op ==
 79:    JEQ  0,13(7)	if: si es falso, saltar a else
* if: el salto a else se completa después
* -> asignación a importe
* -> op *
 80:     LD  0,0(5)	cargar valor de p1
 81:     ST  0,0(6)	op: guardar el operando izquierdo
 82:     LD  0,8(5)	cargar valor de cant
 83:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 84:    MUL  0,1,0	op *
* <- op *
 85:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> asignación a cant1
* -> op +
 86:     LD  0,9(5)	cargar valor de cant1
 87:     ST  0,0(6)	op: guardar el operando izquierdo
 88:     LD  0,8(5)	cargar valor de cant
 89:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 90:    ADD  0,1,0	op +
* <- op +
 91:     ST  0,9(5)	asignar: guardar el valor en cant1
* <- asignación a cant1
 92:    LDA  7,91(7)	if: saltar al final
* if: el salto al final se completa después
* -> if
* -> op ==
 93:     LD  0,7(5)	cargar valor de clave
 94:     ST  0,0(6)	op: guardar el operando izquierdo
 95:    LDC  0,2(0)	cargar constante 2
 96:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
 97:    SUB  0,1,0	op ==: izquierdo - derecho
 98:    JEQ  0,2(7)	salto si es verdadero
 99:    LDC  0,0(0)	caso falso
100:    LDA  7,1(7)	salto incondicional
101:    LDC  0,1(0)	caso verdadero
* <- op ==
102:    JEQ  0,13(7)	if: si es falso, saltar a else
* if: el salto a else se completa después
* -> asignación a importe
* -> op *
103:     LD  0,1(5)	cargar valor de p2
104:     ST  0,0(6)	op: guardar el operando izquierdo
105:     LD  0,8(5)	cargar valor de cant
106:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
107:    MUL  0,1,0	op *
* <- op *
108:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> asignación a cant2
* -> op +
109:     LD  0,10(5)	cargar valor de cant2
110:     ST  0,0(6)	op: guardar el operando izquierdo
111:     LD  0,8(5)	cargar valor de cant
112:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
113:    ADD  0,1,0	op +
* <- op +
114:     ST  0,10(5)	asignar: guardar el valor en cant2
* <- asignación a cant2
115:    LDA  7,68(7)	if: saltar al final
* if: el salto al final se completa después
* -> if
* -> op ==
116:     LD  0,7(5)	cargar valor de clave
117:     ST  0,0(6)	op: guardar el operando izquierdo
118:    LDC  0,3(0)	cargar constante 3
119:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
120:    SUB  0,1,0	op ==: izquierdo - derecho
121:    JEQ  0,2(7)	salto si es verdadero
122:    LDC  0,0(0)	caso falso
123:    LDA  7,1(7)	salto incondicional
124:    LDC  0,1(0)	caso verdadero
* <- op ==
125:    JEQ  0,13(7)	if: si es falso, saltar a else
* if: el salto a else se completa después
* -> asignación a importe
* -> op *
126:     LD  0,2(5)	cargar valor de p3
127:     ST  0,0(6)	op: guardar el operando izquierdo
128:     LD  0,8(5)	cargar valor de cant
129:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
130:    MUL  0,1,0	op *
* <- op *
131:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> asignación a cant3
* -> op +
132:     LD  0,11(5)	cargar valor de cant3
133:     ST  0,0(6)	op: guardar el operando izquierdo
134:     LD  0,8(5)	cargar valor de cant
135:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
136:    ADD  0,1,0	op +
* <- op +
137:     ST  0,11(5)	asignar: guardar el valor en cant3
* <- asignación a cant3
138:    LDA  7,45(7)	if: saltar al final
* if: el salto al final se completa después
* -> if
* -> op ==
139:     LD  0,7(5)	cargar valor de clave
140:     ST  0,0(6)	op: guardar el operando izquierdo
141:    LDC  0,4(0)	cargar constante 4
142:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
143:    SUB  0,1,0	op ==: izquierdo - derecho
144:    JEQ  0,2(7)	salto si es verdadero
145:    LDC  0,0(0)	caso falso
146:    LDA  7,1(7)	salto incondicional
147:    LDC  0,1(0)	caso verdadero
* <- op ==
148:    JEQ  0,13(7)	if: si es falso, saltar a else
* if: el salto a else se completa después
* -> asignación a importe
* -> op *
149:     LD  0,3(5)	cargar valor de p4
150:     ST  0,0(6)	op: guardar el operando izquierdo
151:     LD  0,8(5)	cargar valor de cant
152:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
153:    MUL  0,1,0	op *
* <- op *
154:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> asignación a cant4
* -> op +
155:     LD  0,12(5)	cargar valor de cant4
156:     ST  0,0(6)	op: guardar el operando izquierdo
157:     LD  0,8(5)	cargar valor de cant
158:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
159:    ADD  0,1,0	op +
* <- op +
160:     ST  0,12(5)	asignar: guardar el valor en cant4
* <- asignación a cant4
161:    LDA  7,22(7)	if: saltar al final
* if: el salto al final se completa después
* -> if
* -> op ==
162:     LD  0,7(5)	cargar valor de clave
163:     ST  0,0(6)	op: guardar el operando izquierdo
164:    LDC  0,5(0)	cargar constante 5
165:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
166:    SUB  0,1,0	op ==: izquierdo - derecho
167:    JEQ  0,2(7)	salto si es verdadero
168:    LDC  0,0(0)	caso falso
169:    LDA  7,1(7)	salto incondicional
170:    LDC  0,1(0)	caso verdadero
* <- op ==
171:    JEQ  0,12(7)	if: si es falso, saltar al final
* if: el salto a else se completa después
* -> asignación a importe
* -> op *
172:     LD  0,4(5)	cargar valor de p5
173:     ST  0,0(6)	op: guardar el operando izquierdo
174:     LD  0,8(5)	cargar valor de cant
175:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
176:    MUL  0,1,0	op *
* <- op *
177:     ST  0,5(5)	asignar: guardar el valor en importe
* <- asignación a importe
* -> asignación a cant5
* -> op +
178:     LD  0,13(5)	cargar valor de cant5
179:     ST  0,0(6)	op: guardar el operando izquierdo
180:     LD  0,8(5)	cargar valor de cant
181:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
182:    ADD  0,1,0	op +
* <- op +
183:     ST  0,13(5)	asignar: guardar el valor en cant5
* <- asignación a cant5
* <- if
* <- if
* <- if
* <- if
* <- if
* -> asignación a recaudacionTotal
* -> op +
184:     LD  0,6(5)	cargar valor de recaudacionTotal
185:     ST  0,0(6)	op: guardar el operando izquierdo
186:     LD  0,5(5)	cargar valor de importe
187:     LD  1,0(6)	op: recuperar el operando izquierdo en ac1
188:    ADD  0,1,0	op +
* <- op +
189:     ST  0,6(5)	asignar: guardar el valor en recaudacionTotal
* <- asignación a recaudacionTotal
* -> escritura
190:     LD  0,7(5)	cargar valor de clave
191:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
192:     LD  0,8(5)	cargar valor de cant
193:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
194:     LD  0,5(5)	cargar valor de importe
195:    OUT  0,0,0	escribir ac
* <- escritura
* -> lectura de clave
196:     IN  0,0,0	leer clave (int)
197:     ST  0,7(5)	leer: guardar el valor en clave
* <- lectura de clave
* -> lectura de cant
198:     IN  0,0,0	leer cant (int)
199:     ST  0,8(5)	leer: guardar el valor en cant
* <- lectura de cant
200:    LDA  7,-163(7)	while: volver a evaluar la condición
* <- while
* -> escritura
201:     LD  0,9(5)	cargar valor de cant1
202:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
203:     LD  0,10(5)	cargar valor de cant2
204:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
205:     LD  0,11(5)	cargar valor de cant3
206:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
207:     LD  0,12(5)	cargar valor de cant4
208:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
209:     LD  0,13(5)	cargar valor de cant5
210:    OUT  0,0,0	escribir ac
* <- escritura
* -> escritura
211:     LD  0,6(5)	cargar valor de recaudacionTotal
212:    OUT  0,0,0	escribir ac
* <- escritura
* Fin de la ejecución.
213:   HALT  0,0,0
