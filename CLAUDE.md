# Heura Accesos — Contexto para Claude Code

## Estado actual
- Hecho: `.gitignore` (excluye todos los CSV salvo `usuarios_sinteticos.csv`).
- Hecho: diseño en `DISENO.md` (modelo de datos, estructura, cifrado, búsqueda, pantallas).
- Hecho: diseño **validado** el 31/10/2026; las decisiones están al final de `DISENO.md`.
- Hecho: MVP v1.0.0 (`index.html`, `manifest.json`, `sw.js`, iconos, `usuarios_sinteticos.csv`, `README.md`).
  Probado de principio a fin en Chromium.
- Hecho: v1.1.0. Lista del día con contador, voluntario obligatorio elegido de la lista y paquete
  (`empaquetar.sh` + `INSTRUCCIONES.html`). **Cambia el encargo original:** los voluntarios ya no se
  descartan al importar, se marcan (ver final de `DISENO.md`).
- Hecho: v1.2.0. **Cambia el formato de entrada del encargo:** ahora es el export completo de contactos de
  ClinicCloud (42 columnas); `TIPO` decide (`Paciente` = usuario, `Otros` = voluntario). Solo se guardan
  ID, estado, nombre, apellidos, sexo, fecha, documento y tipo. ~2.642 contactos reales: rendimiento medido.
- Hecho: v1.3.0. **Cerrar el día** (consolidación de registros) y **exportación final** (CSV del día y
  copia cifrada). Guía de prueba para la dirección en `PRUEBA-MVP.html` (también en el zip).
- Hecho: v1.4.0. **Ya no se elige voluntario** (código conservado, `OPCIONES.PEDIR_VOLUNTARIO = false`) y la
  búsqueda de la puerta sugiere **a partir de 5 letras** (`OPCIONES.MIN_CARACTERES_BUSQUEDA`).
  Prueba automática en `pruebas/prueba_e2e.py` (Playwright).
- Hecho: v1.4.1. Acepta la **cabecera de ClinicCloud de 2026** (44 columnas: `Fecha de nacimiento`,
  `Nº de documento`…) además de las anteriores. Prueba con `usuarios_sinteticos_formato_2026.csv`.
- Hecho: v1.5.0. **Interfaz en catalán** (`IDIOMA = 'ca'`; el bloque `es` se mantiene y lo usa la prueba),
  **MERIENDA se muestra como ACOLLIDA** (código interno `MERIENDA` sin tocar) y **Coordinació ya no tiene
  botón** en el área de voluntarios: se entra con el PIN de coordinación en la pantalla de bloqueo.
  La prueba automática se ejecuta con el Python de Windows (tiene Playwright).
- Hecho: v1.5.1. Probado con el export real de ClinicCloud del 20/12/2026 (2.702 contactos, 0 errores):
  la cabecera es la de 2026 (la v1.4.0 publicada la rechaza). TIPO «Cliente» se trata como usuario.
- Hecho: v1.6.0. **Cambia el encargo original:** se ocultan las copias de seguridad (pestaña Còpies, aviso de
  7 días y botón del cierre; `OPCIONES.COPIAS = false`) y Configuració solo deja cambiar los PIN y ver la versión
  (`OPCIONES.AJUSTES_COMPLETOS = false`: almacenamiento persistente, resumen y «Esborrar totes les dades»).
  También se oculta la pestaña Tanca el dia y el aviso de días sin cerrar (`OPCIONES.CIERRE = false`): basta con
  Registres y su botón Exporta; los registros se pueden corregir siempre (queda historial).
  El código se conserva. La prueba activa copias y cierre con `localStorage.heura_copias = '1'`.
  **DUCHA quitada de momento** (`OPCIONES.SERVICIOS = ['MERIENDA']`); los registros de ducha antiguos se conservan
  y siguen saliendo en Registres. La prueba automática ya no prueba DUCHA.
- Hecho: v1.7.0 y v1.7.1 (versión visible también en la pantalla del PIN). Selector de fecha en la barra de registro (al lado de Bloqueja): por defecto hoy; se puede
  elegir un día pasado (nunca futuro). El registro toma ese día con la hora actual y guarda `registradoEn`
  (columna APUNTADO_EN del CSV y etiqueta «Apuntat el…» en Registres). Al bloquear vuelve a hoy.
- Hecho: v1.8.0. **Cambia el encargo original:** ya no se puede registrar dos veces a la misma persona el mismo
  día y servicio (solo avisa; `OPCIONES.PERMITIR_REPETIR = false`) y la puerta ya no muestra que la ficha es de
  Baja (`OPCIONES.AVISO_BAJA_PUERTA = false`; la marca «revisar estado» se guarda y se ve en Registres).
  Guía rápida para el equipo en catalán: `C:\ONG_PROJECT\heura\Guia-rapida-Heura-Accessos.pdf` (2 páginas).
- Hecho: v1.9.0. Se guarda el **Nº de historia** (columna «Nº» del export; es el que se busca en ClinicCloud y
  **no es único**: pacientes y «Otros» se numeran aparte y hay fichas duplicadas). La clave interna sigue siendo
  el `ID contacto` (único; es el `?ficha=` de la URL de ClinicCloud). En Registres el nombre enlaza a la ficha
  (`OPCIONES.URL_FICHA`) y el CSV lleva `N_HISTORIA`, `APELLIDOS` y `ENLACE_FICHA` (contiene datos personales).
- Pendiente: `INSTRUCCIONES.html`, `PRUEBA-MVP.html` y el PDF del equipo siguen en castellano y con los
  nombres antiguos (MERIENDA, botón Coordinación).
- Pendiente de decidir: cómo mover el CSV de ClinicCloud (de momento, pendrive) y las mejoras de seguridad
  propuestas (lista cifrada, PIN más largos). La entrada con el PIN de coordinación en el bloqueo ya no se
  puede quitar: desde la v1.5.0 es la única forma de entrar en Coordinació.
- La persona responsable pegó en el chat una fila real (sus propios datos) para mostrar el formato:
  no copiarla nunca a ficheros ni pruebas.
- **Siguiente:** probarlo en una tablet Android real y publicarlo en GitHub Pages.
- Al cambiar `index.html`, subir `VERSION` en `sw.js` (y `VERSION_APP` en `index.html`).
- Futuro: "cierre de cuentas" (el campo `consolidado` de los fichajes ya está preparado) y prefijo de
  dispositivo en los TMP si se usan varias tablets.

## Reglas del proyecto
- Idioma de la app, del README y de las conversaciones: castellano.
- **Nunca** añadir, leer ni subir CSV con datos reales. Solo se usa `usuarios_sinteticos.csv` (datos inventados).
- Ninguna petición de red en la app salvo la carga de su propio código: nada de CDNs, analíticas,
  fuentes remotas ni APIs externas.
- Mantener la capa de almacenamiento tras la interfaz `Repositorio` descrita en `DISENO.md`.
- Todos los textos de la interfaz centralizados en el objeto `TEXTOS`.

---

## Encargo original (completo)

### Contexto
Eres un desarrollador senior. Vas a construir el MVP de una app de registro de
accesos para una pequeña asociación de Barcelona que atiende a personas sin hogar.
Ofrece dos servicios con control de entrada: MERIENDA y DUCHA. Hoy no hay
registro fiable de quién usa cada servicio. La asociación gestiona a sus usuarios
en un CRM (ClinicCloud) del que exporta un CSV.

La app la usarán voluntarios, no técnicos, en la puerta, a menudo con cola y
prisa. Prioridad absoluta: registrar a una persona en menos de 10 segundos.

### Arquitectura y requisitos técnicos
- Aplicación 100% cliente: un único fichero HTML autocontenido (HTML + CSS + JS)
  más los ficheros mínimos para PWA (manifest.json y service worker). Sin backend.
- Se servirá desde GitHub Pages por HTTPS. En el servidor solo está el código;
  los datos NUNCA salen del dispositivo.
- Ninguna petición de red salvo la carga inicial del propio código: nada de
  CDNs, analíticas, fuentes remotas ni APIs externas. Todas las librerías, si las
  hay, van embebidas.
- PWA instalable y funcional offline una vez instalada. Debe funcionar en
  Chrome de PC y de tablet Android.
- Persistencia en IndexedDB. Al primer arranque, solicitar almacenamiento
  persistente con navigator.storage.persist() y mostrar en ajustes si se ha concedido.
- Interfaz táctil: botones grandes, texto legible, sin gestos complicados.
- Idioma: castellano, con todos los textos centralizados en un objeto para
  poder traducirlos al catalán después.

### Datos de entrada
CSV separado por punto y coma, con la misma estructura que el export de
ClinicCloud (subconjunto de columnas):
IDCONTACTO;ESTADO;NOMBRE;APELLIDOS;SEXO;"F. NACIMIENTO";DNI;MOTIVO

- El fichero se carga con un selector de archivos y se procesa en local; nunca
  se sube a ningún sitio.
- Codificación: aceptar UTF-8 y Windows-1252.
- F. NACIMIENTO en formato dd/mm/aaaa.
- ESTADO: "Alta" o "Baja".
- MOTIVO es texto libre. Si contiene "volunt" (sin distinguir mayúsculas ni
  acentos), la persona es voluntaria y NO se importa como usuaria.
- Ignorar cualquier columna adicional que traiga el fichero (minimización).
- La importación sustituye la lista maestra, pero NUNCA borra los fichajes ya
  registrados, que se vinculan por IDCONTACTO.
- Mostrar un resumen tras importar: usuarios cargados, voluntarios excluidos,
  filas con errores.

Genera también un fichero de prueba "usuarios_sinteticos.csv" con 100 personas
FICTICIAS con esa estructura, que incluya deliberadamente casos difíciles:
- Nombres de orígenes diversos (marroquí, argelino, senegalés, rumano,
  pakistaní, latinoamericano, español, catalán) con variantes de transcripción
  (Mohamed / Mohammed / Muhammad; Youssef / Yusuf).
- Apellidos compuestos, partículas (de, del, El, Ben, Ould) y acentos.
- Dos o tres pares de personas con el mismo nombre y apellidos pero distinta
  fecha de nacimiento.
- DNI, NIE (X/Y/Z), pasaportes y unos 15 registros sin documento.
- Unos 10 registros en estado "Baja" y 8 voluntarios (MOTIVO "Voluntari ...").
Todos los datos deben ser inventados.

### Flujo principal
1. Pantalla de inicio: elegir servicio activo (MERIENDA / DUCHA), que queda
   fijado hasta que se cambie, y nombre del voluntario que opera (opcional,
   recordado en el dispositivo).
2. Búsqueda: un único campo de texto. Búsqueda en vivo desde el segundo
   carácter, que debe ser:
   - insensible a mayúsculas, acentos, guiones y orden de las palabras
     ("garcia maria" encuentra "María García");
   - tolerante a errores tipográficos (distancia de edición o similitud por
     trigramas) para nombres difíciles;
   - capaz de buscar también por fragmento de documento.
   Resultados: máximo 8, ordenados por similitud, mostrando nombre completo,
   año de nacimiento y SOLO los 3 últimos caracteres del documento (nunca el
   documento completo en pantalla).
3. Fichaje: al tocar un resultado, confirmar con un botón grande. Se guarda
   IDCONTACTO, servicio, fecha y hora automáticas y voluntario. Mostrar
   confirmación visual clara durante 2 segundos y volver a la búsqueda.
   - Si la persona ya fichó en ese servicio ese día, avisar y pedir
     confirmación (no bloquear).
   - Si su ESTADO es "Baja", registrar igualmente y marcar el fichaje como
     "revisar estado". Nunca se niega el acceso por el estado de la ficha.
4. Persona no encontrada: botón "No está en la lista". Formulario mínimo:
   nombre y apellidos (obligatorios), sexo, fecha de nacimiento y documento
   (opcionales) y observaciones.
   - ANTES de guardar, mostrar las personas existentes más parecidas
     ("¿Es alguna de estas?") para evitar duplicados.
   - Se guarda como "registro temporal – pendiente de alta en ClinicCloud",
     con un ID provisional (TMP-0001...), y se ficha la entrada en el mismo paso.
   - Si esa persona vuelve antes de estar en ClinicCloud, debe aparecer en la
     búsqueda (marcada como temporal).

### Consulta y gestión
- Tabla de fichajes con filtros por rango de fechas, servicio y persona.
  Totales por día y servicio.
- Exportar fichajes a CSV (con IDCONTACTO o ID provisional).
- Lista de registros temporales pendientes, exportable a CSV para darlos de
  alta en ClinicCloud.
- Conciliación: al importar un nuevo CSV maestro, proponer coincidencias entre
  registros temporales y personas nuevas del fichero (por nombre + fecha de
  nacimiento). El voluntario confirma la fusión y los fichajes temporales pasan
  al IDCONTACTO definitivo.

### Seguridad y protección de datos
- Cifrado en reposo: todos los datos personales y fichajes se guardan cifrados
  en IndexedDB con AES-GCM (Web Crypto API). La clave se deriva del PIN de
  acceso con PBKDF2 (salt aleatorio guardado en local, mínimo 200.000
  iteraciones). La clave solo existe en memoria mientras la app está desbloqueada.
- PIN de acceso (mínimo 6 dígitos) obligatorio al abrir. Bloqueo automático
  tras 5 minutos sin uso, borrando la clave de memoria.
- Tras 10 intentos fallidos de PIN, retardo progresivo entre intentos.
- PIN de coordinación adicional para importar, exportar, consultar el
  histórico, cambiar PINes y borrar datos.
- Si se olvida el PIN, los datos son irrecuperables: dejarlo claro en la
  configuración inicial y en el README.
- Opción de borrar todos los datos del dispositivo, con doble confirmación.

### Copias de seguridad
- Exportar copia completa (usuarios, temporales y fichajes) en un único fichero
  cifrado con el PIN de coordinación, e importarla en otro dispositivo o tras reinstalar.
- Recordatorio visible en la pantalla de inicio si han pasado más de 7 días
  desde la última copia.
- La app debe avisar claramente de que borrar los datos de Chrome o desinstalar
  la app elimina toda la información no copiada.

### Entregables
1. index.html, manifest.json y service worker.
2. usuarios_sinteticos.csv.
3. README breve en castellano para la persona de la asociación que la
   mantendrá: cómo publicarla en GitHub Pages paso a paso, cómo instalarla en la
   tablet, cómo importar el CSV, cómo hacer y restaurar copias, qué pasa si se
   olvida el PIN y qué hacer si algo falla.

### Fuera de alcance del MVP
Sincronización entre dispositivos, lectura de documentos con cámara, integración
automática con ClinicCloud, roles de usuario avanzados, estadísticas complejas.
Diseña el modelo de datos separando la capa de almacenamiento (una interfaz
única tipo repository) para poder sustituir IndexedDB por Google Sheets vía
Apps Script en el futuro sin rehacer la lógica de la app.
