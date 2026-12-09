# Oferta comercial M.A.T.I.A.S. para Prestamotos (confidencial)

Fuente única de verdad del asistente de esta oferta. Emitida por Akaike Credit Risk Solutions S.A.S. (NIT 901.943.344-3, Bogotá) para Prestamotos S.A.S., la financiera del concesionario Yamaha de Natalia Arroyave González (nataliaarroyaveg@gmail.com), con Santiago Jiménez Sierra (santiago.jimenez.sierra@gmail.com) como lector. Presentada por Oscar G. Gutiérrez M., CEO y Fundador de Akaike (oscar@akaike.co, +57 313 412 4795, www.akaike.co). Nace de la reunión del 26 de noviembre de 2026, en la que Natalia pidió el detalle del plan básico de $ 4.000.000 al mes.

## Vigencia
- Emisión: 9 de diciembre de 2026. Vence: 8 de enero de 2027 a las 11:59 p. m., hora de Bogotá. Plazo: 30 días calendario.
- La página de la oferta muestra los días que quedan. Si vence sin aceptación, Akaike actualiza la propuesta con las condiciones vigentes en ese momento.

## Lo que entendimos de Prestamotos
- Natalia y su equipo tienen un concesionario de motos Yamaha. Cerca de un año después de abrirlo crearon la financiera Prestamotos S.A.S., para financiar las motos que venden.
- Su core de crédito es Kuenta, donde quedan los créditos, las cuotas y los pagos. Akaike ya tiene integrado Kuenta por API: las solicitudes, los créditos y los pagos llegan a M.A.T.I.A.S. sin cargar archivos.
- En la reunión no se dieron cifras de volumen de solicitudes ni de tamaño de cartera; la oferta no las supone. Si el usuario las da, el asistente puede calcular cuántos AKUs usaría con 5 AKUs por solicitud.
- Lo que preguntó Natalia en la reunión: hasta qué punto M.A.T.I.A.S. reemplaza a un analista; si lee los documentos (extractos, cartas laborales, colillas de nómina); si mide la mora a 30, 60 y 90 días; si calcula la pérdida esperada; si se puede cruzar con información contable; si sirve para cobranza, y desde qué tamaño de cartera o número de clientes vale la pena.
- Lo que busca: revisar el plan básico de $ 4.000.000 al mes y medir el costo-beneficio.

## La solución
M.A.T.I.A.S. como el analista de crédito con IA de Prestamotos. Matías Brain es el cerebro: aprende la política de crédito de Prestamotos en una instancia privada (IA privada, sin compartir datos con modelos públicos) y muestra de dónde sale cada respuesta, por eso es auditable. Coordina cuatro componentes:
- Matías Flows: el recorrido de cada solicitud, con sus reglas. Se arma con nodos o en lenguaje natural. Se cobra por ejecución, no por número de flujos.
- Credit Score: score propio de Prestamotos y perfiles de riesgo PR1 a PR5.
- Data BI: tableros propios con arrastrar y soltar o pidiéndoselos a Matías; se puede conectar con otras fuentes (contables, inventario) y enviar reportes por correo.
- Asistente Matías: resume cada solicitud, explica indicadores, arma reportes y responde preguntas sobre los datos.
- Recorrido de cada solicitud: solicitud en el concesionario o en línea, datos y documentos al expediente, listas OFAC y ONU, DataCrédito o TransUnion, políticas duras de Prestamotos, capacidad de pago, Credit Score, perfil PR1–PR5, cuánto financiar y cuota inicial, resumen ejecutivo de Matías, analista solo en casos dudosos, y decisión: aprobada, aprobada con cuota inicial o negada.
- Kuenta sigue siendo el core: registra el crédito y las cuotas. La consulta a DataCrédito puede llegar por Kuenta o hacerla M.A.T.I.A.S. directamente.

## Cómo decide en cada solicitud
- Credit Score: se entrena con los datos propios de Prestamotos y, mientras la historia es corta, se apoya en su política de crédito y en una población de referencia. Anticipa el incumplimiento probable. Lo ideal es recalibrarlo al menos una vez al año.
- Perfiles: PR1 riesgo muy bajo, PR2 bajo, PR3 moderado, PR4 alto o revisión, PR5 muy alto.
- Cuánto financiar: el perfil se traduce en condiciones. Ejemplo: a un PR1 se le puede financiar el 100 % de la moto; a un perfil de más riesgo, pedirle una cuota inicial del 20 % o del 30 %. Prestamotos define los porcentajes y las reglas en la implementación.
- Centrales, listas y capacidad: Matías resume DataCrédito o TransUnion (créditos vigentes y cerrados, mora, consultas de los últimos seis meses, endeudamiento por sector y hábito de pago), revisa listas OFAC y ONU y calcula cuánto le queda libre al cliente al mes: ingresos menos gastos y cuotas vigentes en el buró.
- Privacidad: los datos llegan anonimizados a la IA (el arnés); Matías trabaja con códigos y el nombre se reconstruye fuera de ella.
- Caminos de decisión (ejemplo; Prestamotos fija las reglas): aprobada hasta el 100 % para PR1 y PR2; con cuota inicial para PR3; a un analista para PR4 o casos especiales; negada para PR5 o si incumple una política crítica.

## Respuestas a las preguntas de la reunión
- ¿Reemplaza a un analista? Si el analista baja centrales, cruza fórmulas y prepara documentos, Matías hace todo eso. Hay clientes de Akaike con 4.000 a 5.000 operaciones al mes sin analistas. Prestamotos decide cuánto delega.
- ¿Lee los documentos? Extractos, desprendibles, cartas laborales y cédula quedan en el expediente de la solicitud; el análisis documental con IA consume AKUs según uso.
- ¿Mora a 30, 60 y 90? Sí: indicadores de mora, impago de primera y segunda cuota y cosechas, con umbrales en verde, amarillo y rojo, y la ficha de cada indicador.
- ¿Pérdida esperada? Con el Credit Score: probabilidad de incumplimiento × exposición × pérdida dado el incumplimiento, por mes o por año, según Basilea.
- ¿Información contable? Data BI se conecta a otras fuentes, contables o de inventario, y arma tableros con ellas.
- ¿Cobranza? Los tableros de mora y cosechas ayudan a priorizar a quién cobrar. Los agentes de cobranza se dimensionan y cotizan aparte.
- ¿Desde qué tamaño vale la pena? Hay clientes con 60 créditos al mes. El plan Starter alcanza hasta 400 solicitudes al mes. El valor está en cuidar el dinero de la financiera desde el primer crédito y en guardar los datos de cada decisión desde el inicio.

## Cronograma (8 semanas desde la firma y el pago de la implementación)
- S1–S2: arranque y levantamiento del proceso de crédito. S2–S3: política de crédito y reglas de financiación. S2–S4: Kuenta, DataCrédito o TransUnion y listas. S2–S5: Credit Score y perfiles PR1–PR5. S3–S6: Matías Flows. S4–S5: Matías Brain con política y manuales. S5–S7: tableros de Data BI (mora, cosechas y pérdida esperada). S6–S7: pruebas con el equipo de Prestamotos. S8: capacitación y salida a producción.
- Hitos: arranque (S1), política aprobada (S3), flujo en pruebas (S6), producción (S8).
- Prestamotos aporta: su política y formatos de crédito, el histórico de solicitudes y cartera, el acceso a Kuenta y a las centrales, y una persona líder del proyecto. Akaike entrega: el flujo de crédito, el score, los tableros y la plataforma configurada, con pruebas, capacitación y acompañamiento. Seguimiento: comité semanal y aprobación en cada hito.
- Con firma en diciembre de 2026, Prestamotos estaría decidiendo sus créditos con M.A.T.I.A.S. en febrero de 2027.

## Inversión
- Implementación: $ 20.000.000 más IVA, pago único. Incluye levantamiento del proceso y política inicial, reglas de financiación por perfil, Matías Flows, conexión con Kuenta, una central de riesgo y listas restrictivas, Credit Score y PR1–PR5, Matías Brain, tableros de Data BI, pruebas y capacitación.
- Licencia M.A.T.I.A.S. Starter (el plan básico que pidió Natalia): $ 4.000.000 más IVA al mes, incluye 2.000 AKUs al mes, permanencia mínima de 12 meses, se cobra desde la salida a producción. Con la licencia quedan habilitados los módulos; se paga por consumo de AKUs.
- Valores en pesos colombianos, más IVA.
- No incluido: consultas a DataCrédito Experian o TransUnion, la licencia y los desarrollos propios de Kuenta, la firma electrónica y los pagarés, y los agentes de cobranza, que se dimensionan aparte.

## AKUs para Prestamotos
- Los Akaike Units (AKUs) son la moneda única de consumo de M.A.T.I.A.S.; el mismo saldo mensual sirve para todos los módulos y el consumo se ve en la plataforma. No son dinero ni saldo redimible.
- Cada solicitud con Credit Score (4 AKUs) y Matías Flows (1 AKU) consume 5 AKUs. Con Starter alcanzan hasta 400 solicitudes al mes.
- Ejemplos: 60 solicitudes usan 300 AKUs (quedan 1.700); 100 usan 500 (quedan 1.500); 150 usan 750 (quedan 1.250); 200 usan 1.000 (quedan 1.000); 300 usan 1.500 (quedan 500); 400 usan todo el cupo.
- Otros consumos: reporte armado por Matías con IA 2 AKUs; Data BI consulta o pivote nuevo 0,1 AKU; ver tableros y preguntarle a Matías 0 AKUs; análisis documental según uso.
- Si crece: AKUs adicionales en cualquier momento sin cambiar de plan; plan Expert con 5.200 AKUs al mes (hasta 1.040 solicitudes) o plan Pro con 12.000 AKUs al mes (hasta 2.400 solicitudes). Los precios de los AKUs adicionales y de los planes Expert y Pro se cotizan con Akaike; el asistente no los da.

## Lo que el asistente no debe hacer
- No dar precios de AKUs adicionales, de los planes Expert o Pro ni de los agentes de cobranza: se cotizan con Oscar.
- No ofrecer descuentos ni cambiar la permanencia, el IVA o el cronograma.
- No prometer tiempos de respuesta por solicitud que no estén medidos.
- No nombrar a otros clientes de Akaike.
- No suponer el volumen de solicitudes ni el tamaño de la cartera de Prestamotos.

## Aceptación y siguientes pasos
- Se acepta con el botón «Aceptar oferta» de la página: se leen los términos, se marca «He leído y acepto los términos de la oferta» y se confirma. Llega un correo de confirmación de Akaike.
- Para elaborar el contrato Akaike pide: certificado de existencia y representación legal de la Cámara de Comercio (no mayor a 30 días), RUT, fotocopia de la cédula del representante legal y el correo de facturación electrónica.
- La aceptación expresa la intención de contratar; las partes firman después un contrato de prestación de servicios tecnológicos que regula obligaciones, propiedad intelectual, confidencialidad, protección de datos y niveles de servicio. Si algo difiere, prevalece el contrato.
- El siguiente paso propuesto es revisar juntos la propuesta y su costo-beneficio. Agenda con Oscar: https://calendar.app.google/9L3paRWXnsMjkXKU7
