"""Prueba completa con IA simulada:  NODE_MODULES=/ruta/node_modules python3 tests/smoke_test.py   (necesita axe-core en NODE_MODULES)"""
import asyncio, sys, pathlib, json, os, zipfile, csv, io
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from forja_test import Harness
import docx
ROOT = pathlib.Path(__file__).resolve().parent.parent; CAP = pathlib.Path(os.environ.get('CAPTURAS', '/tmp/cap')); CAP.mkdir(exist_ok=True); TMP = pathlib.Path('/tmp/vin'); TMP.mkdir(exist_ok=True)
AXE = (pathlib.Path(os.environ['NODE_MODULES'])/'axe-core/axe.min.js').read_text(); PASS = 'tres gatos verdes'
M = {'cita': 'tanino maduro', 'err': None}
async def reply(prov, system, user, info):
    if M['err']: return M['err']
    return ('j', {'cita': M['cita'], 'pregunta': '¿Con qué lo comparas?'})
async def main():
    res = []
    def check(n, c, x=''): res.append(bool(c)); print('✓' if c else '✕', n, x if not c else '')
    async with Harness(ROOT/'index.html', reply) as h:
        p = h.page; ev = p.evaluate; txt = p.inner_text
        PRACT = """([b,n])=>{const r=azar(S.aid);let t=S.ev.length?S.ev.at(-1).t:Date.now()-5*DIA;const va=()=>r.u()<b;POOL.filter((_,i)=>i%2).slice(0,n).forEach(x=>{const ok=va();anade(S.ev,{t:t+=4e6,k:'t',id:x.id,u:x.u,r:ok?0:1,c:2,ms:12000,ok})});ZONAS.filter((_,i)=>i%2).forEach(z=>{const q=va()?z.id:ZONAS.find(y=>y.m===z.m&&y!==z).id;anade(S.ev,{t:t+=4e6,k:'m',id:z.id,u:z.u,r:q,ok:q===z.id})});VINOS.filter((_,i)=>i%3===0).forEach(v=>{const ok=va(),R={u:ok?v.uv:v.ou[0],z:ok?v.z:v.oz[0],c:zona(v.z).cl,p:v.ev[0],n:4},sem=S.aid;anade(S.ev,{t:t+=4e6,k:'c',id:v.id,u:v.u,sem,r:R,ok:notaCata(v.id,sem,R).total>=APTO})});guarda()}"""
        check('CSP bloquea otros orígenes', await h.csp_bloquea()); check('no faltan traducciones del HTML', await h.faltan_traducciones() == [], await h.faltan_traducciones())
        for prov, m in (('openai', 'gpt-5-mini'), ('gemini', 'gemini-2.5-pro'), ('anthropic', 'claude-sonnet-4-5')):
            ops = await h.modelos(prov); check(f'modelos de la clave ({prov})', m in ops and '__otro' in ops)
        await p.keyboard.press('Escape'); await ev("localStorage.clear()")
        # ejemplo
        await p.click('#btnEjemplo'); await p.wait_for_timeout(300); check('ejemplo: 6 estudiantes ficticios, sin clave', await p.locator('.ex-cl tbody tr').count() == 6)
        d = await ev("orden().map(a=>avisosDe(a).map(x=>x[0]))"); check('ejemplo: la copia manipulada se detecta', all(x in d[5] for x in ('dif', 'cad', 'igual')) and 'cad' not in d[0], d); check('ejemplo: no toca la actividad propia', await ev("S.ev.length===0"))
        await p.click('#pfBl'); check('salir del ejemplo', await p.locator('#fCr').count() == 1)
        await p.fill('#nCl', 'Grupo 3194'); await p.fill('#pa1', 'corta'); await p.fill('#pa2', 'corta'); await p.click('#fCr button[type=submit]'); check('contraseña corta rechazada', '12' in await txt('#pfE'))
        await p.fill('#pa1', PASS); await p.fill('#pa2', PASS); await p.click('#fCr button[type=submit]'); await p.wait_for_selector('#clUrl'); url = await p.input_value('#clUrl'); check('clase creada con enlace a vinia', '/vinia/#clase=' in url, url)
        await h.descarga('#clBak', TMP/'clase.json'); b = (TMP/'clase.json').read_text(); check('la copia no lleva contraseña ni clave privada', PASS not in b and '"kty"' not in b)
        await p.click('#pfBl'); await p.fill('#paA', 'no es esta'); await p.click('#fAb button'); await h.esp("$('pfE').textContent.includes('no es correcta')"); check('contraseña errónea no abre', await ev("SES===null"))
        # ATLAS
        await ev("go(1)"); await p.click('#mp_mos'); check('atlas: punto abre su ficha', 'Mosela' in await txt('#zFicha') and 'Riesling' in await txt('#zFicha')); await p.select_option('#selZ', 'jer'); check('atlas: selector', 'albariza' in (await txt('#zFicha')).lower())
        for m in 'vn':
            await ev(f"S.atl={{m:'{m}',modo:'e',sel:ZONAS.find(z=>z.m==='{m}').id,q:null}};pintaAtlas()")
            for z in await ev(f"ZONAS.filter(z=>z.m==='{m}').map(z=>z.id)"): await p.click('#mp_'+z); (await ev("S.atl.sel")) == z or check('punto '+z, False)
        check('atlas: los 38 puntos se pueden pulsar', True)
        await p.focus('#at_n'); await p.keyboard.press('ArrowLeft'); check('pestañas con flechas', await ev("S.atl.m") == 'v')
        await p.click('#am_l'); z = await ev("S.atl.q.id"); check('localizar: no se revela el nombre', await ev("$$('.vi-pt').every(b=>!b.textContent&&!ZONAS.some(z=>b.getAttribute('aria-label').includes(z.n[0])))")); await p.click('#mp_'+z); check('localizar: acierto', 'Correcto' in await txt('#atBox [role=status]') and await ev("S.ev.at(-1).ok&&S.ev.at(-1).k==='m'"))
        await p.click('#lcN'); z = await ev("S.atl.q.id"); await p.click('#mp_'+('bor' if z != 'bor' else 'bur')); check('localizar: fallo', 'Has marcado' in await txt('#atBox [role=status]')); await p.click('#lcV'); check('ver la ficha desde el fallo', await ev("S.atl.modo==='e'&&S.atl.sel") == z)
        # CATA: los 32 vinos, resueltos bien y mal
        await ev("go(2)"); check('cata: no desvela el vino', await ev("(()=>{const v=vino(S.cata.id);return !$('ctBox').textContent.includes(v.n)})()")); check('cata: comprobar exige todo', await p.is_disabled('#ctOk')); malos = []
        for i, v in enumerate(await ev("VINOS.map(v=>v.id)")):
            await ev(f"S.cata={{id:'{v}',por:'nueva',sem:'s{i}',n:1,r:{{u:null,z:null,c:null,p:null}},hecho:false,t0:0}};pintaCata()"); bien = i % 2 == 0
            while await p.locator('#ctMas').count(): await p.click('#ctMas')
            R = await ev(f"(()=>{{const v=vino('{v}');return {{u:{'v.uv' if bien else 'v.ou[1]'},z:{'v.z' if bien else 'v.oz[1]'},c:zona(v.z).cl,p:v.ev[0]}}}})()")
            for k in 'uczp': await p.click(f'#ctBox [data-k="{k}"][data-v="{R[k]}"]')
            await p.click('#ctOk'); t = await txt('#ctBox'); (('10 / 10' in t) if bien else ('3 / 10' in t and 'Por qué no es' in t)) and not any(q in t for q in ('undefined', 'NaN')) or malos.append((v, t[:400]))
        check('cata: 32 vinos corregidos y explicados', not malos, malos[:2]); await p.click('#ctZ'); check('cata: enlace al Atlas', await ev("step===1&&S.atl.sel") == await ev("VINOS.at(-1).z")); await ev("go(2)"); await p.select_option('#selCM', 'n'); check('cata: filtro por mundo', await ev("vino(S.cata.id).u") == 2)
        # FICHA
        await ev("go(3)"); await p.click('#fcN'); await p.fill('#f_vino', 'Barolo <img src=x onerror=window.XSS=1>'); await p.select_option('#f_z', 'pia'); await p.fill('#f_uva', 'Nebbiolo'); await p.select_option('#f_col', 'tt'); await p.select_option('#f_ta', '2'); t = await txt('#fcR'); check('ficha: aviso de perfil y apartados que faltan', 'menos tanino' in t and 'añada' in t, t)
        await p.check('[data-a=rosa]'); await p.select_option('#f_ta', '5'); check('ficha: el aviso desaparece', 'menos tanino' not in await txt('#fcR')); await p.click('#iaP'); check('IA: exige texto propio', 'un par de frases' in await txt('#iaE'))
        await p.fill('#f_con', 'Vino de tanino maduro y acidez alta, con buen equilibrio. Lo firma Lucía Pérez Gil, lucia@umh.es, y creo que mejorará muchos años en la botella.'); await p.click('#iaP'); check('IA: sin clave se abren los ajustes', await ev("$('mIA').classList.contains('on')")); await p.keyboard.press('Escape'); await ev("localStorage.setItem('ia_openai_key','sk-test');S.al.n='Lucía Pérez Gil'")
        await p.click('#iaP'); await p.wait_for_selector('#mEnvio.on'); await p.keyboard.press('Escape'); check('IA: cancelar no envía nada', len(h.seen) == 0); await p.click('#iaP'); await p.check('#envioOk'); await p.click('#envioSi'); await h.esp("!!S.fic[0].ia"); u = h.seen[-1]['user']
        check('IA: datos personales enmascarados', 'lucia@' not in u and 'Pérez' not in u and 'tanino maduro' in u, u); check('IA: cita verificada', '«tanino maduro»' in await txt('.ex-q')); M['cita'] = 'frase inventada del todo'; await p.click('#iaP'); await h.esp("!S.fic[0].ia.includes('«')"); check('IA: cita inventada descartada', 'inventada' not in await txt('.ex-q')); M['err'] = ('err', 401, '{"error":{"message":"bad key","code":"invalid_api_key"}}'); await p.click('#iaP'); await h.esp("/clave/.test($('iaE').textContent)"); check('IA: error comprensible', True); M['err'] = None
        await h.descarga('#fcD', TMP/'f.docx'); D = docx.Document(TMP/'f.docx'); t = '\n'.join(q.text for q in D.paragraphs) + ' '.join(c.text for r in D.tables[0].rows for c in r.cells); check('ficha en Word', 'Nebbiolo' in t and 'muy alto' in t and 'rosa' in t, t); check('sin inyección', not await ev("!!window.XSS")); await p.click('#fcV'); check('lista de fichas', 'por completar' in await txt('#fcBox'))
        # TEST
        await ev("go(4)")
        for i in range(8):
            await p.click(f'#ptBox [data-o="{0 if i % 2 == 0 else 2}"]'); await p.click('#cf2'); await p.click('#ptOk'); ('✓' if i % 2 == 0 else '✕') in await txt('#ptBox [role=status]') or check('test', False); await p.click('#ptSig')
        check('test: ocho preguntas corregidas', await ev("S.ev.filter(e=>e.k==='t').length") == 8)
        # SIMULACRO
        await ev("go(5)"); await p.click('#smIni'); await p.click('#simBox [data-o="0"]'); await p.click('#smS'); await p.click('#simBox [data-o="1"]'); await ev("(()=>{for(let i=2;i<30;i++)if(i<22)S.sim.r[i]=0;else if(i<25)S.sim.r[i]=3;S.sim.i=29;pintaSim()})()"); await p.click('#smF'); check('simulacro: avisa de las que faltan', 'blanco' in await txt('#smE')); await p.click('#smF'); check('simulacro: 21 bien y 4 mal = 20/30', abs(await ev("S.ev.at(-1).ok") - 20/3) < 1e-9); await p.click('#smN')
        # SUBZONAS
        await ev("go(6)"); await p.fill('#w_sz', 'Borgoña'); check('subzona genérica rechazada', 'genérica' in await txt('#sbT')); await p.fill('#w_sz', 'Barossa Valley'); await p.fill('#w_sz', 'Bannockburn'); check('subzona del otro mundo', 'otro bloque' in await txt('#sbT')); await p.fill('#w_sz', 'Pic Saint Loup'); check('subzona válida', 'encaja' in await txt('#sbT')); await p.fill('#w_geo', 'palabra ' * 30); check('apartado desarrollado', 'geografía' not in await txt('#sbR')); await p.fill('#w_fu', 'Un blog de vinos\nJohnson y Robinson, 2003'); check('fuente sin datos señalada', 'ni enlace: 1' in await txt('#sbR')); await h.descarga('#sbW', TMP/'t.docx'); check('trabajo en Word', 'Johnson' in '\n'.join(q.text for q in docx.Document(TMP/'t.docx').paragraphs))
        await p.click('#sb_p'); await p.fill('#pk0', 'hola ' * 60); check('pechakucha: 60 palabras no caben', 'no caben' in await txt('#pw0')); await p.click('#pkGo'); await p.wait_for_timeout(300); check('reloj en marcha', '1 / 20' in await txt('#pkT')); await ev("RELOJ.t-=25000"); await p.wait_for_timeout(400); check('reloj: pasa de diapositiva solo', '2 / 20' in await txt('#pkT')); await ev("RELOJ.t-=380000"); await p.wait_for_timeout(400); check('reloj: termina a los 6:40', 'Terminado' in await txt('#pkT') and await ev("RELOJ===null")); await h.descarga('#pkW', TMP/'p.docx')
        # ENTREGA
        await ev("go(7)"); await p.fill('#cN_exa', '4'); check('calculadora: bajo 5 no hace media', 'no hace media' in await txt('#cRes') and 'examen' in await txt('#cRes')); await p.click('#btnEnt'); check('entregar exige clase', 'únete' in await txt('#entE')); await p.fill('#inCl', url); await p.click('#fCl button'); await h.esp("S.clase&&$('entE').textContent.includes('unido')"); await p.fill('#alN', '=Ana Núñez Vera'); await ev(PRACT, [.85, 40]); n = await h.descarga('#btnEnt', TMP/'ana.json'); check('entrega cifrada', n.startswith('vinia_ana_nunez_vera_') and 'Núñez' not in (TMP/'ana.json').read_text()); await h.descarga('#cpD', TMP/'copia.json'); check('la copia no lleva claves', 'sk-test' not in (TMP/'copia.json').read_text()); base = await ev("JSON.stringify(S)")
        await ev("()=>{S={...S,aid:uid('a')+uid(),al:{n:'Blas Soto Ríos',id:''},...inicial()}}"); await ev(PRACT, [.5, 30]); await ev("S.ev[3].ok=!S.ev[3].ok;go(7)"); await h.descarga('#btnEnt', TMP/'blas.json')
        X = '<img src=x onerror=window.XSS=1>'; await ev("x=>{S={...S,aid:'x1',al:{n:'Zz '+x+' Malo',id:x},...inicial(),ev:[{k:'c',id:'barolo',sem:'a',r:{u:x,z:x,c:x,p:x},ok:true,t:1},{k:'m',id:'bor',r:x,ok:true,t:2},{k:'x',id:'sim',sem:'z',r:'no',ok:99,t:3},{k:'t',id:'g.uva.zz',r:0,ok:true,t:4},{k:'t',id:'v01',r:0,ok:true,t:'hola'}],fic:[{vino:x,z:x,ar:[x,'rosa'],col:x,int:x,ta:'9',con:x+' | # **a**'}],sub:{v:{sz:x,geo:x},pk:{d:[x]}}}}", X)
        await ev("(async()=>{const j=await cifraEntrega(S.clase,entregaActual());window._j=JSON.stringify(j)})()"); (TMP/'malo.json').write_text(await ev("_j")); j = json.loads((TMP/'ana.json').read_text()); j['d'] = j['d'][:80] + ('A' if j['d'][80] != 'A' else 'B') + j['d'][81:]; (TMP/'rota.json').write_text(json.dumps(j)); (TMP/'nada.json').write_text('{"a":1')
        # PANEL
        await ev("go(9)"); await p.fill('#paA', PASS); await p.click('#fAb button'); await p.wait_for_selector('#pfF', state='attached'); await p.set_input_files('#pfF', [str(TMP/f) for f in ('ana.json', 'blas.json', 'malo.json', 'rota.json', 'nada.json', 'copia.json', 'ana.json')]); await h.esp("$('pfI')&&$('pfI').textContent.includes('Nuevas')"); t = await txt('#pfI'); check('carga: 3 nuevas, 1 repetida y 3 rechazadas', 'Nuevas: 3' in t and 'Ya cargadas: 1' in t and all(q in t for q in ('alterada', 'no es una entrega', 'copia de seguridad')), t)
        d = {q[0][:5]: q[1:] for q in await ev("orden().map(a=>[SES.d.ent[a].alumno.n,evDe(a).nota,avisosDe(a).map(x=>x[0])])")}; check('avisos: manipulación de Blas, nada en Ana', 'dif' in d['Blas '][1] and 'cad' in d['Blas '][1] and d['=Ana '][1] == [], d)
        await p.locator('.ex-lk', has_text='Malo').click(); await ev("$$('#pfBox details').forEach(d=>d.open=true)"); await p.wait_for_timeout(250); check('entrega maliciosa: sin ejecución de código', not await ev("!!window.XSS") and await p.locator('#pfBox img').count() == 0); await p.click('#fiV')
        await p.locator('.ex-lk', has_text='Ana').click(); a0 = await ev("FICHA"); await ev("$$('#pfBox details').forEach(d=>d.open=true)"); check('panel: fichas y trabajos legibles', 'Nebbiolo' in await txt('#pfBox') and 'Pic Saint Loup' in await txt('#pfBox'))
        for i, v in enumerate((8, 5, 10)): await p.fill(f'#rf{i}', str(v)); await p.locator(f'#rf{i}').press('Tab'); await p.wait_for_timeout(80)
        for i, v in enumerate((1, 2, 2, 1.5, 1, 9)): await p.fill(f'#rs{i}', str(v)); await p.locator(f'#rs{i}').press('Tab'); await p.wait_for_timeout(80)
        check('rúbricas de la guía: fichas 7,8 y trabajos 8,5 con tope', await ev("[evDe(FICHA).p.f,evDe(FICHA).p.s].join()") == '7.8,8.5', await ev("[evDe(FICHA).p.f,evDe(FICHA).p.s].join()"))
        await p.fill('#fiNo', '11'); await p.click('#fNo button[type=submit]'); check('nota fuera de rango rechazada', '0 y 10' in await txt('#fiE')); await p.fill('#fiC', 'Repasa el Nuevo Mundo.'); await h.esp("SES.d.cal[FICHA].com"); await p.fill('#fiNo', '8,5'); await p.click('#fNo button[type=submit]'); await h.esp(f"SES.d.cal['{a0}'].ok&&FICHA!=='{a0}'"); await p.click('#fiV')
        await h.descarga('#pfCsv', TMP/'n.csv'); rw = list(csv.reader(io.StringIO((TMP/'n.csv').read_text('utf-8-sig')), delimiter=';')); check('CSV: filas, fórmulas neutralizadas y columnas de la guía', len(rw) == 4 and any(q[0].startswith("'=Ana") and q[7] == '7,8' and q[8] == '8,5' and q[10] == '8,5' for q in rw), rw); await h.descarga('#pfZip', TMP/'i.zip'); Z = zipfile.ZipFile(TMP/'i.zip'); t = '\n'.join(q.text for q in docx.Document(io.BytesIO(Z.read(next(x for x in Z.namelist() if 'ana' in x)))).paragraphs); check('ZIP con informes', len(Z.namelist()) == 3 and 'Nota confirmada: 8,5' in t, t)
        await p.click('#dCrit summary'); await p.fill('#w_s', '20'); await p.click('#cAp'); await p.wait_for_timeout(200); check('trabajos con peso: falta puntuarlos', await ev("orden().map(a=>evDe(a).nota===null).join()") in ('false,true,true', 'true,false,true', 'true,true,false'))
        raw = await ev("kv('readonly',s=>s.get('profe')).then(x=>JSON.stringify(x))"); check('entregas y notas guardadas cifradas', 'Núñez' not in raw and 'Repasa' not in raw); await ev("b=>{S=JSON.parse(b);return guardaYa()}", base); await p.reload(); await p.wait_for_timeout(500); await ev("go(9)"); check('al recargar pide la contraseña', await p.locator('#fAb').count() == 1); check('la actividad persiste', await ev("S.fic.length===1&&S.sub.v.sz==='Pic Saint Loup'&&cadenaOk(S.ev)"))
        await ev("S.ev=[];S.fic=[];go(7)"); await p.set_input_files('#cpC', str(TMP/'copia.json')); await h.esp("$('cpE').textContent.includes('restaurada')"); check('copia restaurada', await ev("S.ev.length>60&&S.fic.length===1"))
        # idiomas + accesibilidad + móvil
        await ev(AXE); V = [('go(0)', 0), ("S.atl={m:'v',modo:'e',sel:'bor',q:null};go(1)", 1), ("S.atl={m:'n',modo:'l',sel:'men',q:{id:'uru',r:'bra',t0:0}};go(1)", 1), ("S.cata={id:'qvevri',por:'nueva',sem:'q',n:3,r:{u:'ri',z:null,c:null,p:null},hecho:false,t0:0};go(2)", 2), ("S.cata={id:'qvevri',por:'nueva',sem:'q',n:3,r:{u:'ri',z:'kak',c:'t',p:'ta'},hecho:true,t0:0};go(2)", 2), ('S.fi=-1;go(3)', 3), ('S.fic=[fichaDemo()];S.fi=0;go(3)', 3), ('S.pt=null;go(4)', 4), ("S.sim={sem:'q',i:1,r:{0:1},t0:1,fin:false};go(5)", 5), ("S.sim={sem:'q',i:1,r:{0:1},t0:1,fin:true};go(5)", 5), ("S.tab='v';S.sub=subVacio();S.sub.v.sz='Languedoc';go(6)", 6), ("S.tab='p';go(6);$('pkGo').click()", 6), ('go(7)', 7), ('go(8)', 8), ('SES=null;go(9)', 9), ('abreDemo();go(9)', 9), ("abreDemo();go(9);abreFicha('demo0')", 9)]
        for l in ('es', 'en', 'pt'):
            await h.idioma(l); mal = []
            for a, s in V:
                await ev(a); await ev("$$('#app details').slice(0,12).forEach(d=>d.open=true)"); await p.wait_for_timeout(420); r = await ev("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}).then(r=>r.violations.map(v=>v.id+': '+v.nodes.slice(0,3).map(n=>n.target.join(' ')+' '+(n.any[0]?.message||'').slice(0,120)).join(' | ')))"); mal += [f'{a[:30]}: {q}' for q in r]
                t = await ev("document.querySelector('.screen.on').innerText"); mal += [f'{a[:30]}: {q}' for q in ('undefined', 'NaN', '[object') if q in t]
                if l == 'en': mal += [f'{a[:30]}: español: ' + t[max(0, t.find(q)-30):t.find(q)+40] for q in ('¿', ' los ', ' una ', ' con ') if q in t and s != 8]
                if l == 'pt': mal += [f'{a[:30]}: español: ' + t[max(0, t.find(q)-30):t.find(q)+40] for q in ('¿', ' y ', ' los ', ' una ') if q in t and s != 8]
            check(f'accesibilidad A/AA e idioma en {l} ({len(V)} vistas)', not mal, '\n   '.join(mal[:14])); await ev("paraReloj();SES=null;FICHA=null")
            for a, s in V:
                if await h.desborde_movil(f"setLang('{l}');{a}"): check(f'móvil {l}: {a[:40]}', False, 'desborde')
            check(f'móvil sin desborde en {l}', True); await ev("paraReloj();SES=null;FICHA=null")
        await h.idioma('es'); await h.ctx.set_offline(True); await ev("S.pt=null;go(4)"); await p.click('#ptBox [data-o="0"]'); await p.click('#cf2'); await p.click('#ptOk'); check('sin red: se practica igual', 'Correcto' in await txt('#ptBox')); await h.ctx.set_offline(False)
        # solo teclado: cata completa
        await ev("S.cata={id:'mosel',por:'nueva',sem:'k',n:4,r:{u:null,z:null,c:null,p:null},hecho:false,t0:0};go(2);$('selCM').focus()"); k = 0
        while not await ev("S.cata.hecho") and k < 80:
            await p.keyboard.press('Tab'); k += 1
            if await ev("(()=>{const a=document.activeElement;if(a.id==='ctOk')return true;const v=vino('mosel'),R={u:v.uv,z:v.z,c:'f',p:v.ev[0]};return !!a.dataset.k&&R[a.dataset.k]===a.dataset.v&&a.getAttribute('aria-pressed')==='false'})()"): await p.keyboard.press('Enter')
        check('cata completa solo con teclado', await ev("S.ev.at(-1).id==='mosel'&&S.ev.at(-1).ok"))
        check('sin errores de página', h.errors == [], h.errors)
        ctx = await h.browser.new_context(viewport={'width': 390, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True); await ctx.route('**/*', h._route); m = await ctx.new_page(); cdp = await ctx.new_cdp_session(m); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4}); await m.goto((ROOT/'index.html').as_uri()); await m.wait_for_selector('#cardGuia .ex-us', state='attached'); t = await m.evaluate("performance.now()"); check(f'primera pantalla útil con CPU ×4: {t/1000:.1f} s', t < 3000); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        for n, a in (('m0', 'go(0)'), ('m1', "go(1);verZona('pia');scrollTo(0,0)"), ('m2', "S.cata={id:'barolo',por:'nueva',sem:'q',n:3,r:{u:'ne',z:null,c:null,p:null},hecho:false,t0:0};go(2)"), ('m3', 'S.fic=[fichaDemo()];S.fi=0;go(3)'), ('m9', 'abreDemo();go(9)')): await m.evaluate(a); await m.wait_for_timeout(500); await m.evaluate('scrollTo(0,0)'); await m.screenshot(path=str(CAP/f'{n}.png'), full_page=True)
    print(f'\n{sum(res)}/{len(res)}'); return all(res)
if __name__ == '__main__': sys.exit(0 if asyncio.run(main()) else 1)
