# Guion de lectura · Exposición Distribución Exponencial y de Pareto

**Materia:** Estadística · UTP 2026  
**Expositores:** Mariano Alejandro Orrego Zapata y Felipe Ladino  
**Reparto sugerido:** Diapositivas 1 a 8 (Mariano) · Diapositivas 9 a 17 (Felipe) *(pueden ajustarlo como prefieran; todas las diapositivas están listas para leerse en voz alta de corrido).* 

---

## Diapositiva 01 (Mariano)
**Qué se ve en pantalla:** Portada: título, nombres (Mariano Alejandro Orrego Zapata y Felipe Ladino) y gráfica comparando la curva azul (Exponencial) con la naranja (Pareto).

**Lo que dices:**

Buenas tardes a todos, profe y compañeros. Hoy con Felipe les vamos a exponer dos distribuciones continuas de probabilidad que se usan muchísimo en estadística aplicada: la distribución Exponencial y la distribución de Pareto.

Antes de entrar en fórmulas, miren un segundo la gráfica de la derecha porque ahí ya está la idea principal de toda la charla. Las dos curvas son positivas y caen hacia la derecha, pero fíjense en la cola: la azul, que es la Exponencial, baja rápido y se pega casi a cero muy pronto; en cambio la naranja, que es la de Pareto, cae mucho más despacio. Eso quiere decir que en Pareto los valores muy grandes o extremos siguen teniendo una probabilidad importante, mientras que en la Exponencial casi no ocurren.

---

## Diapositiva 02 (Mariano)
**Qué se ve en pantalla:** Mapa en 4 puntos: Exponencial, Pareto, puente matemático entre ambas, y comparación con aplicaciones.

**Lo que dices:**

La exposición está organizada en cuatro partes bien concretas. Primero arranco yo explicando qué es la distribución Exponencial, sus fórmulas, su propiedad más famosa que es la falta de memoria, y resolvemos un ejercicio completo paso a paso.

Después sigue Felipe con la distribución de Pareto: de dónde sale, qué significa eso de la cola pesada y la regla 80/20, por qué a veces ni siquiera tiene varianza finita, y otro ejercicio resuelto paso a paso.

Al final conectamos las dos distribuciones con una transformación matemática exacta, comparamos qué pasa en los extremos cuando ambas tienen la misma media, y cerramos con sus aplicaciones reales.

---

## Diapositiva 03 (Mariano)
**Qué se ve en pantalla:** Portadilla de la Parte 1: Distribución Exponencial.

**Lo que dices:**

Arranquemos entonces con la primera parte: la distribución Exponencial.

---

## Diapositiva 04 (Mariano)
**Qué se ve en pantalla:** Definición completa de la distribución Exponencial, significado de λ, vínculo con Poisson y línea de tiempo abajo.

**Lo que dices:**

¿Qué es exactamente la distribución Exponencial? Es una distribución de probabilidad continua que nos sirve para modelar tiempos de espera: o cuánto falta hasta que pase un evento, o cuánto tiempo pasa entre un evento y el siguiente.

Solo trabaja con valores mayores o iguales a cero, porque obviamente un tiempo no puede ser negativo, y todo depende de un solo parámetro: lambda (λ), que es la tasa promedio de eventos por unidad de tiempo. Por ejemplo, si a una cafetería llegan en promedio 6 clientes por hora, esa es nuestra tasa λ.

Miren la línea de tiempo de abajo para que quede súper claro cómo se conecta con Poisson, que ya vimos en clase: mientras Poisson es discreta y cuenta cuántos eventos pasaron en un intervalo, la Exponencial es continua y mide cada huequito de tiempo X₁, X₂, X₃ entre evento y evento. Son básicamente dos caras del mismo proceso.

---

## Diapositiva 05 (Mariano)
**Qué se ve en pantalla:** A la izquierda las cuatro funciones (PDF, CDF, Supervivencia y Riesgo h(x) = λ). A la derecha las gráficas de densidad y acumulada para λ = 0.5, 1 y 2.

**Lo que dices:**

Aquí tenemos las cuatro funciones con las que uno trabaja en la práctica.

La primera es la densidad, f(x) = λ por e a la menos λx. Si miran la gráfica superior derecha, entre más grande es λ, más alta arranca la curva en cero y más rápido cae. Tiene todo el sentido: si los eventos ocurren con más frecuencia, lo más normal es esperar muy poquito entre uno y otro.

La segunda es la acumulada, F(x) = 1 menos e a la menos λx, que nos da directamente la probabilidad de esperar a lo sumo x. Un dato curioso que se ve en la gráfica de abajo con la línea punteada: sin importar cuánto valga λ, la probabilidad de que el tiempo sea menor que la media siempre es 63.2%.

La tercera es la función de supervivencia, S(x) = e a la menos λx, que nos ahorra pasos cuando nos piden la probabilidad de esperar más de x. Y la cuarta es la tasa de riesgo, h(x) = f(x)/S(x), que siempre da λ constante. Eso significa que el sistema no envejece ni se desgasta.

---

## Diapositiva 06 (Mariano)
**Qué se ve en pantalla:** Arriba los cuatro momentos (media, varianza, mediana, asimetría y curtosis). Abajo la fórmula de falta de memoria y su demostración visual.

**Lo que dices:**

Arriba resumimos las medidas principales de la Exponencial. La media es 1 sobre λ, y fíjense en un detalle particular: la desviación estándar también vale 1 sobre λ, o sea que siempre coincide con la media. Además la mediana siempre está por debajo de la media porque la cola derecha jala el promedio hacia arriba.

Ahora, abajo está la propiedad más importante de todas: la falta de memoria. Matemáticamente dice que la probabilidad de esperar más de s + t, sabiendo que ya esperamos s, es exactamente igual a la probabilidad de esperar más de t desde cero. Al hacer el cociente, el término e a la menos λs se cancela.

En la gráfica de la derecha se ve súper claro: si cortamos la curva azul en s y reescalamos la cola que queda para que vuelva a sumar 1, nos aparece la curva punteada naranja, que es idéntica a la curva original arrancando desde cero. En palabras sencillas, al proceso no le importa cuánto tiempo llevas esperando. Y es la única distribución continua que hace esto.

---

## Diapositiva 07 (Mariano)
**Qué se ve en pantalla:** Ejercicio práctico de soporte técnico (μ = 10 min): pasos 1, 2 y 3 resueltos a la izquierda y gráfica con áreas sombreadas a la derecha.

**Lo que dices:**

Aterricemos esto con un ejercicio completo paso a paso. Supongamos que a una mesa de soporte técnico llegan llamadas con un tiempo promedio entre llegadas de 10 minutos, y nos piden cuatro cálculos.

En el paso 1 sacamos el parámetro λ. Como la media μ es 1 sobre λ y vale 10 minutos, despejamos y nos da λ = 0.1 llamadas por minuto. Ojo que este paso es clave: si meten el 10 directo en la fórmula en lugar de 0.1, todo el ejercicio queda mal.

En el paso 2 nos piden la probabilidad de esperar 5 minutos o menos. Ahí aplicamos la acumulada: 1 menos e elevado a menos 0.1 por 5, o sea 1 menos e a la menos 0.5, que nos da 0.3935, es decir 39.35%. Es el área azul que ven a la izquierda en la gráfica.

En el paso 3 nos piden esperar más de 15 minutos. Aplicamos directo supervivencia: e a la menos 0.1 por 15, igual a e a la menos 1.5, que da 22.31%. Ese es el pedazo naranja en la cola derecha.

---

## Diapositiva 08 (Mariano)
**Qué se ve en pantalla:** Pasos 4 y 5 del ejercicio de soporte técnico: falta de memoria (60.65%) y mediana (6.93 min vs media de 10 min) con gráfica a la derecha.

**Lo que dices:**

Seguimos con el paso 4, que es el típico inciso de parcial: si ya pasaron 10 minutos sin ninguna llamada, ¿cuál es la probabilidad de esperar más de 15 minutos en total?

Si lo hacemos por la definición de probabilidad condicional, dividimos P(X > 15) sobre P(X > 10), o sea e a la menos 1.5 sobre e a la menos 1, que nos deja e a la menos 0.5, aproximadamente 60.65%. Pero con la propiedad de falta de memoria ni siquiera teníamos que dividir: si ya pasaron 10 minutos y queremos superar los 15, simplemente faltan 5 minutos más, así que es directo P(X > 5). En la gráfica se ve cómo la curva punteada naranja arranca de nuevo en 10.

Y en el paso 5 sacamos la mediana igualando la acumulada a 0.5: nos da ln(2) sobre 0.1, o sea 6.93 minutos. Eso quiere decir que la mitad de las llamadas llegan antes de 7 minutos, aunque el promedio sea 10, porque de vez en cuando hay esperas largas que suben el promedio. Con esto le doy paso a Felipe para que nos explique la distribución de Pareto.

---

## Diapositiva 09 (Felipe)
**Qué se ve en pantalla:** Portadilla de la Parte 2: Distribución de Pareto.

**Lo que dices:**

Gracias Mariano. Ahora pasamos a la segunda parte de la exposición: la distribución de Pareto, que nos cambia por completo la lógica porque aquí entramos al mundo de las colas pesadas y los valores extremos.

---

## Diapositiva 10 (Felipe)
**Qué se ve en pantalla:** Definición clara de la distribución de Pareto, sus dos parámetros (x_m y α) y a la derecha la curva de Lorenz mostrando la regla 80/20.

**Lo que dices:**

¿Qué es la distribución de Pareto? Es una distribución continua de tipo ley de potencia que modela cantidades positivas por encima de un valor mínimo x_m, en fenómenos donde unos pocos casos concentran la gran mayoría del total.

Nació en 1896 cuando el economista italiano Vilfredo Pareto analizó la distribución de la riqueza en Italia y notó que alrededor del 80% de las tierras estaban en manos del 20% de la población.

A diferencia de la Exponencial, Pareto tiene dos parámetros: x_m, que fija el piso o mínimo desde donde arrancan los datos, y alfa (α), que es el parámetro de forma. Ojo con cómo se lee α: entre más pequeño sea α, más pesada es la cola y más desigual es el sistema.

Miren la curva de Lorenz a la derecha: la línea punteada sería igualdad perfecta. A medida que bajamos α de 3 a 1.5 y luego a 1.161, la curva se hunde más hacia la esquina inferior derecha. Exactamente en α = 1.161 pasa por el punto (80%, 20%), es decir, el 80% inferior acumula solo el 20% del total, mientras que el 20% superior concentra el 80%.

---

## Diapositiva 11 (Felipe)
**Qué se ve en pantalla:** A la izquierda las cuatro funciones de Pareto (densidad, acumulada, supervivencia log-log y riesgo decreciente). A la derecha densidad y gráfica log-log.

**Lo que dices:**

Veamos ahora las funciones matemáticas de Pareto y comparémoslas con las de la Exponencial.

La densidad es α por x_m a la α sobre x elevado a α + 1. Como la variable x está en el denominador elevada a una potencia, la caída es mucho más lenta que una exponencial negativa.

La acumulada es 1 menos (x_m sobre x) a la α, y la supervivencia es simplemente (x_m sobre x) a la α. Y miren lo útil que es esto en análisis de datos: si sacamos logaritmo natural a ambos lados de la supervivencia, nos queda una ecuación lineal con pendiente menos α. Por eso, en la gráfica de abajo a la derecha, cuando pasamos los ejes a escala log-log, las tres curvas de Pareto se vuelven líneas rectas perfectas. Si uno grafica datos reales en escala log-log y salen en línea recta, es la señal clásica de que siguen una ley de Pareto.

Por último, noten que la función de riesgo h(x) = α / x ya no es constante, sino decreciente. Mientras más alto ha llegado un valor, menos rápido decae su probabilidad relativa.

---

## Diapositiva 12 (Felipe)
**Qué se ve en pantalla:** Fórmulas de media, varianza y mediana de Pareto arriba, y abajo los tres regímenes de α (0 < α ≤ 1, 1 < α ≤ 2, α > 2).

**Lo que dices:**

Esta diapositiva muestra algo que sorprende mucho cuando uno viene de estudiar la Normal o la Exponencial: en Pareto los momentos no siempre existen.

En general, el momento de orden k solo es finito si α es mayor que k. Eso divide el comportamiento en tres zonas clarísimas:

Primera zona, cuando α está entre 0 y 1: ni siquiera existe la media. Si ustedes sacan promedios de una muestra cada vez más grande, el promedio sigue saltando hacia arriba cada vez que aparece un dato extremo y nunca converge.

Segunda zona, entre 1 y 2: aquí ya existe la media, pero la varianza es infinita. Ojo que justo en este rango cae el principio 80/20 con α = 1.161. Eso implica que calcular desviaciones estándar clásicas sobre esos datos es engañoso.

Y tercera zona, cuando α es mayor que 2: ahí ya tenemos media y varianza finitas. Por eso en la práctica, cuando trabajamos con datos de cola pesada, la mediana, que siempre existe para cualquier α positivo, suele ser mucho más confiable que el promedio.

---

## Diapositiva 13 (Felipe)
**Qué se ve en pantalla:** Ejercicio práctico de seguros (x_m = 10 millones, α = 2.5): pasos 1, 2 y 3 con densidad sombreada a la derecha.

**Lo que dices:**

Ahora resolvamos un ejercicio de Pareto paso a paso, tomado de un caso real de seguros. Imaginemos que una aseguradora solo cubre siniestros graves por encima de un deducible de 10 millones, y el monto de esos reclamos sigue una Pareto con x_m = 10 y α = 2.5.

Paso 1: antes de sacar fórmulas a ciegas, verificamos el valor de α. Como 2.5 es mayor que 2, sí existen la media y la varianza. Reemplazamos en la fórmula de la media: 2.5 por 10 dividido 2.5 menos 1, es decir 25 sobre 1.5, que nos da 16.67 millones en promedio.

Paso 2: sacamos la desviación estándar reemplazando en la varianza. Nos da raíz de 222.22, aproximadamente 14.91 millones. Miren que la variabilidad es casi tan grande como la media.

Paso 3: queremos saber qué probabilidad hay de que un siniestro supere los 20 millones. Usamos la función de supervivencia: (10 sobre 20) elevado a 2.5, o sea 0.5 a la 2.5, que nos da 0.1768. Es decir, el 17.68% de los reclamos graves superan los 20 millones, que es toda el área naranja de la gráfica.

---

## Diapositiva 14 (Felipe)
**Qué se ve en pantalla:** Pasos 4 y 5 del ejercicio de Pareto: despeje completo del percentil 95 (33.14 M), deducción exacta de la regla 80/20 (α ≈ 1.161) y gráfica de la función acumulada a la derecha.

**Lo que dices:**

Terminamos el ejercicio con el paso 4: ¿cuál es el percentil 95? En seguros esto se conoce como el Valor en Riesgo, porque te dice qué monto cubre el 95% de los reclamos y deja solo el 5% más extremo por fuera.

Para hallarlo, igualamos la acumulada a 0.95. Eso equivale a decir que (10 sobre x) elevado a 2.5 es igual a 0.05. Despejando x, nos queda 10 por 0.05 elevado a menos 1 sobre 2.5, es decir 10 por 20 a la 0.4, que da 33.14 millones. En la gráfica acumulada de la derecha ven los dos puntos clave: la mediana está en apenas 13.2 millones, pero el percentil 95 ya salta hasta 33.14 millones.

Y como cierre en el paso 5 les dejamos la demostración rápida de la regla 80/20: en una Pareto con α > 1, el top p de la población concentra p elevado a 1 menos 1/α del total. Si reemplazamos p = 0.20 y queremos que eso dé 0.80, al despejar con logaritmos sale exactamente α = ln(5)/ln(4) ≈ 1.161. Así que el 80/20 no es un número mágico, es un caso particular de la fórmula.

---

## Diapositiva 15 (Mariano)
**Qué se ve en pantalla:** Teorema de equivalencia X ~ Exp(α) ⇔ Y = x_m·e^X ~ Pareto(x_m, α), demostración por CDF, estimador MLE y gráficas lado a lado.

**Lo que dices:**

Aquí viene probablemente la conexión más elegante de todo el tema, y es por qué estas dos distribuciones se suelen estudiar juntas: matemáticamente son transformaciones exactas la una de la otra.

Si tomamos una variable X con distribución Exponencial de parámetro α, y la metemos dentro de una exponencial real multiplicada por x_m, es decir Y = x_m por e elevado a X, el resultado Y sigue exactamente una distribución de Pareto. Y al revés: si tienes datos de Pareto y les sacas logaritmo natural, los vuelves una Exponencial.

La demostración sale en una sola línea despejando la acumulada, como ven a la izquierda. Y lo mejor es su uso práctico: por ejemplo, para estimar α a partir de datos reales por máxima verosimilitud, no hace falta complicarse; simplemente sacamos los logaritmos de los datos y calculamos el inverso del promedio, igual que en la Exponencial.

En las gráficas de la derecha ven qué pasa geométricamente: la misma probabilidad del 13.53% que en la Exponencial está desde 1 en adelante, al aplicar e^X se estira desde e ≈ 2.72 hacia una cola muchísimo más larga.

---

## Diapositiva 16 (Felipe)
**Qué se ve en pantalla:** Gráficas semi-log y log-log comparando Exp(0.5) y Pareto(1, 2) con igual media μ = 2, y tabla derecha con multiplicadores 55× y 303 000×.

**Lo que dices:**

Para que se vea el impacto real de confundir un modelo con otro, pusimos a competir una Exponencial y una Pareto ajustadas para tener exactamente la misma media: μ = 2.

Si miran la tabla de la derecha, en valores pequeños como x = 5 incluso la Exponencial tiene un poquito más de probabilidad por encima. Pero a partir del cruce en x ≈ 8.6 la historia cambia por completo.

En x = 20, un evento extremo bajo Pareto es 55 veces más probable que bajo Exponencial. Y si nos vamos a x = 40, en la Exponencial es prácticamente imposible (2 por 10 a la menos 7 por ciento), mientras que en Pareto sigue siendo más de 300 mil veces más probable.

En las gráficas de la izquierda se entiende de golpe el porqué: en escala semi-log la Exponencial baja en línea recta hacia abajo, mientras que en escala log-log la que baja en línea recta es Pareto y la Exponencial se desploma. El mensaje práctico es claro: que dos distribuciones tengan el mismo promedio no quiere decir que tengan el mismo riesgo en los extremos.

---

## Diapositiva 17 (Mariano / Felipe)
**Qué se ve en pantalla:** Tabla comparativa final (5 criterios), aplicaciones reales de ambas distribuciones, referencias bibliográficas y cierre.

**Lo que dices:**

Para cerrar, aquí dejamos el resumen cara a cara de las dos distribuciones.

Si lo resumimos en una regla práctica para cualquier problema de ingeniería o estadística: usen la Exponencial cuando estén midiendo tiempos entre eventos independientes a tasa constante, sin memoria y sin extremos desproporcionados, como en teoría de colas, atención al cliente o fallas aleatorias de electrónica. Y usen Pareto cuando el fenómeno esté dominado por desigualdad o valores extremos que siguen una ley de potencia, como en seguros, finanzas, tráfico de internet o distribución de ingresos.

Y si tienen un conjunto de datos reales y dudan entre las dos, recuerden la prueba rápida de la última fila: grafiquen la supervivencia en escala semi-log y en escala log-log; la que se alinee en una recta les dice de inmediato qué modelo corresponde.

Ahí abajo quedan las referencias bibliográficas que usamos. Muchas gracias a todos por la atención, y si tienen alguna pregunta o duda con los ejercicios, con mucho gusto la resolvemos.

---
