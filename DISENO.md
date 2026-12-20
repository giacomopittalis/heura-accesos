# Heura Accesos — Diseño del MVP (validado el 31/10/2026)

> Diseño validado por la persona responsable. Las decisiones sobre las dudas están en la sección final.

## 1. Ficheros entregables

```
index.html            App completa (HTML + CSS + JS, sin dependencias externas)
manifest.json         PWA
sw.js                 Service worker: guarda la app para uso offline y avisa de versiones nuevas
icon-192.png, icon-512.png   Iconos (Chrome los necesita en PNG para permitir instalar)
usuarios_sinteticos.csv
README.md
```

## 2. Organización del código dentro de `index.html`

El código va en capas. Cada una solo habla con la de debajo:

| Capa | Qué hace |
|---|---|
| `TEXTOS` | Todos los textos de la interfaz en un objeto `{ es: {...} }`. Así el catalán solo será añadir `ca` |
| `Util` | Normalizar texto (quitar acentos, mayúsculas y guiones), fechas, CSV con `;` y comillas, detectar UTF-8 o Windows-1252 |
| `Cripto` | PBKDF2 (210.000 iteraciones), AES-GCM, protección de claves, cifrado de copias |
| `Repositorio` | **Interfaz única de almacenamiento.** Implementación actual: `RepositorioIndexedDB` |
| `Servicios` | Importar, buscar, fichar, temporales, conciliar, copias, sesión y bloqueo |
| `UI` | Pantallas y componentes táctiles |

### Interfaz `Repositorio`

Todo asíncrono y en términos del dominio, sin nada propio de IndexedDB:

```js
abrir(clave) / cerrar()
leerMeta(k) / guardarMeta(k, v)            // datos técnicos sin cifrar
leerConfig() / guardarConfig(c)            // ajustes cifrados: servicio activo, nombre del voluntario
personas.todas() / personas.sustituirMaestra(lista)
temporales.todos() / .guardar(t) / .siguienteId()
fichajes.todos() / .anadir(f) / .actualizar(f) / .actualizarVarios(lista)
fichajes.consultar({desde, hasta, servicio, personaId}) / .reasignar(idTmp, idDef)
exportarTodo() / importarTodo(datos) / borrarTodo()
```

Un futuro `RepositorioSheets` implementaría lo mismo llamando a Apps Script. El cifrado va dentro de la implementación de IndexedDB, no en la lógica de la app.

## 3. Modelo de datos

```js
Persona   { id: "12345", estado: "Alta"|"Baja", nombre, apellidos, sexo,
            fechaNac: "1987-03-14"|null, documento: "X1234567L"|"",
            archivada: bool,   // ya no está en el último CSV: se guarda solo id + nombre + apellidos,
                               // no sale en la búsqueda, pero el histórico sigue mostrando su nombre
            claveBusqueda (precalculada, solo en memoria) }

Temporal  { id: "TMP-0001", nombre, apellidos, sexo, fechaNac, documento,
            observaciones, creado: ISO, creadoPor,
            estado: "pendiente"|"fusionado", fusionadoCon: "12345"|null }

Fichaje   { id: uuid, personaId: "12345"|"TMP-0001", servicio: "MERIENDA"|"DUCHA",
            fechaHora: ISO, dia: "2026-10-30" (hora local), voluntario,
            revisarEstado: bool, repetidoConfirmado: bool,
            idOriginal: "TMP-0001"|null,  // si venía de un temporal ya fusionado
            anulado: bool, anuladoPor, anuladoEn,   // se marca, nunca se borra
            historialCambios: [{fechaHora, voluntario, cambio}],
            consolidado: false            // reservado para el futuro "cierre de cuentas"
          }

Meta (sin cifrar): salt, iteraciones, claves protegidas, contador de intentos fallidos,
                   fecha de última copia, si el almacenamiento persistente está concedido
```

### Almacenamiento

- **IndexedDB:** almacenes `personas`, `temporales`, `fichajes` y `meta`.
- Cada registro se guarda como `{id, iv, datos cifrados}`.
- Al desbloquear, todo se descifra a memoria. Con unos cientos de personas la búsqueda es instantánea.
- Al bloquear (o tras 5 minutos sin uso), se borran la clave y los datos de memoria.

### Claves

- Se genera una **clave de datos** aleatoria (AES-256).
- Esa clave se guarda protegida con otra derivada del **PIN de acceso** (PBKDF2, salt aleatorio en local).
- También se guarda, por separado, protegida con otra derivada del **PIN de coordinación**.
- Ventajas: cambiar un PIN no obliga a volver a cifrar todos los datos, y la clave solo vive en memoria.
- A partir del intento fallido 10, espera creciente entre intentos (30 s, 1 min, 2 min… hasta 1 h).
- En la pantalla de desbloqueo también se acepta el PIN de coordinación, que lleva directamente a Ajustes. Así, si se olvida el PIN de acceso, se puede cambiar.

### Copia de seguridad

- Fichero `.heura` (JSON) con `{formato, versión, salt, iteraciones, iv, datos cifrados}`.
- Se cifra con una clave derivada **del PIN de coordinación**, así se restaura en otro dispositivo solo con ese PIN.

## 4. Búsqueda

- Cada persona tiene sus palabras normalizadas: sin acentos, minúsculas, guiones como espacios, `ç→c`, `ñ→n`.
- Hay además una forma "fonética" sencilla para las variantes de transcripción: letras dobles reducidas a una, `ou→u`, `y→i`, `ph→f`, `kh→j`… Así `Mohammed`, `Mohamed` y `Muhammad` quedan muy cerca, y `Youssef` y `Yusuf` también.
- Puntuación: para cada palabra buscada se toma la mejor coincidencia entre las palabras de la persona, sin importar el orden. Coincidencia exacta > empieza por > contiene > parecido por distancia de edición o trigramas. Se suman las palabras y se ordena.
- Si lo que se busca tiene dígitos, también se busca dentro del documento normalizado.
- Máximo 8 resultados.
- Las fichas temporales entran en la búsqueda con la etiqueta "Temporal". Las de Baja aparecen con una marca discreta.
- En pantalla solo se ve `···67L` del documento.

## 5. Pantallas

1. **Configuración inicial:** crear PIN de acceso y PIN de coordinación, con un aviso destacado de que si se olvidan los datos se pierden. Después se pide almacenamiento persistente.
2. **Desbloqueo:** teclado numérico grande.
3. **Inicio:** botones grandes MERIENDA / DUCHA, nombre del voluntario, aviso si la copia tiene más de 7 días, aviso permanente de que borrar los datos de Chrome lo elimina todo.
4. **Buscar y fichar:** campo de búsqueda con el foco puesto y botón grande "Registrar". Confirmación verde durante 2 s con botón "Deshacer", o aviso naranja si ya fichó hoy o está de Baja. Botón "No está en la lista".
5. **Alta temporal:** formulario (sexo: `M` / `F` / sin indicar), luego "¿Es alguna de estas?", luego guardar y fichar en el mismo paso.
6. **Coordinación** (pide el PIN): Importar CSV (con resumen y conciliación), Fichajes (filtros, totales, corregir o anular fichajes abiertos, exportar), Temporales pendientes (exportar), Copias, Ajustes (cambiar PINes, estado del almacenamiento persistente, borrar todo).

---

## Decisiones sobre las dudas (validadas el 31/10/2026)

1. **PIN de coordinación:** opción A. Controla el acceso a las pantallas de gestión y cifra las copias. Una sola clave de datos.
2. **Personas que desaparecen del CSV:** se archivan (solo ID, nombre y apellidos). No salen en la búsqueda, pero el histórico sigue mostrando su nombre.
3. **Restaurar copia:** sustituye todo lo que hay en el dispositivo, con doble confirmación.
4. **Corregir errores:** los fichajes quedan **abiertos** hasta un futuro "cierre de cuentas", que no forma parte del MVP.
   - Botón "Deshacer" durante los 2 s de confirmación.
   - Desde coordinación se pueden corregir o anular los fichajes abiertos. Lo anulado queda marcado, nunca se borra, y cada cambio queda anotado en el propio fichaje.
   - Campo `consolidado` (siempre `false` por ahora), reservado para el cierre: confirmar la información y validar a los usuarios no registrados.
5. **Exportar fichajes:** solo la información mínima: ID (o ID provisional), servicio, fecha, hora, voluntario y avisos (revisar estado, repetido, anulado). Sin nombre ni otros datos personales.
6. **Sexo:** de momento `M` / `F` (más "sin indicar" en el formulario). El valor del CSV se guarda tal cual.
7. **Volumen:** pequeño (menos de 1.000 personas y menos de 200 fichajes al día). Todo se descifra en memoria.
8. **Conservación:** sin borrado automático de momento. Conviene fijar un plazo más adelante por protección de datos.
9. **Varias tablets:** el prefijo de dispositivo queda para más adelante. IDs `TMP-0001`, `TMP-0002`…
10. **Nombre e icono:** "Heura Accesos", con icono y colores neutros.
11. **Fin del día:** medianoche, hora local del dispositivo.

## Cambios posteriores (31/10/2026, v1.1.0)

- **Lista del día siempre visible** en la pantalla de registro, con contador de accesos del servicio activo (y número de personas distintas si alguien repite). Lo anulado no cuenta.
- **Voluntario obligatorio, elegido de la misma lista de ClinicCloud**, porque de momento esa lista no distingue voluntarios de usuarios. Se guarda `voluntarioId` y nombre en cada fichaje.
  - Las filas con "volunt" en MOTIVO **ya no se descartan**: se importan con `voluntario: true`. Salen primero al elegir quién registra y no salen al registrar entradas.
  - El CSV de fichajes exporta `ID_VOLUNTARIO` en lugar del nombre (información mínima).
  - Pendiente para el futuro: distinguir voluntarios de usuarios en origen.
- **Paquete para cualquier ordenador:** `empaquetar.sh` crea un zip con la app e `INSTRUCCIONES.html`. En un PC funciona abriendo `index.html` directamente con Chrome (`file://`, sin service worker). En tablet hace falta la dirección de GitHub Pages.

## Cambios posteriores (31/10/2026, v1.2.0)

- **Nuevo formato de entrada:** export completo de contactos de ClinicCloud (42 columnas, Windows-1252, cada fila con 2 campos más que la cabecera).
  - Se leen solo `ID CONTACTO`, `ESTADO`, `NOMBRE`, `APELLIDOS`, `SEXO`, `FECHA NAC.`, `DNI` y `TIPO`. El resto (teléfonos, email, domicilio, notas…) se ignora.
  - **`TIPO` decide usuario o voluntario:** `Paciente` es usuario y `Otros` es voluntario. Un valor vacío o desconocido cuenta como usuario y se avisa en el resumen.
  - Si no hay `TIPO` (formato antiguo), se usa la regla de `MOTIVO` con "volunt".
  - Las filas con más campos de lo habitual (un ";" sin comillas en un texto libre anterior a TIPO) se recolocan, buscando TIPO en las posiciones desplazadas.
- **Búsquedas separadas:** al registrar entradas solo salen usuarios; al elegir quién registra, solo voluntarios. Si no hay ningún voluntario en la lista, se puede elegir a cualquiera.
- **Volumen real: ~2.642 contactos.** Medido con 2.700 contactos y la CPU ralentizada x4:
  - búsqueda por debajo de 50 ms por tecla;
  - importación de unos 1,1 s;
  - desbloqueo con 40.000 fichajes (un año) de unos 3,6 s.
  No hace falta agrupar por mes de momento.

## Cambios posteriores (31/10/2026, v1.2.1)

- **ESTADO ya no se valida.** El export real usa «Activo» y «Baja», no «Alta» y «Baja». Ninguna fila se rechaza por su estado: se guarda tal cual. Solo «Baja» (o «Inactivo») marca el fichaje como «revisar estado». El resumen de importación muestra cuántas personas hay de cada estado y en qué líneas está el TIPO vacío o desconocido.

## Cambios posteriores (31/10/2026, v1.2.2)

- **La fecha de nacimiento tampoco rechaza filas.** Un año de 2 cifras se completa como 19xx o 20xx, sin pasar del año actual. Cualquier otra fecha imposible (año de 1, 3 o 5 cifras, «Invalid DateTime»…) se importa sin fecha.
- Las filas desplazadas por un «;» se siguen recolocando, pero **sin avisar**: el aviso asustaba y no hacía falta hacer nada.
- Con el CSV real, las únicas causas de error que quedan son: falta el ID, ID repetido, falta el nombre o la fila no tiene columnas suficientes.

## Cambios posteriores (31/10/2026, v1.3.0): cerrar el día y exportación final

- Nueva pestaña **Coordinación → Cerrar el día**. Muestra el resumen del día: accesos y personas distintas por servicio, Baja, repetidos, anulados y temporales nuevos.
- **Cerrar el día** marca todos sus registros con `consolidado: true`, `consolidadoEn` y `consolidadoPor`. Los registros cerrados no se pueden corregir ni anular. Si después entra alguien más ese mismo día, el día vuelve a quedar pendiente solo con lo nuevo.
- **Exportación final**, con dos botones separados, porque Chrome puede bloquear dos descargas seguidas:
  - CSV del día con la información mínima y la columna `CERRADO`;
  - copia completa cifrada, que vuelve a pedir el PIN de coordinación.
- La pantalla de inicio avisa de los días anteriores con registros sin cerrar.
- `Repositorio`: nuevo método `fichajes.actualizarVarios(lista)`.

## Mejora pendiente (no incluida en la versión de prueba)

- En la pantalla de registro, el botón «Cambiar servicio» es la única salida hacia el inicio, donde se cambia de voluntario y se llega a Coordinación → Cerrar el día. Propuesta para después de la prueba: en la barra superior, un botón con el nombre del voluntario para cambiarlo sin salir, «Inicio» en lugar de «Cambiar servicio», y un botón «Cerrar el día» que pida el PIN de coordinación. De momento solo está explicado en la documentación.

## Cambios posteriores (07/11/2026, v1.4.0)

- **Ya no se elige voluntario.** El inicio solo pide el servicio, y los registros guardan `voluntario` e `voluntarioId` vacíos. El código se conserva tras `OPCIONES.PEDIR_VOLUNTARIO = false`; con `true`, vuelve el comportamiento de la v1.1 a la v1.3. Las personas con TIPO «Otros» se siguen importando marcadas y siguen sin salir al registrar entradas.
- **La búsqueda de la puerta sugiere a partir de 5 letras** (`OPCIONES.MIN_CARACTERES_BUSQUEDA`), sin contar espacios. Con menos, se muestra «Sigue escribiendo…». Las demás búsquedas (corregir un registro, ¿Es alguna de estas?) no cambian.
- La prueba automática ahora está en el proyecto: `pruebas/prueba_e2e.py`.

## Cambios posteriores (15/12/2026, v1.4.1): cabecera de ClinicCloud de 2026

- ClinicCloud ha cambiado los nombres de las columnas del export de contactos: ahora son 44 (`ID contacto`, `Estado`, `Fecha de nacimiento`, `Nº de documento`, `Tipo`…, más `filtrar_telefono` y `prefijo` al final). Antes, esas dos últimas ya venían en las filas, pero sin nombre en la cabecera.
- `Importador.COLUMNAS` acepta `fecha de nacimiento` y, para el documento, `n de documento` y `no de documento` («Nº» se normaliza a «n»). Los nombres antiguos se mantienen: el formato anterior sigue funcionando.
- La columna se busca por **nombre exacto** normalizado, nunca por «contiene». Así `Documento del tutor` no se confunde con `Nº de documento`, ni `Nombre del tutor` con `Nombre`.
- La recolocación de filas desplazadas por un «;» no depende del número de columnas: compara el número de campos de cada fila con el más habitual y busca TIPO en las posiciones desplazadas. Probado con 44 columnas.
- Limitación que ya existía: solo se recoloca TIPO. Si el «;» suelto está en un texto libre anterior a `Nº de documento` (por ejemplo, `Domicilio`), el documento de esa fila se lee desplazado.
- Nuevo fichero de prueba `usuarios_sinteticos_formato_2026.csv`: las mismas 100 personas inventadas con la cabecera nueva y 3 tutores inventados. La prueba automática importa los dos formatos.

## Cambios posteriores (15/12/2026, v1.5.0): catalán, ACOLLIDA y Coordinació sin botón

- **La interfaz está en catalán.** `TEXTOS` tiene los bloques `es` y `ca`, y `IDIOMA = 'ca'`. Se puede forzar otro idioma guardando `heura_idioma` en `localStorage`. La prueba automática lo usa para seguir comprobando los textos en castellano.
- **MERIENDA pasa a llamarse ACOLLIDA** (ACOGIDA en castellano). Solo cambia el texto: el código interno sigue siendo `MERIENDA`, para que los registros y las copias ya hechos sigan valiendo. El CSV del día escribe el nombre visible (`ACOLLIDA`, `DUTXA`).
- **El área de voluntarios ya no tiene botón de Coordinació.** Se entra bloqueando la app y escribiendo el PIN de coordinación en la pantalla del PIN. Los avisos del inicio (copia pendiente y días sin cerrar) se siguen mostrando, sin botón, con el texto «Ho ha de fer coordinació».
- Nombre de la app, `<title>` y `manifest.json` en catalán: «Heura Accessos».

