from pathlib import Path
from datetime import date,timedelta
from uuid import uuid4
import base64,html
import streamlit as st
from datos import ROOMS,MENU,EXPERIENCES,REWARDS,STAMPS,LEVELS
from fidelizacion import initial,level,award,redeem

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='ANDEN 1900 | El andén te espera',page_icon='🚂',layout='centered',initial_sidebar_state='collapsed')
st.markdown('<style>'+ (ROOT/'styles.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
S=st.session_state
PAGES=['Inicio','Explorar','Mi viaje','Pasaporte','Perfil']
if 'wallet' not in S:
    S.wallet=initial(); S.bookings=[]; S.requests=[]; S.prefs={'name':'Valeria Torres','occasion':'Escapada en pareja','interests':['Gastronomía','Cultura'],'food':'','room':''}; S.page='Inicio'; S.survey=None

def esc(v): return html.escape(str(v))
def img(name):
    p=ROOT/'assets'/name
    if p.exists(): st.image(str(p),use_container_width=True)
def hero(name,kicker,title,description):
    p=ROOT/'assets'/name
    bg='linear-gradient(0deg,#181510ed,#18151012)'
    if p.exists(): bg+=',url(data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()+')'
    st.markdown(f'<div class="hero" style="background-image:{bg}"><div class="kicker">{esc(kicker)}</div><h1>{esc(title)}</h1><p>{esc(description)}</p></div>',unsafe_allow_html=True)
def go(page): S.page=page; S.nav=page

def booking(kind,name,when,price,**kwargs):
    b=dict(id='A1900-'+uuid4().hex[:6].upper(),kind=kind,name=name,when=str(when),price=price,status='Reservado',**kwargs)
    S.bookings.append(b); return b

def ticket(b):
    st.markdown(f'<div class="ticket"><div class="serial">ANDEN 1900 · BOLETO DIGITAL</div><h3>{esc(b["name"])}</h3><b>Pasajera/o:</b> {esc(S.prefs["name"])}<br><b>Fecha:</b> {esc(b["when"])}<br><b>Código:</b> {esc(b["id"])}<br><b>Importe demo:</b> ${b["price"]:.2f}<hr><div class="smallnote">Destino: experiencias · Confirmación simulada · Sin validez comercial</div></div>',unsafe_allow_html=True)

def complete(b):
    if b['status']!='Reservado': return
    w=S.wallet; stamps=[]; bonus=0
    if b['kind']=='Alojamiento':
        w['visits']+=1; stamps=['Mi primer viaje']+(['Historias compartidas'] if w['visits']>=2 else [])
    elif b['kind']=='Gastronomía': stamps=['Sabores de Ambato']
    else:
        bonus=b.get('bonus',0)
        if b.get('category') in ('Cultura','Historia'): stamps.append('Raíces ambateñas')
        if bonus==100: stamps.append('Aventura sobre rieles')
    award(w,b['id'],int(b['price']*5)+bonus,b['name'],stamps); b['status']='Completado'

# Brand and main navigation
left,right=st.columns([1,2],vertical_alignment='center')
with left: img('logo.png')
with right: st.markdown('<div class="kicker">Ambato · Ecuador</div><div style="font-family:Georgia;font-size:1.1rem">Más que hospedarse, es vivir el viaje.</div>',unsafe_allow_html=True)
if 'nav' not in S: S.nav=S.page
st.radio('Navegación',PAGES,key='nav',horizontal=True,label_visibility='collapsed',on_change=lambda: S.update(page=S.nav))
page=S.page
if page=='Inicio':
    hero('tren.jpg','El andén te espera',f'Bienvenida, {S.prefs["name"].split()[0] or "viajera"}.','Un viaje por la historia, los sabores y la esencia de Ambato.')
    st.button('Comienza tu viaje →',type='primary',use_container_width=True,on_click=go,args=('Explorar',))
    st.markdown('### Tu próxima parada')
    a,b=st.columns(2)
    with a:
        img('suite.jpg'); st.markdown('**Del andén al camarote**'); st.caption('Descansa entre historias.'); st.button('Descubrir camarotes',on_click=go,args=('Explorar',),use_container_width=True)
    with b:
        img('comedor.jpg'); st.markdown('**Sabores sobre rieles**'); st.caption('La esencia de Ambato a la mesa.'); st.button('Explorar gastronomía',on_click=go,args=('Explorar',),use_container_width=True)
    st.markdown('### Pensado para ti')
    interests=S.prefs['interests']; suggestions=[e for e in EXPERIENCES if e[1] in interests or (S.prefs['occasion'] in ('Aniversario','Escapada en pareja') and e[1]=='Romance')]
    for e in suggestions[:3]: st.markdown(f'**{e[0]}** · {e[3]} h · ${e[2]}'); st.caption(e[5])
    w=S.wallet; st.markdown(f'<div class="pass"><div class="kicker">Pasaporte 1900</div><h2>{esc(level(w["lifetime"])[1])}</h2><strong>{w["balance"]}</strong> millas disponibles</div>',unsafe_allow_html=True)
    st.button('Abrir mi pasaporte',on_click=go,args=('Pasaporte',),use_container_width=True)
    st.caption('Hotel temático de experiencias · Propuesta académica · Reservas, precios y beneficios simulados.')
elif page=='Explorar':
    st.title('Descubre ANDEN 1900')
    tab1,tab2,tab3=st.tabs(['Camarotes','Coche comedor','Ambato'])
    with tab1:
        hero('suite.jpg','Del andén al camarote','Descansa entre historias','Viaja al pasado sin renunciar a la comodidad.')
        for r in ROOMS:
            with st.container(border=True):
                c,d=st.columns([1,1.2]);
                with c: img(r['image'])
                with d: st.markdown(f'**{r["name"]}**'); st.caption(r['desc']); st.write(f'${r["price"]} / noche · hasta {r["capacity"]} huéspedes')
        with st.form('roomform'):
            room=st.selectbox('Elige tu camarote',[r['name'] for r in ROOMS]); r=next(x for x in ROOMS if x['name']==room)
            start=st.date_input('Llegada',date.today()+timedelta(days=1),min_value=date.today()); end=st.date_input('Salida',date.today()+timedelta(days=2),min_value=date.today()); guests=st.number_input('Huéspedes',min_value=1,max_value=2,value=2); submit=st.form_submit_button('Confirmar reserva simulada',type='primary',use_container_width=True)
        if submit:
            if end<=start: st.error('La salida debe ser posterior a la llegada.')
            else:
                b=booking('Alojamiento',room,start,r['price']*(end-start).days,end=str(end),guests=guests); st.success('¡Tu boleto al pasado está listo!'); ticket(b)
    with tab2:
        hero('comedor.jpg','A la mesa en el coche comedor','Sabores sobre rieles','La gastronomía como una forma de descubrir Ambato.')
        cat=st.selectbox('Explora el menú',['Todos']+list(dict.fromkeys(x[0] for x in MENU)))
        for category,name,price,desc in MENU:
            if cat in ('Todos',category): st.markdown(f'**{name} — ${price:.2f}**'); st.caption(desc)
        with st.form('diningform'):
            food=st.selectbox('Experiencia o plato de referencia',[x[1] for x in MENU]); ddate=st.date_input('Fecha de mesa',date.today()+timedelta(days=1),min_value=date.today()); hour=st.selectbox('Horario',['08:00','09:00','12:30','14:00','19:00','20:00']); people=st.number_input('Personas',1,8,2); restrictions=st.text_input('Preferencias alimentarias (demo)',value=S.prefs['food']); sub=st.form_submit_button('Reservar mesa',type='primary',use_container_width=True)
        if sub:
            price=next(x[2] for x in MENU if x[1]==food); b=booking('Gastronomía',food,f'{ddate} · {hour}',price*people,guests=people,notes=restrictions); st.success('Mesa añadida a Mi viaje.'); ticket(b)
    with tab3:
        hero('ambato.jpg','Próxima parada','Ambato','Descubre el patrimonio, los sabores y la cultura local.')
        filt=st.selectbox('Filtrar por intereses',['Todos','Gastronomía','Cultura','Historia','Romance','Naturaleza']); day=st.date_input('Día de la experiencia',date.today()+timedelta(days=1),min_value=date.today()); hour=st.selectbox('Hora de inicio',['09:00','11:00','15:00','17:00','19:00']); qty=st.number_input('Participantes',1,8,2)
        for i,e in enumerate(EXPERIENCES):
            if filt not in ('Todos',e[1]): continue
            with st.container(border=True):
                c,d=st.columns([1,1.2]);
                with c: img(e[4])
                with d: st.markdown(f'**{e[0]}**'); st.caption(e[5]); st.write(f'{e[3]} h · ${e[2]} por persona'); st.caption(f'+{e[6]} millas extra al completar')
                if st.button('Añadir al itinerario',key=f'exp{i}',use_container_width=True):
                    if any(b['name']==e[0] and b['when']==f'{day} · {hour}' and b['status']!='Cancelado' for b in S.bookings): st.warning('Esta experiencia ya está en tu itinerario para ese horario.')
                    else: booking('Experiencia',e[0],f'{day} · {hour}',e[2]*qty,category=e[1],bonus=e[6],guests=qty); st.success('Experiencia añadida a Mi viaje.')
    st.caption('Tarifas, horarios, servicios y recorridos propuestos para la demostración; no constituyen disponibilidad real.')
elif page=='Mi viaje':
    st.title('El recorrido de tu viaje'); st.caption('Cada estación guarda una historia. Gestiona tus reservas desde aquí.')
    active=[b for b in S.bookings if b['status']!='Cancelado']; st.metric('Total de reservas (demo)',f'${sum(b["price"] for b in active):.2f}')
    if not S.bookings: st.info('Tu itinerario está vacío. Explora los camarotes, el coche comedor y Ambato.'); st.button('Planificar mi viaje',on_click=go,args=('Explorar',))
    for b in sorted(S.bookings,key=lambda b:b['when']):
        st.markdown(f'<div class="station"><b>{esc(b["name"])}</b><br>{esc(b["when"])} · {esc(b["status"])}</div>',unsafe_allow_html=True)
        with st.expander(f'Ver boleto · {b["id"]}'):
            ticket(b)
            if 'end' in b: st.write('Salida:',b['end'])
            st.write('Personas:',b.get('guests',1))
            if b['status']=='Reservado':
                with st.form('edit'+b['id']):
                    newday=st.date_input('Nueva fecha',date.fromisoformat(b['when'][:10]),min_value=min(date.today(),date.fromisoformat(b['when'][:10]))); ok=st.form_submit_button('Modificar fecha')
                if ok:
                    if 'end' in b:
                        delta=date.fromisoformat(b['end'])-date.fromisoformat(b['when'][:10]); b['end']=str(newday+delta)
                    b['when']=str(newday)+b['when'][10:]; st.rerun()
                c,d=st.columns(2)
                with c: st.button('Simular servicio completado',key='done'+b['id'],on_click=complete,args=(b,),type='primary')
                with d:
                    if st.button('Cancelar',key='cancel'+b['id']): b['status']='Cancelado'; st.rerun()
    st.markdown('### Jefe de estación'); st.caption('Estamos para ayudarte a disfrutar tu viaje.')
    with st.form('concierge'):
        req=st.selectbox('¿En qué podemos ayudarte?',['Limpieza del camarote','Almohadas adicionales','Organizar una sorpresa','Recomendaciones turísticas','Consultar horarios','Asistencia']); detail=st.text_area('Detalles opcionales (demo)'); ok=st.form_submit_button('Enviar solicitud simulada')
    if ok: S.requests.append((req,detail)); st.success('Tu solicitud fue registrada en la demostración.')
    for req,detail in S.requests: st.write(f'✓ {req}'); st.caption(detail or 'Solicitud recibida')
elif page=='Pasaporte':
    w=S.wallet; current=level(w['lifetime']); nextlevel=next((l for l in LEVELS if l[0]>w['lifetime']),None)
    st.title('Pasaporte 1900'); st.caption('Historias que viajan contigo')
    st.markdown(f'<div class="pass"><div class="kicker">{esc(S.prefs["name"])} · Miembro 1900</div><h2>{esc(current[1])}</h2><strong>{w["balance"]}</strong> millas disponibles</div>',unsafe_allow_html=True)
    st.write(f'**{w["lifetime"]} millas acumuladas** · {current[2]}')
    if nextlevel: st.progress(min(1,(w['lifetime']-current[0])/(nextlevel[0]-current[0]))); st.caption(f'Te faltan {nextlevel[0]-w["lifetime"]} millas para {nextlevel[1]}.')
    else: st.progress(1.0); st.caption('Has alcanzado el nivel máximo.')
    a,b,c=st.tabs(['Sellos','Recompensas','Mis millas'])
    with a:
        st.subheader('Colecciona historias'); st.write(f'{len(w["stamps"])} de {len(STAMPS)} sellos · Colección completa: 200 millas adicionales.')
        for start in (0,3):
            cols=st.columns(3)
            for col,(name,(symbol,desc)) in zip(cols,list(STAMPS.items())[start:start+3]):
                with col:
                    earned=name in w['stamps']; st.markdown(f'<div class="stamp {"earned" if earned else ""}">{symbol}</div><div class="stamp-label">{name}</div><div class="stamp-caption">{"Obtenido" if earned else desc}</div>',unsafe_allow_html=True)
        st.info('Completa reservas desde Mi viaje para obtener millas y sellos en esta demostración.')
    with b:
        st.subheader('La estación de premios')
        for i,(name,cost) in enumerate(REWARDS):
            with st.container(border=True):
                st.markdown(f'**{name}** · {cost} millas')
                if w['balance']<cost: st.caption(f'Te faltan {cost-w["balance"]} millas.')
                else:
                    with st.form(f'redeem{i}'):
                        accept=st.checkbox('Confirmo el canje de esta recompensa',key=f'accept{i}'); ok=st.form_submit_button('Canjear millas',type='primary')
                    if ok:
                        if not accept: st.warning('Confirma el canje primero.')
                        elif redeem(w,name,cost,'CANJE-'+uuid4().hex[:8].upper()): S.last_reward=name; st.rerun()
        if S.get('last_reward'): st.success('Último canje: '+S.last_reward)
        for r in w['redemptions']: st.caption(f'{r["name"]} · {r["code"]} · {r["cost"]} millas')
    with c:
        for threshold,name,benefits in LEVELS: st.markdown(f'**{name} · desde {threshold:,} millas**'); st.caption(benefits)
        st.write('**Cómo ganas millas:** 5 por dólar elegible, 50 por experiencia y 100 por ruta temática (bonos demostrativos).')
        if st.button('Simular referido con primera estadía completada',disabled='referido-demo' in w['events']): award(w,'referido-demo',100,'Referido con estadía completada'); st.rerun()
        st.subheader('Historial')
        for label,amount in reversed(w['history']): st.write(f'{label} · {amount:+d} millas')
elif page=='Perfil':
    st.title('Cada viaje cuenta una historia'); st.caption('Personaliza tu experiencia. Usa solamente datos ficticios en la demostración.')
    with st.form('prefs'):
        name=st.text_input('Nombre demostrativo',S.prefs['name'],max_chars=50); occasions=['Escapada en pareja','Aniversario','Cumpleaños','Viaje cultural','Descanso','Otro']; occ=st.selectbox('Motivo del viaje',occasions,index=occasions.index(S.prefs['occasion'])); interests=st.multiselect('Tus intereses',['Gastronomía','Cultura','Historia','Romance','Naturaleza'],default=S.prefs['interests']); food=st.text_input('Preferencias alimentarias (demo)',S.prefs['food']); room=st.text_input('Preferencias de camarote (demo)',S.prefs['room']); save=st.form_submit_button('Guardar preferencias',type='primary')
    if save: S.prefs.update(name=name.strip() or 'Valeria Torres',occasion=occ,interests=interests,food=food,room=room); st.success('Preferencias actualizadas. Tus recomendaciones se adaptarán a ellas.')
    st.subheader('Historias sobre rieles'); img('recuerdos.jpg'); st.write('Algunos viajes terminan, pero sus historias permanecen.'); st.write(f'Estadías completadas: {S.wallet["visits"]} (incluye una visita demo inicial).')
    st.download_button('Descargar mi postal de recuerdos',data=f'ANDEN 1900\n{S.prefs["name"]}\nAlgunos viajes terminan, pero sus historias permanecen.\nAmbato, Ecuador\nSellos: '+', '.join(S.wallet['stamps']),file_name='postal-anden1900.txt',mime='text/plain')
    with st.form('survey'):
        score=st.slider('¿Cómo calificarías tu experiencia?',1,5,5); comments=st.text_area('Cuéntanos más (opcional)'); ok=st.form_submit_button('Enviar opinión simulada')
    if ok: S.survey=(score,comments); st.success('Gracias por compartir tu historia.')
    st.divider(); st.caption('Los datos se guardan solamente en la sesión. No se envían reservas ni pagos reales.')
    if st.button('Reiniciar demostración'):
        for k in list(S.keys()): del S[k]
        st.rerun()
st.divider(); st.caption('ANDEN 1900 · Proyecto académico de Introducción al Marketing, USFQ. Prototipo con datos simulados, no es un hotel operativo.')
