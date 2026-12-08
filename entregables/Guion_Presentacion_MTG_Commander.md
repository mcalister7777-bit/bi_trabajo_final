# 🎤 Guion de Exposición Oral — Caso de Negocio: Magic Commander Competitivo (cEDH)

**Archivo de presentación:** `dashboard/presentacion_interactiva.html`  
**Duración objetivo:** 10 minutos + ronda de preguntas  
**Audiencia / Rol:** Comité directivo / dueños o inversionistas de una tienda especializada TCG (WPN) y jurado académico de Business Intelligence.

---

## 💡 Controles Rápidos Durante la Exposición
- **`←` / `→` o `Espacio`**: Avanzar o retroceder diapositiva.
- **`F`**: Activar / salir de pantalla completa.
- **`N`**: Mostrar u ocultar el panel inferior de notas del orador dentro de la presentación.
- **Botón `📊 Dashboard Completo`**: Abre `dashboard/index.html` por si en las preguntas piden explorar filtros adicionales en vivo.

---

## ⏱️ Guion Diapositiva por Diapositiva

### 1. Portada — El Gancho (0:00 – 0:45)
> "Buenas tardes/noches. Imaginen que son dueños o inversionistas de una tienda de juegos de mesa y cartas coleccionables (TCG). Cuando ven que un mazo competitivo de *Magic: Commander* cuesta en promedio **$7,172 dólares**, la primera reacción es pensar: *'Esto es un nicho inaccesible, nadie va a comprar esto en mi tienda'*.
>
> Hoy, analizando **586 mazos reales de 60 torneos** —que suman **$4.13 millones de dólares** en demanda real— les vamos a demostrar exactamente lo contrario: por qué Commander Competitivo es el motor de tráfico, rotación de inventario y recompra más rentable para una tienda."

---

### 2. ¿Qué es MTG y por qué impulsa ventas en tienda? (0:45 – 1:45)
> "Para poner en contexto: *Magic: The Gathering* es el TCG más longevo del mundo, generando más de mil millones de dólares al año. Y *Commander* es su formato estrella: mesas presenciales de **4 jugadores** con mazos de **100 cartas únicas** liderados por un Comandante.
>
> Para una tienda física esto tiene tres ventajas comerciales clave:
> 1. Obliga a ir al local a jugar en comunidad, generando venta recurrente de entradas, bebidas, micas protectoras (*sleeves*) y cajas (*deckboxes*).
> 2. Al exigir 100 cartas distintas, impulsa la compra continua de cartas individuales (*singles*), que son el producto de mayor margen bruto del sector.
> 3. Como ven en el gráfico inferior, **los torneos locales de menos de 32 jugadores** son los que realmente sostienen el volumen del ecosistema."

---

### 3. Precios Reales de Mostrador — Rigor de Datos / Sprint 1 (1:45 – 2:30)
> "Antes de invertir capital en inventario, necesitamos datos confiables. En nuestro Sprint 1 de calidad de datos detectamos un problema crítico en las APIs públicas como Scryfall: para **110 cartas icónicas**, devolvían precios de ediciones digitales (MTGO) de **$0 dólares** cuando en cartón físico cuestan cientos o miles de dólares. Si una tienda valora su stock con ese sesgo, pierde dinero.
>
> Aplicamos un parche automatizado sobre impresiones físicas reales (`game:paper`), normalizamos cartas dobles (`//`) y logramos **100% de cobertura real sobre 4,077 cartas únicas** y **57,285 líneas carta-mazo**."

---

### 4. Las 4 Preguntas de Inversión — Storyboard Comercial (2:30 – 3:15)
* **Acción en pantalla:** Señalar las 4 tarjetas y al terminar hacer clic en la primera tarjeta (*Pregunta 1 • Hipótesis H1*) para saltar al Slide 5.
> "Con datos limpios de mostrador, estructuramos el Sprint 2 en torno a las **4 grandes preguntas** que se haría cualquier inversionista TCG antes de comprometer capital:
> 1. **Barrera de entrada (H1):** ¿Solo jugarán clientes millonarios o cualquiera puede competir?
> 2. **Estrategia de inventario (H2):** ¿En qué cartas debo concentrar mi capital para no quedarme con stock frío?
> 3. **Recompra y *upselling* (H3):** ¿Cómo logro que el cliente vuelva a comprar mes tras mes?
> 4. **Estabilidad y riesgo (H4):** ¿Qué riesgo corro de que prohíban un mazo dominante y mi inventario pierda valor?"

---

### 5. H1: Barrera de Entrada — El mito del "Pay-to-Win" es falso (3:15 – 4:15)
* **Acción interactiva:** Cambiar en vivo el selector *"Simular por tamaño de torneo en tu tienda"* de **`Todos los torneos (586 mazos)`** a **`Torneo Local (<32 jugadores — Ideal Tienda)`**.
> "Primera respuesta: **Tu cliente no necesita $7,000 dólares para competir**. Comparamos estadísticamente los mazos que clasifican al Top 4 frente al resto y derribamos el mito *Pay-to-Win*: la mediana del Top 4 es incluso menor (**$6,980 vs. $7,441 USD**, prueba Mann-Whitney *p* = 0.0383), y no existe correlación lineal entre gastar más y quedar mejor posicionado (Spearman *p* = 0.11).
>
> Más aún: el 25% de los mazos más económicos (**Q1, mediana ~$2,851**) logra clasificar al Top 4 en un **43.5%**, superando al cuartil más caro (**30.6%**). Si filtramos aquí en vivo a **torneos locales de menos de 32 jugadores**, el comportamiento se mantiene. Para la tienda esto significa que puedes reclutar jugadores con presupuestos moderados y llenar tus mesas cada semana."

---

### 6. H2: Regla 90/10 — Concentración de Valor y Pareto (4:15 – 5:15)
> "Segunda pregunta: ¿Tengo que comprar 4,000 cartas distintas para atender este mercado? **No**. La curva de Pareto revela una hiperconcentración extrema con un **Índice de Gini de 0.9858**: apenas el **10% de las cartas concentra el 99.1% de todo el valor económico**, y 10 cartas explican en promedio el 76.5% del valor de un mazo.
>
> Estratégicamente esto divide la vitrina en dos roles complementarios:
> - **66 cartas de la *Reserved List*** (que jamás serán reimpresas) concentran el **74.1%** del valor y funcionan como reserva patrimonial y vitrina de prestigio.
> - El **25.9% restante** son cartas reimprimibles y accesibles (mediana de $0.85 frente a $202.48 en RL) que actúan como nuestro motor de rotación semanal."

---

### 7. H2b: ¿Qué Cartas Comprar? — Top Staples Transversales (5:15 – 6:00)
* **Acción interactiva:** Cambiar el selector *"Priorizar stock según"* de **`Volumen de Mercado en Muestra (USD)`** a **`Demanda / % de Mazos que la Juegan`**.
> "¿Y cuáles son exactamente esas cartas líquidas que todo gerente de tienda debe tener siempre en carpeta? Aquí tenemos el Top 10 de *staples* fuera de la *Reserved List*.
>
> Si cambiamos aquí el criterio a **Demanda (% de mazos que las juegan)**, vemos que cartas como **Gemstone Caverns (89.9% de inclusión)**, **Chrome Mox (84.6%)**, **Ancient Tomb (83.3%)**, **Mana Vault (80.2%)**, **Mox Amber (63.8%)** y **Rhystic Study (62.6%)** son transversales: sin importar qué comandante elija tu cliente, va a buscar y comprar estas cartas en tu mostrador."

---

### 8. H3: El Motor de Recompra y Upselling por Colores (6:00 – 7:00)
> "Tercera pregunta: ¿Cómo logramos que un cliente siga comprando durante meses? Descubrimos una escalera natural de *upselling* altamente significativa (Kruskal-Wallis *p* = 1.31e-34).
>
> Un jugador suele iniciar con comandantes de **1 a 2 colores** (mediana de **$5,089**, invirtiendo **$1,602** en tierras). Conforme busca optimizar la velocidad de su mazo —vean en la línea verde cómo el coste de maná promedio baja de **2.40 a 2.01**— evoluciona hacia estrategias de **3 y de 4–5 colores** (mediana **$9,537**). En esa transición, **su inversión en tierras más que se triplica hasta $5,359 USD**. Esa ruta de mejoras incrementales ocurre directamente en la tienda."

---

### 9. H4a: Bajo Riesgo de Monopolio y Arquetipos de Entrada (7:00 – 7:45)
> "Cuarta pregunta: ¿Qué riesgo hay de que prohíban una carta dominante y nuestro inventario quede obsoleto, como pasa en otros TCG? Calculamos el Índice de Herfindahl-Hirschman y obtuvimos **HHI = 287.2** —muy por debajo del umbral de concentración— con **159 comandantes distintos** compitiendo. El par más popular (*Tymna + Kraum*) apenas representa el **9.6%** del metajuego y el Top 5 suma solo **31.9%**.
>
> Además, el gráfico nos muestra puertas de entrada ideales para promocionar en tienda: comandantes como **Magda, Brazen Outlaw** (mediana **~$1,741 USD** y **64.3%** de conversión a Top 4) o **Kinnan** (**~$4,921 USD** y **35%** de Top 4) demuestran altísima competitividad a menor costo."

---

### 10. H4b: Demanda Sostenida en Torneos Locales 2026 (7:45 – 8:30)
> "Y al analizar el comportamiento longitudinal mes a mes durante el segundo semestre de 2026, comprobamos que no dependemos de mega-eventos aislados: tanto la cantidad de mazos activos como el ticket mediano mensual se mantienen constantes, dándole flujo de caja predecible a las tiendas locales."

---

### 11. Cierre Ejecutivo: Plan de Acción en 3 Pasos (8:30 – 9:45)
> "Para cerrar: la evidencia estadística confirma que invertir en *Magic: Commander Competitivo* no es apostar a un nicho cerrado, sino instalar un ecosistema diverso, sin barrera *Pay-to-Win* y con recompra continua.
>
> Nuestro plan de acción para la tienda se resume en **3 movimientos concretos**:
> 1. **Semana 1 — Llenar las mesas:** Lanzar ligas locales semanales (<32 jugadores) promoviendo comandantes de entrada accesible como *Magda* o *Kinnan* para generar tráfico, inscripción y venta de accesorios.
> 2. **Mes 1 — Carpeta inteligente de *singles*:** Concentrar el ~70% del presupuesto de compra de cartas sueltas en el núcleo Pareto de *staples* transversales (>50% de inclusión: *Chrome Mox, Ancient Tomb, Gemstone Caverns, Rhystic Study*).
> 3. **Continuo — Programa de *Upgrades* y *Trade-In*:** Implementar crédito en tienda e intercambio de cartas enfocado en tierras multicolores, capturando la evolución natural del cliente de 1–2 colores hacia 4–5 colores.
>
> Muchas gracias. Quedamos atentos a sus preguntas y tenemos también el Dashboard completo listo por si desean explorar algún segmento en detalle."

---

## 🛡️ Banco de Respuestas para Preguntas del Jurado / Profesor (Q&A)

### 1. "¿Por qué utilizaron medianas y pruebas no paramétricas (Mann-Whitney y Kruskal-Wallis) en lugar de medias y ANOVA tradicional?"
> **Respuesta:** "Porque los precios en el mercado secundario de cartas presentan una asimetría positiva extrema (Índice de Gini = 0.9858, con *outliers* en la *Reserved List* como *Timetwister* de $6,400 USD o *Mishra's Workshop* de $3,925 USD). La media aritmética se sesga fuertemente hacia arriba por pocas cartas, mientras que la **mediana** y las pruebas no paramétricas (**Mann-Whitney U** y **Kruskal-Wallis**) evalúan con rigor estadístico las diferencias reales entre distribuciones sin asumir normalidad."

### 2. "Varios torneos competitivos de cEDH son *Proxy Friendly* (permiten cartas impresas de prueba). ¿Eso no reduce las ventas reales de una tienda?"
> **Respuesta:** "Al contrario, es un habilitador comercial clave para la tienda local. Permitir un número controlado de *proxies* para las 66 cartas inaccesibles de la *Reserved List* (como tierras duales de $1,000 USD) elimina la fricción psicológica de entrada (H1) y llena las mesas todas las semanas —generando ingresos inmediatos por inscripciones, bebidas, micas y *deckboxes*—. Al mismo tiempo, para torneos sancionados WPN y por coleccionismo, esos mismos jugadores compran en original los *staples* reimprimibles de $60 a $200 USD (H2b), que son los que realmente rotan y dejan margen continuo."

### 3. "¿Cómo construyeron el pipeline de datos y cómo resolvieron las discrepancias de nombres y precios?"
> **Respuesta:** "Construimos un pipeline reproducible en Python en 3 etapas: extracción de **586 mazos en 60 eventos** desde MTGTop8, cruce contra el catálogo *Oracle* de **Scryfall API**, y una auditoría de calidad (Sprint 1) donde resolvimos cartas de doble cara (`//`), *split cards* y creamos un parche específico de precios en papel (`paper_price_patch.json`) para corregir más de 5,000 apariciones donde el registro por defecto traía precios digitales nulos, alcanzando **100% de cobertura sobre 4,077 cartas únicas**."

### 4. "¿Por qué usaron intervalos de confianza de Wilson para la tasa de Top 4 de los comandantes en H4?"
> **Respuesta:** "Porque varios comandantes tienen tamaños de muestra moderados (entre 14 y 56 apariciones). El intervalo de confianza binomial estándar (Wald) falla o produce márgenes irreales con muestras pequeñas, mientras que el **intervalo de Wilson al 95%** es estadísticamente robusto para proporciones en muestras finitas, permitiéndonos comparar con honestidad el rendimiento de líderes populares frente a líderes emergentes."
