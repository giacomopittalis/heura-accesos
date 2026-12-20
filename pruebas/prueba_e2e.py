"""Prueba de principio a fin de Heura Accesos en Chromium (Playwright).

Uso:  python pruebas/prueba_e2e.py            (desde la carpeta del proyecto)
Necesita: pip install playwright && playwright install chromium-headless-shell
Solo usa usuarios_sinteticos.csv y datos inventados.
"""
import csv, io, json, os, sys, tempfile, threading, time, http.server, functools
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TMP = tempfile.mkdtemp(prefix='heura-prueba-')
PORT = 8765
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://localhost:{PORT}/'
PIN_A, PIN_C = '123456', '654321'
# La app está en catalán; la prueba comprueba los textos en castellano
CASTELLANO = "try { localStorage.setItem('heura_idioma', 'es') } catch (e) {}"
# Las copias y el cierre están ocultos (OPCIONES.COPIAS / CIERRE = false); se activan aquí para seguir probándolos
COPIAS = "try { localStorage.setItem('heura_copias', '1') } catch (e) {}"

fallos = []
def ok(cond, msg):
    print(('  OK    ' if cond else '  FALLO ') + msg)
    if not cond: fallos.append(msg)

# --- Datos de prueba (solo el CSV sintético) ---
TXT = open(os.path.join(REPO, 'usuarios_sinteticos.csv'), encoding='utf-8').read()
REG = list(csv.reader(io.StringIO(TXT), delimiter=';'))
CABS = REG[0]; I = {c: i for i, c in enumerate(CABS)}
DATOS = [r for r in REG[1:] if r and len(r) > I['TIPO']]
docs = [r[I['DNI']] for r in DATOS if r[I['DNI']]]
bajas = [r for r in DATOS if r[I['ESTADO']] == 'Baja' and r[I['TIPO']] == 'Paciente']
# Formato 2026: personas con tutor inventado → su documento propio (Nº de documento)
R26 = list(csv.reader(io.StringIO(open(os.path.join(REPO, 'usuarios_sinteticos_formato_2026.csv'), encoding='utf-8').read()), delimiter=';'))
J = {c: i for i, c in enumerate(R26[0])}
TUTORES = {r[J['ID contacto']]: r[J['Nº de documento']] for r in R26[1:] if len(r) > J['Tipo'] and r[J['Documento del tutor']]}
HISTORIAS = {r[J['ID contacto']]: r[J['Nº']] for r in R26[1:] if len(r) > J['Tipo']}

def fila(**kw):
    r = dict.fromkeys(CABS[:-1], '')
    r.update(kw)
    return ';'.join(r[c] for c in CABS[:-1]) + ';;30;'
nuevas = [
    fila(**{'ID CONTACTO': '39990001', 'ESTADO': 'Activo', 'NOMBRE': 'Ahmed', 'APELLIDOS': 'Tazi Bennani', 'SEXO': 'M', 'FECHA NAC.': '14/02/1990', 'DNI': 'X7654321H', 'TIPO': 'Paciente'}),
    fila(**{'ID CONTACTO': '39990002', 'ESTADO': 'Activo', 'NOMBRE': 'Prueba', 'APELLIDOS': 'Fecha Mala', 'FECHA NAC.': '31/02/1990', 'TIPO': 'Paciente'}),
    fila(**{'ID CONTACTO': '39990003', 'ESTADO': 'Quizás', 'NOMBRE': 'Prueba', 'APELLIDOS': 'Estado Raro', 'FECHA NAC.': '01/01/90', 'TIPO': 'Paciente'}),
]
csv2 = os.path.join(TMP, 'segundo_cp1252.csv')
open(csv2, 'w', encoding='cp1252', errors='replace', newline='').write(TXT.rstrip('\r\n') + '\r\n' + '\r\n'.join(nuevas) + '\r\n')

def pin(page, p):
    for d in p: page.keyboard.press(d)
    page.keyboard.press('Enter')

def configurar(page, a=PIN_A, c=PIN_C):
    page.wait_for_selector('#c1')
    for s, v in (('#c1', a), ('#c2', a), ('#c3', c), ('#c4', c)): page.fill(s, v)
    page.check('#c5'); page.click('#c-ok')
    page.wait_for_selector('.btn-servicio', timeout=20000)

def entrar_coord(page, tab):
    # Coordinación ya no tiene botón: se bloquea y se entra con el PIN de coordinación
    page.click('#b-bloquear'); page.wait_for_selector('.teclado'); pin(page, PIN_C)
    page.wait_for_selector('.tabs'); page.click(f'[data-t={tab}]')

with sync_playwright() as p:
    nav = p.chromium.launch()
    ctx = nav.new_context(bypass_csp=True, accept_downloads=True, viewport={'width': 1100, 'height': 900})
    ctx.add_init_script(CASTELLANO); ctx.add_init_script(COPIAS)
    page = ctx.new_page()
    errores, peticiones = [], []
    page.on('pageerror', lambda e: errores.append(str(e)))
    page.on('console', lambda m: m.type == 'error' and errores.append(m.text))
    page.on('request', lambda r: peticiones.append(r.url))

    print('1. Configuración inicial')
    page.goto(URL); page.wait_for_selector('#c1')
    for s, v in (('#c1', PIN_A), ('#c2', PIN_A), ('#c3', PIN_A), ('#c4', PIN_A)): page.fill(s, v)
    page.check('#c5'); page.click('#c-ok')
    ok('distinto del de acceso' in page.inner_text('#c-err'), 'rechaza PIN de coordinación igual al de acceso')
    page.fill('#c3', PIN_C); page.fill('#c4', PIN_C); page.click('#c-ok')
    page.wait_for_selector('.btn-servicio', timeout=20000)
    ok('ninguna copia' in page.inner_text('#app'), 'aviso de copia en el inicio')
    ok(page.query_selector('#vol-zona') is None, 'no se pide voluntario en el inicio')

    print('2. Importar el CSV sintético')
    ok(page.query_selector('#b-coord') is None, 'el área de voluntarios no tiene botón de Coordinación')
    page.click('#b-bloquear'); page.wait_for_selector('.teclado'); pin(page, '111111')
    page.wait_for_function("document.querySelector('#pad .error').textContent.includes('incorrecto')")
    ok(True, 'PIN incorrecto rechazado')
    pin(page, PIN_C); page.wait_for_selector('.tabs')
    # Los dos formatos de ClinicCloud: cabecera antigua (FECHA NAC., DNI) y la de 2026 (44 columnas)
    for fichero in ('usuarios_sinteticos_formato_2026.csv', 'usuarios_sinteticos.csv'):
        page.click('[data-t=importar]')
        page.set_input_files('#f-csv', os.path.join(REPO, fichero)); page.wait_for_selector('#imp-ok')
        t = page.inner_text('#imp-res')
        ok('Personas importadas: 100' in t and 'Usuarios: 92' in t and 'Voluntarios (TIPO «Otros»): 8' in t, f'{fichero}: resumen 100 = 92 usuarios + 8 voluntarios')
        ok('errores (no se importan): 0' in t and 'Activo 90 · Baja 10' in t, f'{fichero}: sin errores y con recuento de estados')
        ok('recolocad' not in t and 'desplazad' not in t, f'{fichero}: no avisa de filas recolocadas')
        page.click('#imp-ok'); page.wait_for_selector('text=Importación hecha')
        if fichero == 'usuarios_sinteticos_formato_2026.csv':
            ok(page.evaluate("Estado.personas.find(p => p.id === '31860729').voluntario"), 'formato 2026: TIPO recolocado en la fila con «;» en Notas')
            mal = page.evaluate(f"(() => {{ const e = {json.dumps(TUTORES)}; return Object.entries(e).filter(([id, d]) => Estado.personas.find(p => p.id === id).documento !== d); }})()")
            ok(len(TUTORES) == 3 and not mal, f'formato 2026: «Nº de documento» no se confunde con «Documento del tutor» {mal}')
            mal = page.evaluate(f"(() => {{ const e = {json.dumps(HISTORIAS)}; return Object.entries(e).filter(([id, h]) => Estado.personas.find(p => p.id === id).historia !== h); }})()")
            i0, h0 = next(iter(HISTORIAS.items()))
            ok(not mal and f'(Nº {h0})' in page.evaluate(f"Datos.etiqueta('{i0}')"), f'formato 2026: guarda el Nº de historia y lo muestra {mal[:2]}')
            with page.expect_download() as d: page.evaluate(f"Util.descargar('x.csv', Fichajes.csv([{{personaId: '{i0}', servicio: 'MERIENDA', dia: '2026-01-01', fechaHora: '2026-01-01T10:00:00.000Z'}}]))")
            l = open(d.value.path(), encoding='utf-8-sig').read().splitlines()
            ap = page.evaluate(f"Estado.personas.find(p => p.id === '{i0}').apellidos")
            ok(l[0].startswith('N_HISTORIA;APELLIDOS;ID_PERSONA') and l[0].endswith(';ENLACE_FICHA') and l[1].startswith(f'{h0};{ap};{i0};')
               and l[1].endswith(f';https://app.clinic-cloud.com/contacto-ficha.php?ficha={i0}'), 'el CSV lleva Nº de historia, apellidos y enlace a la ficha')
    page.click('#b-salir'); page.wait_for_selector('.btn-servicio')

    print('3. Búsqueda (mínimo 5 letras)')
    page.click('.btn-servicio.MERIENDA'); page.wait_for_selector('#q')
    ok(page.query_selector('.barra .quien') is None, 'la barra no muestra voluntario')
    def buscar(q):
        page.fill('#q', q)
        return [e.inner_text() for e in page.query_selector_all('.res-nombre')]
    ok(buscar('garc') == [] and 'a partir de 5 letras' in page.inner_text('#zona'), 'con 4 letras no sugiere nada y explica por qué')
    page.keyboard.press('Enter'); ok(page.query_selector('#b-registrar') is None, 'Enter con 4 letras no abre ninguna ficha')
    r = buscar('garcia maria'); ok(r[:2] == ['María García López'] * 2, f'"garcia maria" → {r[:2]}')
    r = buscar('yusuf'); ok('Youssef El Idrissi' in r and 'Yusuf Ait Ouahmane' in r, f'"yusuf" → {r[:3]}')
    r = buscar('puig ferrer jordi'); ok(r[:1] == ['Jordi Puig i Ferrer'], 'orden de palabras')
    r = buscar('stanescu'); ok(r[:1] == ['Gheorghe Stănescu'], 'acentos')
    r = buscar('hadj ali'); ok(r[:1] == ['Karim Hadj-Ali'], 'guiones')
    r = buscar('etxeberia'); ok(r[:1] == ['Iñaki Etxeberria Goñi'], 'errata')
    r = buscar('mohamed'); ok(len(r) <= 8 and 'Mohammed Benali' in r, 'variantes de Mohamed, máximo 8')
    r = buscar(docs[0][1:6]); ok(len(r) >= 1, f'fragmento de documento de 5 caracteres → {r[:1]}')
    r = buscar('pere marti'); ok(r[:1] == ['Pere Martí Soler'], 'TIPO Paciente manda aunque MOTIVO hable de voluntariado')
    r = buscar('marc ferrer'); ok('Marc Ferrer Bosch' not in r, 'los voluntarios no salen al registrar entradas')
    buscar('mohamed'); txt = page.inner_text('#app')
    ok(not any(d in txt for d in docs) and '···' in txt, 'nunca muestra un documento completo')

    print('4. Registrar entradas')
    buscar('jordi puig'); page.click('.resultado >> nth=0'); page.click('#b-registrar')
    page.wait_for_selector('#confirmacion:not([hidden])'); ok('Registrado' in page.inner_text('#confirmacion'), 'confirmación verde')
    time.sleep(2.3)
    ok(page.inner_text('#hoy-num') == '1' and 'Jordi Puig i Ferrer' in page.inner_text('#hoy'), 'lista del día con contador')
    buscar('jordi puig'); page.click('.resultado >> nth=0'); z = page.inner_text('#zona')
    ok('Ya se registró hoy' in z and 'No se puede registrar dos veces' in z and page.query_selector('#b-registrar') is None, 'si ya vino hoy, avisa y no deja registrar otra vez')
    page.click('#b-cancelar')
    nb = f"{bajas[0][I['NOMBRE']]} {bajas[0][I['APELLIDOS']]}"
    page.fill('#q', nb); page.keyboard.press('Enter'); page.click('#b-registrar')
    page.wait_for_selector('#confirmacion:not([hidden])'); c = page.inner_text('#confirmacion')
    ok('Registrado' in c and 'revisar' not in c and page.evaluate('Estado.fichajes.some(f => f.revisarEstado)'), 'ficha de Baja: sin aviso en la puerta, pero queda marcada para coordinación')
    time.sleep(2.3)
    buscar('pere marti'); page.click('.resultado >> nth=0'); page.click('#b-registrar'); page.click('#b-deshacer'); time.sleep(1.5)
    ok(page.inner_text('#hoy-num') == '2' and 'Pere' not in page.inner_text('#hoy'), 'Deshacer: no cuenta en la lista del día')
    ok(page.evaluate("Estado.fichajes.every(f => f.voluntario === '' && f.voluntarioId === '')"), 'los registros no guardan voluntario')
    ayer = page.evaluate('Util.sumarDias(Util.diaLocal(), -1)')
    page.fill('#b-fecha', ayer); page.wait_for_selector('.caja.aviso >> text=Registrando con fecha')
    ok(page.inner_text('#hoy-num') == '0', 'otro día: la lista muestra los registros de ese día')
    buscar('jordi puig'); page.click('.resultado >> nth=0'); ok('Ya se registró' not in page.inner_text('#zona'), 'otro día: no avisa por el registro de hoy')
    page.click('#b-registrar'); page.wait_for_selector('#confirmacion:not([hidden])'); time.sleep(2.3)
    ok(page.evaluate(f"Estado.fichajes.some(f => f.dia === '{ayer}' && f.registradoEn && f.fechaHora.slice(0, 10) <= '{ayer}')") and page.inner_text('#hoy-num') == '1', 'registro con fecha pasada')
    page.evaluate(f"Fichajes.anular(Estado.fichajes.find(f => f.dia === '{ayer}'), 'prueba')")  # para no interferir con el cierre
    page.fill('#b-fecha', page.evaluate('Util.diaLocal()')); page.wait_for_function("!document.querySelector('#b-fecha').classList.contains('pasado')")
    ok(page.inner_text('#hoy-num') == '2', 'volver a hoy')

    print('5. Persona no encontrada')
    page.fill('#q', 'Ahmed Tazi'); page.click('#b-no-esta'); page.wait_for_selector('#a-n')
    page.fill('#a-a', 'Tazi Bennani'); page.type('#a-f', '14021990'); page.click('#a-s .btn[data-v=M]'); page.click('#a-ok')
    page.wait_for_selector('#p-nueva'); page.click('#p-nueva'); page.wait_for_selector('#confirmacion:not([hidden])'); time.sleep(2.3)
    r = buscar('ahmed tazi'); ok(r[:1] == ['Ahmed Tazi Bennani'] and 'Temporal' in page.inner_text('#zona'), 'el temporal sale en la búsqueda')

    print('6. Segundo CSV (Windows-1252) y conciliación')
    page.click('#b-cambiar'); entrar_coord(page, 'importar')
    page.set_input_files('#f-csv', csv2); page.wait_for_selector('#imp-ok')
    t = page.inner_text('#imp-res')
    ok('Windows-1252' in t and 'Personas importadas: 103' in t and 'errores (no se importan): 0' in t, 'ni ESTADO raro ni fecha imposible rechazan filas')
    page.click('#imp-ok'); page.wait_for_selector('#conc-ok')
    ok('TMP-0001' in page.inner_text('#conc') and '39990001' in page.inner_text('#conc'), 'propone fusionar el temporal')
    page.click('#conc-ok'); page.wait_for_selector('text=Fusionados: 1')
    page.click('[data-t=fichajes]'); page.wait_for_selector('#f-res table')
    ok('Antes TMP-0001' in page.inner_text('#f-res'), 'el registro pasa al ID definitivo')
    hrefs = page.eval_on_selector_all('#f-res a.enlace-ficha', "as => as.map(a => a.href + '|' + a.target)")
    ok(hrefs and all(h.startswith('https://app.clinic-cloud.com/contacto-ficha.php?ficha=') and h.endswith('|_blank') for h in hrefs)
       and any('ficha=39990001|' in h for h in hrefs), 'en Registros el nombre enlaza a la ficha de ClinicCloud')
    with page.expect_download() as d: page.click('#f-exp')
    c = open(d.value.path(), encoding='utf-8-sig').read().splitlines()
    col = c[0].split(';').index('ID_VOLUNTARIO')
    ok('Jordi' not in '\n'.join(c) and all(l.split(';')[col] == '' for l in c[1:]), 'CSV sin nombre de pila y con ID_VOLUNTARIO vacío')

    print('7. Cerrar el día y exportación final')
    page.click('[data-t=cierre]'); page.wait_for_selector('#ci-cerrar')
    t = page.inner_text('#seccion'); ok('Anulados: 1' in t and 'Fichas de Baja (revisar): 1' in t, 'resumen del día')
    page.click('#ci-cerrar'); page.click('#modal .btn.primario'); page.wait_for_selector('#ci-csv')
    ok('por —' in page.inner_text('#seccion'), 'el cierre no muestra voluntario')
    with page.expect_download() as d: page.click('#ci-csv')
    ok('CERRADO' in open(d.value.path(), encoding='utf-8-sig').read(), 'CSV del día')
    page.click('#ci-copia'); page.wait_for_selector('#modal .teclado')
    with page.expect_download() as d: pin(page, PIN_C)
    copia = d.value.path(); ok(d.value.suggested_filename.endswith('.heura'), 'copia cifrada')
    page.click('[data-t=fichajes]'); page.wait_for_selector('#f-res table')
    ok(not page.query_selector('[data-c]'), 'lo cerrado no se puede corregir ni anular')

    print('8. Cifrado, bloqueo y PIN')
    crudo = page.evaluate("""() => new Promise(res => { const r = indexedDB.open('heura-accesos'); r.onsuccess = () => {
        const q = r.result.transaction('personas').objectStore('personas').getAll();
        q.onsuccess = () => res(JSON.stringify(Object.keys(q.result[0]))); }; })""")
    ok(crudo == '["id","iv","ct"]', 'IndexedDB solo guarda id, iv y ct')
    page.click('#b-salir'); page.click('#b-bloquear'); page.wait_for_selector('.teclado')
    ok(page.evaluate('Estado.clave === null && Estado.personas.length === 0'), 'al bloquear se borra la clave de memoria')
    page.evaluate("repo().guardarMeta('intentosAcceso', {n: 9, hasta: 0})")
    ok(page.evaluate('VERSION_APP') in page.inner_text('#desb-version'), 'la pantalla del PIN muestra la versión')
    pin(page, '000000'); page.wait_for_function("document.querySelector('#pad .error').textContent.includes('Espera')")
    ok(True, 'tras 10 fallos, espera progresiva')
    page.evaluate("repo().guardarMeta('intentosAcceso', {n: 0, hasta: 0})"); page.reload(); page.wait_for_selector('.teclado')
    pin(page, PIN_C); page.wait_for_selector('#aj-pa'); ok(True, 'el PIN de coordinación desbloquea y lleva a Ajustes')
    page.click('#b-salir'); page.wait_for_selector('.btn-servicio')
    page.evaluate('Estado.ultimaActividad = Date.now() - 6*60*1000'); page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_selector('text=5 minutos sin uso'); ok(True, 'bloqueo por inactividad')

    print('9. Restaurar la copia en otro dispositivo')
    ctx2 = nav.new_context(bypass_csp=True, accept_downloads=True); ctx2.add_init_script(CASTELLANO); ctx2.add_init_script(COPIAS); p2 = ctx2.new_page()
    p2.on('pageerror', lambda e: errores.append(str(e)))
    p2.goto(URL); configurar(p2, '222222', '333333')
    p2.click('#b-bloquear'); p2.wait_for_selector('.teclado'); pin(p2, '333333'); p2.wait_for_selector('.tabs'); p2.click('[data-t=copias]')
    p2.set_input_files('#cp-file', copia); p2.wait_for_selector('#modal .teclado'); pin(p2, PIN_C)
    p2.wait_for_selector('text=103 personas'); p2.click('#modal .btn.primario')
    p2.wait_for_selector('text=Segunda confirmación'); p2.click('#modal .btn.primario')
    p2.wait_for_selector('text=Copia restaurada'); p2.click('#modal .btn.primario')
    p2.click('[data-t=fichajes]'); p2.wait_for_selector('#f-res table'); ok('39990001' in p2.inner_text('#f-res'), 'la copia restaura los registros')

    print('10. Sin conexión y abriendo el fichero directamente')
    page.reload(); page.wait_for_function('navigator.serviceWorker.controller !== null', timeout=10000)
    ctx.set_offline(True); page.reload(); page.wait_for_selector('.teclado'); ok(True, 'carga sin conexión (service worker)')
    ctx.set_offline(False)
    ctx3 = nav.new_context(bypass_csp=True); ctx3.add_init_script(CASTELLANO); p3 = ctx3.new_page(); p3.on('pageerror', lambda e: errores.append(str(e)))
    p3.goto('file://' + os.path.join(REPO, 'index.html')); configurar(p3)
    ok(p3.evaluate('window.isSecureContext'), 'funciona abriendo index.html sin servidor')
    ok('copia' not in p3.inner_text('#app').lower(), 'sin la opción, el inicio no habla de copias')
    ok(p3.query_selector('.btn-servicio.DUCHA') is None and p3.query_selector('.btn-servicio.MERIENDA'), 'de momento solo se ofrece ACOGIDA (sin DUCHA)')
    p3.click('#b-bloquear'); p3.wait_for_selector('.teclado'); pin(p3, PIN_C); p3.wait_for_selector('.tabs')
    ok(p3.query_selector('[data-t=copias]') is None and p3.query_selector('[data-t=cierre]') is None, 'sin las opciones, no hay pestañas Copias ni Cerrar el día')
    p3.click('[data-t=ajustes]'); p3.wait_for_selector('#aj-pa')
    ok(p3.query_selector('#aj-pc') and not p3.query_selector('#aj-borrar') and not p3.query_selector('#aj-pers'), 'Configuración solo tiene el cambio de PIN')

    externas = [u for u in peticiones if not u.startswith(URL)]
    ok(not externas, f'ninguna petición externa {externas[:2]}')
    ok(not errores, f'sin errores de JavaScript {errores[:2]}')
    nav.close()

srv.shutdown()
print('\nRESULTADO:', 'TODO OK' if not fallos else f'{len(fallos)} FALLOS')
sys.exit(1 if fallos else 0)
