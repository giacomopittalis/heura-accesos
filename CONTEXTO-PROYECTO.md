# Heura Accesos: contexto del proyecto

Resumen del trabajo hecho con Claude Code entre el 31/10 y el 04/11/2026, para usarlo como contexto en un proyecto de la app de Claude. No contiene datos personales reales.

## Qué es

App de registro de accesos para una pequeña asociación de Barcelona que atiende a personas sin hogar. Hay dos servicios con control de entrada: **MERIENDA** y **DUCHA**. La usan voluntarios no técnicos en la puerta, con prisa: registrar a una persona debe llevar menos de 10 segundos.

- **Tecnología:** un único `index.html` (HTML + CSS + JavaScript), sin servidor. Los datos se guardan en **IndexedDB**, la base de datos que lleva Chrome dentro, cifrados con AES-GCM. La clave se deriva de un PIN con PBKDF2 (210.000 iteraciones). La app no hace ninguna petición a internet.
- **Origen de los datos:** el CRM **ClinicCloud**, del que se exporta un CSV de contactos.
- **Dónde funciona:**
  - en un PC, extrayendo el zip y abriendo `index.html` con Chrome;
  - en una tablet Android, publicada en GitHub Pages e instalada como PWA (aún no publicada).
- **Repositorio:** local, en el ordenador del responsable (no subido a GitHub todavía). Ficheros principales: `index.html`, `manifest.json`, `sw.js`, `usuarios_sinteticos.csv` (100 personas inventadas), `README.md`, `DISENO.md`, `INSTRUCCIONES.html`, `PRUEBA-MVP.html` y `empaquetar.sh`.

## Cómo funciona (versión actual: 1.4.0)

1. **Primera vez:** se crean dos PIN, uno de **acceso** (voluntarios) y otro de **coordinación**. Si se olvidan los dos, los datos son irrecuperables.
2. **Importar contactos (coordinación):** el CSV de ClinicCloud.
   - Se usa el **export completo** (42 columnas, Windows-1252): *Análisis y Estrategia › Marketing › Segmentador de Contactos* → *Contacto · Mutua · igual a · Sin mutua* → *Buscar* → *Exportar resultado (ficha completa)*. Salen unos 2.642 contactos.
   - **Solo se guardan 8 datos:** ID, estado, nombre, apellidos, sexo, fecha de nacimiento, documento y tipo. El resto (teléfonos, email, domicilio, notas…) se ignora.
   - **La columna TIPO decide:** `Paciente` es usuario y `Otros` es voluntario.
   - **No se rechaza a nadie por su ESTADO** (el export real usa «Activo»/«Baja»). Las fechas mal escritas tampoco impiden importar: los años de 2 cifras se completan y las fechas imposibles quedan sin fecha.
   - Las filas desplazadas por un «;» dentro de una nota se recolocan solas, sin avisar.
   - Importar sustituye la lista, pero nunca borra los registros de entrada.
3. **En la puerta:**
   - se elige el **servicio**. Ya no se pide voluntario: el código existe, pero está desactivado con `OPCIONES.PEDIR_VOLUNTARIO`;
   - se busca a la persona, **con sugerencias a partir de 5 letras**: tolerante a acentos, al orden de las palabras, a errores y a variantes como Mohamed/Muhammad, y también por documento. Solo se muestran los 3 últimos caracteres del documento;
   - se pulsa **Registrar entrada**: confirmación verde durante 2 s, con botón **Deshacer**;
   - la **lista del día**, con su contador, está siempre a la vista;
   - si alguien ya vino hoy, avisa pero deja registrarle. Si su ficha está de Baja, se registra igualmente y se marca para revisar;
   - **"No está en la lista":** registro temporal TMP-0001…, comprobando antes si hay personas parecidas. Al importar el siguiente CSV, se proponen las fusiones.
4. **Coordinación** (pide el PIN de coordinación): Importar CSV, Fichajes (filtros, totales, corregir/anular, exportar), **Cerrar el día**, Temporales, Copias y Ajustes.
5. **Cerrar el día:** muestra el resumen y deja los registros cerrados, sin poder corregirlos ni anularlos. Después vienen dos descargas, la **exportación final**:
   - el CSV de registros del día (solo IDs, sin nombres);
   - la copia completa cifrada.

   Las dos se guardan en el pendrive. El inicio avisa si quedan días sin cerrar.
6. **Bloqueo** a los 5 minutos sin uso. Tras 10 PIN fallidos, espera creciente.

## Decisiones tomadas (diseño validado el 31/10/2026)

- **PIN de coordinación:** controla las pantallas de gestión y cifra las copias. Hay una sola clave de datos.
- **Personas que desaparecen del CSV:** se archivan con nombre e ID si tienen registros.
- **Restaurar una copia:** sustituye todo, con doble confirmación.
- **Errores:** "Deshacer" durante 2 s, y anular o corregir desde coordinación hasta el cierre del día. Lo anulado se marca, nunca se borra.
- **Exportar registros:** información mínima (IDs, servicio, fecha, hora, ID del voluntario y avisos).
- **Sexo:** M/F. **Volumen:** pequeño (medido: 2.700 contactos y 40.000 registros funcionan bien).
- **Sin borrado automático** de datos antiguos, de momento. **Un solo dispositivo**, sin prefijo en los TMP.
- **Fin del día:** medianoche, hora local.
- **El PIN de coordinación también desbloquea la app** y lleva a Ajustes, para poder recuperar un PIN de acceso olvidado. Está pendiente de revisar.

## Seguridad: riesgos detectados

- **Riesgo alto: mover el CSV de ClinicCloud.** Lleva todos los datos de todos los contactos, sin cifrar.
  - Lo mejor: descargarlo directamente en el aparato donde se registra, importarlo y borrarlo, vaciando la papelera.
  - Si no, un pendrive en mano. **Nunca por email.**
- **Tablet robada:** un PIN de 6 cifras se puede adivinar por fuerza bruta fuera de la app. Defensa principal: bloqueo de pantalla y cifrado de Android.
- **PIN de acceso compartido:** la identidad del voluntario es declarada, no verificada.
- **Los CSV que exporta la app** van sin cifrar. El de temporales lleva documentos completos.
- **Dependencias externas:** la cuenta de GitHub (cuando se publique) debe tener verificación en dos pasos.
- **Chrome:** sin extensiones, y sin "borrar datos de sitios" al cerrar sesión.

## Pendiente

- **Prueba de la directora en su PC**, con la guía corta `PRUEBA-MVP.html` (también en PDF). El zip se envía sin `sw.js`, porque Gmail bloquea los zip con ficheros `.js`.
- **Decidir cómo mover el CSV** (de momento, pendrive).
- **Mejoras de seguridad propuestas:**
  - "lista cifrada" para pasar los contactos del PC del admin a la tablet;
  - PIN más largos y más iteraciones;
  - quitar o mantener el desbloqueo con el PIN de coordinación.
- **Mejora de usabilidad aplazada:** en la pantalla de registro, botones directos para cambiar de voluntario y para cerrar el día. Hoy se hace con "Cambiar servicio" → inicio.
- **Publicar en GitHub Pages** y probar en una tablet Android real.
- **Activar Google para ONG**, y valorar Drive para compartir versiones.
- **Futuro:**
  - distinguir mejor voluntarios y usuarios en origen;
  - varios dispositivos;
  - posible paso de IndexedDB a Google Sheets, ya preparado con la interfaz `Repositorio`.

## Reglas del proyecto

- Todo en castellano: app, documentación y conversaciones.
- **Nunca** usar ni compartir CSV, capturas ni filas con datos reales en conversaciones o pruebas. Solo `usuarios_sinteticos.csv`.
- La app no debe hacer ninguna petición a internet.
- Todos los textos de la interfaz, en el objeto `TEXTOS`, para poder traducirlos al catalán.
