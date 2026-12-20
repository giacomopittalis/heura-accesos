# Heura Accesos

App para registrar quién entra a la **ACOLLIDA** y a la **DUTXA**. Funciona en Chrome (PC y tablet Android), también sin internet una vez instalada.

La app está en **catalán**. Este README está en castellano, pero los botones se citan tal como salen en la pantalla.

**Los datos nunca salen del dispositivo.** En internet solo está el programa. La lista de personas y los registros se guardan cifrados dentro de la tablet.

> ⚠️ **Si se olvidan los PIN, los datos no se pueden recuperar.** Nadie puede recuperarlos, tampoco quien hizo la app. Apuntad los PIN en un lugar seguro y haced copias de seguridad a menudo.

> ⚠️ **Borrar los datos de Chrome o desinstalar la app elimina toda la información** que no esté guardada en una copia de seguridad.

---

## Qué es una "PWA"

Es una página web que se puede **instalar** como si fuera una aplicación. Tiene icono propio, se abre a pantalla completa y funciona sin conexión. No hace falta Play Store. Chrome la descarga una vez y la guarda en la tablet.

## Ficheros

| Fichero | Para qué sirve |
|---|---|
| `index.html` | La app completa |
| `manifest.json` | Nombre e icono para poder instalarla |
| `sw.js` | Guarda la app en la tablet para que funcione sin internet |
| `icon-192.png`, `icon-512.png` | Iconos |
| `usuarios_sinteticos.csv` | Lista de **100 personas inventadas** para hacer pruebas (formato anterior de ClinicCloud) |
| `usuarios_sinteticos_formato_2026.csv` | Las mismas 100 personas con la cabecera de ClinicCloud de 2026 |
| `INSTRUCCIONES.html` | Instrucciones muy sencillas para los voluntarios (se pueden imprimir) |
| `empaquetar.sh` | Crea el paquete `.zip` para repartir (ver "El paquete") |

**Nunca subáis a GitHub un CSV con datos reales.** El fichero `.gitignore` ya lo impide, salvo para los dos ficheros `usuarios_sinteticos…csv`.

---

## El paquete (para cualquier ordenador)

Ejecuta `sh empaquetar.sh`. Se crea `dist/heura-accesos-vX.Y.Z.zip` con la app, las instrucciones fáciles y el CSV de prueba. El paquete **no lleva `sw.js`**: solo hace falta en la versión publicada en GitHub Pages, y Gmail bloquea los zip que contienen ficheros `.js`.

- **En un ordenador:** basta con extraer el zip y abrir `index.html` con Google Chrome. **Hay que extraerlo siempre:** abierta desde dentro del zip, Windows usa una copia temporal y puede elegir otro navegador, y los datos parecerían perdidos. No hace falta internet ni servidor. En este modo no se puede "instalar" como app, pero funciona igual. Los datos quedan en ese Chrome, así que no hay que mover ni renombrar la carpeta después.
- **En una tablet:** Chrome para Android no abre bien ficheros sueltos. Hay que publicar la app en GitHub Pages (apartado 1) y darle a la tablet esa dirección.

Todo esto está explicado paso a paso en `INSTRUCCIONES.html`.

## 1. Publicarla en GitHub Pages (una sola vez)

1. Crea una cuenta en <https://github.com> (puede ser la de la asociación).
2. Pulsa **New repository**. Ponle un nombre, por ejemplo `heura-accesos`, márcalo como **Public** y pulsa **Create repository**.
3. Pulsa **uploading an existing file** y arrastra estos ficheros: `index.html`, `manifest.json`, `sw.js`, `icon-192.png`, `icon-512.png`, `README.md` y `.gitignore`. Pulsa **Commit changes**.
4. Ve a **Settings → Pages**. En *Branch* elige `main` y la carpeta `/ (root)`, y pulsa **Save**.
5. Espera uno o dos minutos. Arriba aparecerá la dirección, por ejemplo `https://NOMBRE-CUENTA.github.io/heura-accesos/`.

El repositorio es público, pero **solo contiene el programa, ningún dato**.

### Publicar una versión nueva

1. Sube los ficheros cambiados igual que en el paso 3.
2. **Importante:** abre `sw.js` y cambia el número de `VERSION` (por ejemplo, de `v1.0.0` a `v1.0.1`). Si no lo cambias, las tablets siguen usando la versión antigua.
3. La próxima vez que se abra la app con internet, aparecerá el aviso "Hay una versión nueva" con un botón **Actualitza**. Los datos no se pierden al actualizar.

## 2. Instalarla en la tablet o el PC

1. Abre **Chrome** y entra en la dirección de GitHub Pages.
2. **Tablet Android:** menú **⋮** → **Instalar aplicación** (o **Añadir a pantalla de inicio**).
   **PC:** pulsa el icono de instalar en la barra de direcciones, o menú **⋮** → **Guardar y compartir** → **Instalar página como aplicación**.
3. A partir de ahora, ábrela siempre desde el icono **Heura Accessos**.
4. La primera vez pedirá crear dos PIN:
   - **PIN de acceso:** lo usan los voluntarios en la puerta.
   - **PIN de coordinación:** sirve para importar, exportar, consultar el histórico, hacer copias y cambiar ajustes.
5. Entra en Coordinació (ver abajo) → **Configuració** y comprueba que **Emmagatzematge persistent** diga "Concedit". Si no lo dice, pulsa **Torna-ho a demanar**. Con la app instalada, Chrome normalmente lo concede.

No uses el modo incógnito: al cerrarlo se borra todo.

**Cómo entrar en Coordinació.** La pantalla de los voluntarios no tiene botón de Coordinació, para que nadie entre por error. Pulsa **Bloqueja** y, en la pantalla del PIN, escribe el **PIN de coordinación** en lugar del de acceso. Se abre Coordinació directamente. Para volver a la puerta, pulsa **Surt**.

## 3. Importar la lista de ClinicCloud

1. En ClinicCloud: **Análisis y Estrategia › Marketing › Segmentador de Contactos** → filtro **Contacto · Mutua · igual a · Sin mutua** → **BUSCAR** → **Exportar resultado (ficha completa)**. Sale un CSV separado por punto y coma. La app lee solo las columnas de la tabla de abajo. **Todas las demás** (teléfonos, email, domicilio, tutor, notas…) **se ignoran y no se guardan**.
2. En la app: entra en Coordinació → **Importa CSV** → **Tria el fitxer CSV**.
3. Revisa el resumen (personas cargadas, voluntarios excluidos, filas con errores) y pulsa **Importa ara**.
4. Si hay registros temporales que parecen la misma persona que alguien nuevo del fichero, la app los propone. Marca los correctos y pulsa **Fusiona les marcades**: sus registros pasan al IDCONTACTO definitivo.
5. **Borra el CSV del ordenador o la tablet** cuando termines. Contiene datos personales sin cifrar.

Columnas que se leen. Vale cualquiera de los nombres, sin importar mayúsculas, acentos ni signos. El nombre tiene que coincidir **entero**: por ejemplo, `Documento del tutor` nunca se toma por el documento de la persona.

| Dato | Formato de 2026 (44 columnas) | Formato anterior (42 columnas) | Formato reducido antiguo |
|---|---|---|---|
| ID | `ID contacto` | `ID CONTACTO` | `IDCONTACTO` |
| Estado | `Estado` | `ESTADO` | `ESTADO` |
| Nombre | `Nombre` | `NOMBRE` | `NOMBRE` |
| Apellidos | `Apellidos` | `APELLIDOS` | `APELLIDOS` |
| Sexo (opcional) | `Sexo` | `SEXO` | `SEXO` |
| Fecha de nacimiento | `Fecha de nacimiento` | `FECHA NAC.` | `F. NACIMIENTO` (también `Fecha nacimiento`) |
| Documento | `Nº de documento` (o `No de documento`) | `DNI` | `DNI` |
| Usuario o voluntario | `Tipo` | `TIPO` | `MOTIVO` |

Qué conviene saber:
- **La columna TIPO decide** quién es quién: `Paciente` es usuario y `Otros` es voluntario. Al registrar entradas solo salen usuarios. Si TIPO viene vacío o con otro valor, la persona se trata como usuario y el resumen lo indica.
- **Nadie se rechaza por su ESTADO** (Activo, Baja…). Si la ficha está de Baja, la persona se registra igualmente y el registro queda marcado para revisar.
- Una fecha de nacimiento mal escrita tampoco impide importar: los años de 2 cifras (`17/08/93`) se completan y las fechas imposibles se quedan sin fecha.
- Si una nota u otro texto libre trae un ";" sin comillas, la app recoloca esa fila automáticamente.
- Funciona bien con los ~2.600 contactos de la asociación. Probado con 2.700 contactos y un año de registros.
- Todavía acepta el formato reducido antiguo (con `IDCONTACTO`, `F. NACIMIENTO` y `MOTIVO`). En ese caso, quien tenga "volunt" en MOTIVO cuenta como voluntario.
- Importar sustituye la lista, pero **nunca borra los registros de entrada**.
- Se aceptan los ficheros en UTF-8 y en Windows-1252.

Para probar sin datos reales, importa `usuarios_sinteticos.csv` (formato anterior) o `usuarios_sinteticos_formato_2026.csv` (formato de 2026). Las dos tienen las mismas 100 personas inventadas.

## 4. Uso diario en la puerta

1. Abre la app y escribe el PIN de acceso.
2. Toca **ACOLLIDA** o **DUTXA**.
3. Escribe parte del nombre, de los apellidos o del documento. **Las sugerencias aparecen a partir de 5 letras.** Toca a la persona y pulsa **Registra l’entrada**.
4. La pantalla se pone verde durante 2 segundos. Si te has equivocado, pulsa **Desfés**.
5. La **lista de hoy** está siempre a la vista, a la derecha o debajo, con un **contador de accesos**. Cada persona registrada se añade arriba.
6. Si la persona no aparece, pulsa **No és a la llista** y rellena lo mínimo. La app enseña primero personas parecidas, para no duplicar a nadie.
7. **Cierre del día:** lo hace coordinación. Pulsa **Bloqueja**, escribe el PIN de coordinación y ve a **Tanca el dia**.

Además:
- Si alguien ya entró hoy en ese servicio, la app avisa, pero deja registrarle otra vez.
- Si la ficha está de **Baja**, se registra igualmente y se marca para revisar.
- La app se bloquea sola tras 5 minutos sin uso.

## 5. Al final de cada día: cerrar el día y exportación final

1. Entra en Coordinació → **Tanca el dia**. Por defecto se abre el día pendiente más antiguo o, si no hay ninguno, hoy.
2. Revisa el resumen: accesos y personas distintas por servicio, fichas de Baja, repetidos, anulados y temporales nuevos.
3. Pulsa **Tanca el dia** y confirma. Los registros de ese día quedan **cerrados**: ya no se pueden corregir ni anular. Es el "cierre de cuentas".
4. **Exportación final**, dos botones:
   - **Registres del dia (CSV):** solo IDs, servicio, fecha, hora, ID del voluntario y avisos. Sin nombres.
   - **Còpia completa xifrada:** todos los datos, protegidos con el PIN de coordinación.
5. Guarda los dos ficheros **en el pendrive de la asociación** y bórralos del aparato.

Si un día se queda sin cerrar, la pantalla de inicio lo avisa, para que coordinación lo cierre. Si alguien registra una entrada después del cierre, ese día vuelve a aparecer como pendiente, solo con lo nuevo.

## 6. Copias de seguridad

**Hacer una copia** (al menos una vez por semana; la app avisa si pasan más de 7 días):
1. Coordinació → **Còpies** → **Exporta la còpia completa** y confirma el PIN de coordinación.
2. Se descarga un fichero `heura-copia-FECHA.heura`. Va cifrado con el PIN de coordinación.
3. Guárdalo **fuera de la tablet**: un USB, el ordenador de la asociación o una carpeta en la nube.

**Restaurar una copia** (tablet nueva, app reinstalada o datos borrados):
1. Instala la app y crea los PIN (pueden ser nuevos).
2. Coordinació → **Còpies** → **Tria el fitxer de còpia (.heura)**.
3. Escribe el **PIN de coordinación que había cuando se hizo la copia** y confirma dos veces.
4. Se sustituyen todos los datos del dispositivo por los de la copia.

## 7. Si se olvida un PIN

- **Si se olvida el PIN de acceso**, escribe el PIN de coordinación en la pantalla de desbloqueo. Entrarás directamente en **Configuració** y podrás poner un PIN de acceso nuevo.
- **Si se olvida el PIN de coordinación**, la puerta sigue funcionando, pero ya no se puede importar, exportar, hacer copias ni cambiar ajustes. Ese PIN no se puede recuperar.
- **Si se olvidan los dos**, los datos de la tablet **no se pueden recuperar de ninguna manera**. Hay que borrar los datos del sitio en Chrome, volver a configurar la app y restaurar la última copia, si existe y se recuerda su PIN de coordinación.

Tras 10 intentos fallidos, la app obliga a esperar cada vez más entre intento e intento.

## 8. Si algo falla

| Problema | Qué hacer |
|---|---|
| No aparece la opción de instalar | Comprueba que la dirección empieza por `https://` y que usas Chrome, no otro navegador. |
| "Esta app necesita abrirse por HTTPS" | Estás abriendo el fichero directamente. Usa la dirección de GitHub Pages. |
| Las tablets no ven la versión nueva | ¿Cambiaste `VERSION` en `sw.js`? Abre la app con internet y pulsa **Actualitza** cuando lo proponga. |
| El CSV da "faltan columnas" | Revisa que sea el export de contactos de ClinicCloud, separado por punto y coma, y que traiga las columnas del apartado 3. |
| Muchas "filas con errores" | El resumen dice la línea y el motivo, normalmente una fecha mal escrita o un ESTADO distinto de Alta o Baja. Corrígelo en ClinicCloud y vuelve a exportar. |
| Alguien no aparece en la búsqueda | Prueba solo con el apellido o con los últimos números del documento. Si de verdad no está, usa **No és a la llista**. |
| La app ha perdido los datos | Restaura la última copia (apartado 6), es decir, la copia cifrada del último cierre del día. |
| "Almacenamiento persistente: no concedido" | Instala la app (apartado 2) y vuelve a pedirlo desde **Configuració**. |

## Para quien quiera probarla en su ordenador

En la carpeta del proyecto, ejecuta `python3 -m http.server 8000` y abre `http://localhost:8000` en Chrome.

## Para quien mantenga el código

- **Opciones** al principio de `index.html`, en el objeto `OPCIONES`:
  - `PEDIR_VOLUNTARIO` (ahora `false`): pide en el inicio qué voluntario registra. El código está completo; basta con ponerlo a `true`.
  - `MIN_CARACTERES_BUSQUEDA` (ahora `5`): letras a partir de las cuales salen sugerencias en la puerta.
- **Prueba automática:** `python pruebas/prueba_e2e.py` (necesita `pip install playwright` y `playwright install chromium-headless-shell`). Prueba la app entera en Chromium con datos inventados.
