from pathlib import Path
from datetime import date,timedelta
from uuid import uuid4
import base64,html
from functools import lru_cache
import streamlit as st
from datos import ROOMS,MENU,EXPERIENCES,REWARDS,STAMPS,LEVELS
from fidelizacion import initial,level,award,redeem
from boleto import render_ticket

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='ANDÉN 1900 | El andén te espera',page_icon='🚂',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>'+ (ROOT/'styles.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
S=st.session_state
PAGES=['Inicio','Explorar','Mi viaje','Pasaporte','Perfil']
if 'wallet' not in S:
    S.wallet=initial(); S.bookings=[]; S.requests=[]; S.prefs={'name':'Valeria Torres','occasion':'Escapada en pareja','interests':['Gastronomía','Cultura'],'food':'','room':''}; S.page='Inicio'; S.traveler_review_saved=None

def esc(v): return html.escape(str(v))
def asset(name):
    p=ROOT/'assets'/name
    return p if p.exists() else ROOT/name

@lru_cache(maxsize=40)
def datauri(name):
    p=asset(name)
    if not p.is_file(): return ''
    mime='image/png' if p.suffix.lower()=='.png' else 'image/jpeg'
    return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()

# Grabados locales del Pasaporte 1900; no interviene en la lógica de fidelización.
STAMP_ART = {
    'Mi primer viaje': 'sello_primer_viaje.png',
    'Sabores de Ambato': 'sello_sabores_ambato.png',
    'Raíces ambateñas': 'sello_raices_ambatenas.png',
    'Aventura sobre rieles': 'sello_aventura_rieles.png',
    'Historias compartidas': 'sello_historias_compartidas.png',
    'El gran viajero': 'sello_gran_viajero.png',
}

def stamp_card(name, desc, earned):
    uri = datauri(STAMP_ART.get(name, '')) if name in STAMP_ART else ''
    state = 'earned' if earned else 'pending'
    # 150 × 68 units inside an ellipse of radii 91 × 69: ~52% of interior area.
    art = (f'<image class="stamp-engraving" href="{uri}" x="25" y="44" width="150" height="68" preserveAspectRatio="xMidYMid meet"/>' if uri else '<text x="100" y="80" text-anchor="middle" font-size="9" fill="#68594a">Grabado no disponible</text>')
    return (f'<article class="engraved-stamp-card {state}">'
        f'<svg class="engraved-stamp" viewBox="0 0 200 156" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(name)}" preserveAspectRatio="xMidYMid meet">'
        '<ellipse class="stamp-outer" cx="100" cy="78" rx="96" ry="74" fill="#f8f3e2" stroke-width="2.2"/>'
        '<ellipse class="stamp-inner" cx="100" cy="78" rx="91" ry="69" fill="none" stroke-width=".8"/>'
        '<ellipse class="stamp-beads" cx="100" cy="78" rx="88" ry="66" fill="none" stroke-width=".9" stroke-dasharray=".7 2.8"/>'
        '<text class="stamp-brand" x="100" y="32" text-anchor="middle" font-family="Georgia,serif" font-size="12.4" font-weight="bold" letter-spacing="1.2">ANDÉN 1900</text>'
        '<path class="stamp-rule" d="M62 38H138 M71 117H129" fill="none" stroke-width=".8"/>'
        f'{art}'
        '<text class="stamp-place" x="100" y="132" text-anchor="middle" font-family="Georgia,serif" font-size="10.5" font-weight="bold" letter-spacing="2.1">AMBATO</text>'
        '</svg>'
        f'<div class="engraved-stamp-name">{esc(name)}</div>'
        f'<div class="engraved-stamp-status">{"Obtenido" if earned else "Pendiente"}</div>'
        f'<div class="engraved-stamp-desc">{esc(desc)}</div></article>')

def img(name):
    p=asset(name)
    if p.is_file(): st.image(str(p),use_container_width=True)
    else: st.markdown('<div class="image-placeholder">ANDÉN 1900 · Archivo visual no disponible</div>',unsafe_allow_html=True)

def photo_card(name,tag,title,desc,meta=''):
    uri=datauri(name)
    style=f' style="background-image:linear-gradient(0deg,rgba(19,15,11,.91),rgba(19,15,11,.03) 85%),url({uri})"' if uri else ''
    st.markdown(f'<article class="journey-card"{style}><div class="card-tag">{esc(tag)}</div><div class="journey-copy"><h3>{esc(title)}</h3><p>{esc(desc)}</p>{f"<span class=card-meta>{esc(meta)}</span>" if meta else ""}</div></article>',unsafe_allow_html=True)

def editorial_card(image,title,description,details,bonus=None):
    uri=datauri(image)
    visual=f'<img src="{uri}" alt="{esc(title)}" loading="lazy">' if uri else '<div class="editorial-placeholder">ANDÉN 1900</div>'
    duration_icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/></svg>'
    people_icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5v1"/></svg>'
    star_icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9Z"/></svg>'
    parts=details.split(' · ',1)
    if bonus is not None and len(parts)==2:
        meta=f'<span>{duration_icon}{esc(parts[0])}</span><span>{people_icon}{esc(parts[1])}</span>'
    else:
        meta=f'<span>{esc(details)}</span>'
    extra=f'<div class="editorial-bonus">{star_icon}<span>{esc(bonus)}</span></div>' if bonus else ''
    card_class = "editorial-card editorial-experience" if bonus is not None else "editorial-card"
    st.markdown(f'<article class="{card_class}"><div class="editorial-image">{visual}</div><div class="editorial-copy"><h3>{esc(title)}</h3><div class="editorial-rule"></div><p class="editorial-description">{esc(description)}</p><div class="editorial-meta">{meta}</div>{extra}</div></article>',unsafe_allow_html=True)

def hero(name,kicker,title,description):
    uri=datauri(name)
    photo=f'<img src="{uri}" alt="{esc(title)}">' if uri else '<div class="image-placeholder">ANDÉN 1900</div>'
    hero_class = "hero hero-ambato" if name == "ambato.jpg" else "hero"
    st.markdown(f'<section class="{hero_class}">{photo}<div class="hero-plate"><span>{esc(kicker)}</span><h1>{esc(title)}</h1><p>{esc(description)}</p></div></section>',unsafe_allow_html=True)

# v5.3 — cierre narrativo del viaje; utiliza los datos actuales de la sesión.
def memory_postcard(name, visits, stamps):
    uri = datauri('historia_rieles.jpg')
    stay = f'{visits} estadía{"" if visits == 1 else "s"} completada{"" if visits == 1 else "s"}'
    message = 'Algunos viajes terminan, pero sus historias permanecen.'
    photo = f'<img src="{uri}" alt="Álbum ferroviario antiguo junto a la ventana de un vagón">' if uri else '<div class="memory-photo-fallback">ANDÉN 1900 · Archivo de recuerdos</div>'
    seal_art = datauri('sello_raices_ambatenas.png')
    seal_detail = f'<image href="{seal_art}" x="24" y="33" width="52" height="29" preserveAspectRatio="xMidYMid meet"/>' if seal_art else '<path d="M24 50h52M24 54h52"/>'
    mark = f'<svg class="memory-postmark" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="44"/><circle cx="50" cy="50" r="40" stroke-dasharray="1 3"/>{seal_detail}<text x="50" y="22" text-anchor="middle">ANDÉN 1900</text><text x="50" y="72" text-anchor="middle">AMBATO</text></svg>'
    card = (f'<article class="memory-postcard" aria-label="Postal de recuerdos">'
            f'<div class="memory-photo">{photo}</div><div class="memory-paper">'
            f'<div class="memory-kicker">CORRESPONDENCIA FERROVIARIA · AMBATO</div>'
            f'<h3>Un recuerdo de tu viaje</h3><div class="memory-rule"></div>'
            f'<div class="memory-person">Para {esc(name)}</div><p>{message}</p>'
            f'<div class="memory-stay">{esc(stay)}</div><div class="memory-collection">{len(stamps)} de {len(STAMPS)} sellos en tu colección</div>'
            f'<div class="memory-signature">Cada viaje cuenta una historia.</div>{mark}</div></article>')
    return card


def postcard_download(name, visits, stamps):
    # SVG independiente: imagen incrustada, sin botones ni navegación.
    from textwrap import wrap
    uri = datauri('historia_rieles.jpg')
    stay = f'{visits} estadía{"" if visits == 1 else "s"} completada{"" if visits == 1 else "s"}'
    lines = wrap('Para '+name, width=37, break_long_words=True, break_on_hyphens=False) or ['Para el viajero']
    line_y = 429
    name_svg = ''.join(f'<text x="450" y="{line_y+i*29}" text-anchor="middle" font-size="25" font-weight="bold">{esc(line)}</text>' for i,line in enumerate(lines))
    y = line_y + len(lines)*29 + 8
    height = y + 139
    picture = f'<image href="{uri}" x="38" y="38" width="824" height="270" preserveAspectRatio="xMidYMid slice" clip-path="url(#photo)"/>' if uri else '<text x="450" y="170" text-anchor="middle" font-size="30">ANDÉN 1900 · Archivo de recuerdos</text>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">'
            f'<title>Postal de recuerdos de {esc(name)}</title><desc>Sellos: {esc(", ".join(stamps))}. Estadías de demostración.</desc>'
            '<defs><clipPath id="photo"><rect x="38" y="38" width="824" height="270" rx="9"/></clipPath><linearGradient id="paper" x2="0.9" y2="1"><stop stop-color="#F8F3E2"/><stop offset="1" stop-color="#EDE8D4"/></linearGradient></defs>'
            f'<rect width="900" height="{height}" rx="18" fill="#85201A"/><rect x="12" y="12" width="876" height="{height-24}" rx="12" fill="url(#paper)" stroke="#B49B69" stroke-width="3"/><rect x="22" y="22" width="856" height="{height-44}" rx="8" fill="none" stroke="#B49B69"/>'
            f'<g font-family="Georgia,serif" fill="#85201A">{picture}<rect x="38" y="38" width="824" height="270" rx="9" fill="none" stroke="#B49B69" stroke-width="2"/>'
            '<text x="450" y="336" text-anchor="middle" font-size="14" letter-spacing="2">CORRESPONDENCIA FERROVIARIA · AMBATO</text>'
            '<text x="450" y="377" text-anchor="middle" font-size="34" font-weight="bold">Un recuerdo de tu viaje</text><path d="M130 396H420M480 396H770" stroke="#B49B69"/><path d="m450 390 6 6-6 6-6-6z" fill="#B49B69"/>'
            f'{name_svg}<text x="450" y="{y}" text-anchor="middle" font-size="20" font-style="italic" fill="#25241F">Algunos viajes terminan, pero sus historias permanecen.</text>'
            f'<text x="450" y="{y+37}" text-anchor="middle" font-size="23" font-weight="bold">{esc(stay)}</text><text x="450" y="{y+60}" text-anchor="middle" font-size="16" fill="#25241F">{len(stamps)} de {len(STAMPS)} sellos en tu colección</text>'
            f'<text x="450" y="{y+90}" text-anchor="middle" font-size="20" font-style="italic" fill="#25241F">Cada viaje cuenta una historia.</text><text x="450" y="{y+113}" text-anchor="middle" font-size="12" letter-spacing="1" fill="#25241F">ANDÉN 1900 · RECUERDO DE VIAJE</text></g></svg>').encode('utf-8')

def go(page,section=None):
    S.page=page; S.nav=page
    if section and page=='Explorar':
        S.explore_section=section; S.explore_choice=section
    elif page=='Mi viaje':
        S.trip_section=section or 'Mis boletos'; S.trip_choice=S.trip_section

def menu_item(label,subtitle,icon,page,section=None,key=None):
    with st.container(key=key or 'menu_'+page.replace(' ','_')+str(section),border=True):
        st.button(label,icon=icon,on_click=go,args=(page,section),use_container_width=True,key=(key or label)+'_btn')
        st.markdown(f'<div class="menu-detail">{esc(subtitle)}</div>',unsafe_allow_html=True)

def panel(title,desc):
    st.markdown(f'<div class="panel-title"><h2>{esc(title)}</h2><p>{esc(desc)}</p></div>',unsafe_allow_html=True)

def nav_change():
    S.page=S.nav


def heading(number,title,desc=''):
    st.markdown(f'<div class="section-head"><span>{esc(number)}</span><div><h2>{esc(title)}</h2><p>{esc(desc)}</p></div></div>',unsafe_allow_html=True)

def passport_card(w, *, overview=False):
    current=level(w['lifetime']); nxt=next((l for l in LEVELS if l[0]>w['lifetime']),None)
    progress=100 if nxt is None else max(0,min(100,round(100*(w['lifetime']-current[0])/(nxt[0]-current[0]))))
    message='Nivel máximo alcanzado' if nxt is None else f'{nxt[0]-w["lifetime"]:,} millas para {nxt[1]}'
    logo=datauri('pasaporte_logo_dorado.png')
    mountain=datauri('pasaporte_montana_dorada.png')
    engraving=datauri('pasaporte_grabado.png')
    seal=datauri('sello_raices_ambatenas.png')
    logo_html=f'<img class="pc-logo" src="{logo}" alt="ANDÉN 1900">' if logo else '<div class="pc-logo-text">ANDÉN 1900</div>'
    mountain_html=f'<img class="pc-mountain" src="{mountain}" alt="">' if mountain else ''
    engraving_html=f'<img class="pc-engraving" src="{engraving}" alt="Grabado ferroviario de locomotora y montañas">' if engraving else ''
    seal_html=f'<image href="{seal}" x="27" y="36" width="66" height="43" preserveAspectRatio="xMidYMid meet"/>' if seal else ''
    # Reinterpret the ticket's thin acanthus ornament at small scale, entirely inside its frame.
    corner='<svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round"><path d="M3 61V3h58M8 50C9 28 25 13 48 10S59 21 49 23C41 24 40 15 46 15M10 43C30 41 34 24 22 23C12 23 13 34 20 31M24 24C38 32 47 27 45 19M9 55Q24 52 30 37" stroke-width="1.5"/><path d="M16 38Q9 21 23 25Q30 32 16 38M30 19Q28 7 40 10Q45 16 30 19M27 36Q40 28 45 36Q37 43 27 36" fill="currentColor" stroke-width=".5"/></svg>'
    corners=''.join(f'<span class="pc-corner pc-corner-{pos}">{corner}</span>' for pos in ('tl','tr','bl','br'))
    coins='<svg viewBox="0 0 36 36" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7"><ellipse cx="22" cy="8" rx="10" ry="4"/><path d="M12 8v8m20-8v16c0 3-4 5-10 5M12 13c0 5 20 5 20 0M21 19c6 1 11-1 11-3"/><ellipse cx="11" cy="20" rx="9" ry="4"/><path d="M2 20v9c0 5 18 5 18 0v-9M2 25c0 5 18 5 18 0"/></svg>'
    stamp='<svg viewBox="0 0 36 36" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m5 6 26 0v24H5l1-3-2-3 2-3-2-3 2-3-2-3z" stroke-dasharray="3 1"/><path d="m18 10 2.5 5.4 6 .7-4.4 4 1.2 6-5.3-3-5.3 3 1.2-6-4.4-4 6-.7z" fill="currentColor" stroke="none"/></svg>'
    seal_svg=f'<svg class="pc-postmark" viewBox="0 0 120 120" aria-label="Sello editorial ANDÉN 1900, Ambato" role="img"><circle cx="60" cy="60" r="54" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="60" cy="60" r="50" fill="none" stroke="currentColor" stroke-width=".8" stroke-dasharray="1 2"/><path d="M34 33h52M34 86h52" stroke="currentColor" stroke-width=".7"/>{seal_html}<text x="60" y="29" text-anchor="middle" font-family="Georgia,serif" font-size="10" font-weight="bold" letter-spacing=".5" fill="currentColor">ANDÉN 1900</text><text x="60" y="99" text-anchor="middle" font-family="Georgia,serif" font-size="10" font-weight="bold" letter-spacing="1" fill="currentColor">AMBATO</text></svg>'
    markup=(f'<section class="pc-book" aria-label="Pasaporte de viajero ANDÉN 1900">'
        f'<div class="pc-cover">{corners}<div class="pc-cover-body">{logo_html}<span class="pc-location">AMBATO · ECUADOR</span><div class="pc-rule" aria-hidden="true"><span>◆</span></div><div class="pc-cover-title">PASAPORTE<br><strong>1900</strong></div>{mountain_html}</div></div>'
        f'<div class="pc-page">{corners}<div class="pc-page-grid"><div class="pc-details"><h2>{esc(current[1])}</h2><div class="pc-rule" aria-hidden="true"><span>◆</span></div><div class="pc-guest">{esc(S.prefs["name"])}</div>'
        f'<div class="pc-metrics"><div class="pc-metric pc-mile">{coins}<div><strong>{w["balance"]:,}</strong><small>Millas disponibles</small></div></div><div class="pc-metric pc-stamps">{stamp}<div><strong>{len(w["stamps"])}/{len(STAMPS)}</strong><small>Sellos obtenidos</small></div></div></div>'
        f'<div class="pc-track" role="progressbar" aria-label="Progreso al siguiente nivel" aria-valuenow="{progress}" aria-valuemin="0" aria-valuemax="100"><div style="width:{progress}%"></div></div><div class="pc-next">{esc(message)}</div></div>'
        f'<div class="pc-art">{seal_svg}{engraving_html}</div></div><div class="pc-motto">Cada viaje cuenta una historia.</div></div></section>')
    if overview:
        markup = '<div class="pc-overview-spacing">'+markup+'</div>'
    st.markdown(markup,unsafe_allow_html=True)

def booking(kind,name,when,price,**kwargs):
    b=dict(id='A1900-'+uuid4().hex[:6].upper(),kind=kind,name=name,when=str(when),price=price,status='Reservado',**kwargs)
    S.bookings.append(b); return b

def confirmation_ticket_svg(b, guest):
    # Independent SVG matching the confirmation card; no external assets required.
    def text(x,y,value,size=20,color='#25241F',family='Arial,sans-serif',weight='normal',anchor='start',limit=0,spacing=0):
        value=str(value)
        fit=f' textLength="{limit}" lengthAdjust="spacingAndGlyphs"' if limit and len(value)*size*.65>limit else ''
        return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}"{fit}>{esc(value)}</text>'
    serif='Georgia,serif'; red='#85201A'; gold='#B49B69'
    uri=datauri('logo.png')
    logo=f'<image href="{uri}" x="414" y="49" width="172" height="88" preserveAspectRatio="xMidYMid meet"/>' if uri else text(500,105,'ANDÉN 1900',30,red,serif,'bold','middle')
    fields=[('HUÉSPED',guest),('PERSONAS',b.get('guests',1)),('FECHA / HORA',b['when']),('SALIDA',b.get('end','')),('IMPORTE',f'${b["price"]:.2f}'),('ESTADO',b['status'])]
    cells=[]
    for i,(label,value) in enumerate(fields):
        if label=='SALIDA' and not value: continue
        x=50+460*(i%2); y=289+75*(i//2)
        cells.append(text(x,y,label,16,'#625848',serif,'bold',spacing=1.4))
        cells.append(text(x,y+31,value,22,weight='bold',limit=435))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="670" viewBox="0 0 1000 670">'
            f'<title>Boleto digital {esc(b["id"])}</title><rect width="1000" height="670" rx="22" fill="{red}"/>'
            f'<rect x="24" y="24" width="952" height="622" rx="12" fill="#F8F3E2" stroke="{gold}" stroke-width="3"/>'
            f'<rect x="34" y="34" width="932" height="602" rx="4" fill="none" stroke="{gold}"/>{logo}'
            +text(500,174,'BOLETO DIGITAL · ANDÉN 1900',17,'#0E7C86',serif,'bold','middle',spacing=2.5)
            +text(500,226,b['name'],36,red,serif,'bold','middle',limit=880)
            +'<path d="M50 257H950" stroke="#C8B997"/>'+''.join(cells)
            +f'<path d="M26 515H974" stroke="{gold}" stroke-width="3" stroke-dasharray="6 4"/>'
            +text(500,565,b['id'],28,red,serif,'bold','middle',limit=880,spacing=3)
            +text(500,605,'Destino: experiencias · Sin validez comercial',17,'#5d5343',anchor='middle')+'</svg>').encode('utf-8')

def ticket(b):
    uri=datauri('logo.png')
    mark=f'<img src="{uri}" alt="ANDÉN 1900">' if uri else 'ANDÉN 1900'
    end=f'<div><small>SALIDA</small><strong>{esc(b["end"])}</strong></div>' if 'end' in b else ''
    st.markdown(f'<div class="ticket-wrap"><div class="ticket"><div class="ticket-brand">{mark}</div><div class="serial">BOLETO DIGITAL · ANDÉN 1900</div><h3>{esc(b["name"])}</h3><div class="ticket-grid"><div><small>HUÉSPED</small><strong>{esc(S.prefs["name"])}</strong></div><div><small>PERSONAS</small><strong>{b.get("guests",1)}</strong></div><div><small>FECHA / HORA</small><strong>{esc(b["when"])}</strong></div>{end}<div><small>IMPORTE</small><strong>${b["price"]:.2f}</strong></div><div><small>ESTADO</small><strong>{esc(b["status"])}</strong></div></div><div class="ticket-perf"></div><div class="ticket-code">{esc(b["id"])}</div><div class="smallnote">Destino: experiencias · Sin validez comercial</div></div></div>',unsafe_allow_html=True)
    st.download_button('Guardar mi boleto',data=confirmation_ticket_svg(b,S.prefs['name']),file_name=b['id']+'.svg',mime='image/svg+xml',key='download_'+b['id'])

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

# Encabezado y portada: navegación móvil inspirada en una estación
logo=datauri('logo.png')
logo_html=f'<img src="{logo}" alt="Logotipo original ANDÉN 1900">' if logo else '<strong>ANDÉN 1900</strong>'
if 'nav' not in S: S.nav=S.page
page=S.page
# v5.2 — placa editorial ferroviaria. Recursos locales y logotipo sin alteraciones.
header_corner = '<svg viewBox="0 0 80 80" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M5 75C5 48 14 40 29 37C47 34 46 17 34 18C25 19 26 30 34 28M9 49C23 45 25 35 17 30C9 25 5 36 12 38M12 9C24 16 31 13 40 8C52 1 66 3 75 6M31 14C48 19 57 8 50 7M15 57C30 52 41 41 44 31" stroke-width="1.8"/><path d="M8 65Q21 49 15 42Q5 48 8 65M23 39Q14 14 9 14Q6 29 23 39M36 11Q44 4 60 5Q52 15 36 11M43 32Q54 23 62 25Q56 35 43 32" fill="currentColor" stroke-width=".5"/></svg>'
header_corners = ''.join(f'<span class="bh-corner bh-{pos}">{header_corner}</span>' for pos in ('tl','tr','bl','br'))
header_outline = '<svg class="bh-outline" viewBox="0 0 1000 300" preserveAspectRatio="none" aria-hidden="true"><path d="M20 0H980Q980 14 1000 16V284Q980 286 980 300H20Q20 286 0 284V16Q20 14 20 0Z" fill="none" stroke="currentColor" stroke-width="1.1" vector-effect="non-scaling-stroke"/></svg>'
header_plate = '<svg class="bh-plate-shape" viewBox="0 0 300 140" preserveAspectRatio="none" aria-hidden="true"><path d="M39 3H261Q273 3 276 14Q280 25 289 28Q297 31 297 41V99Q297 109 289 112Q280 115 276 126Q273 137 261 137H39Q27 137 24 126Q20 115 11 112Q3 109 3 99V41Q3 31 11 28Q20 25 24 14Q27 3 39 3Z" fill="var(--cream)" stroke="var(--gold)" stroke-width="2.8"/><path d="M40 8H260Q268 8 272 18Q276 29 286 33Q292 35 292 43V97Q292 105 286 107Q276 111 272 122Q268 132 260 132H40Q32 132 28 122Q24 111 14 107Q8 105 8 97V43Q8 35 14 33Q24 29 28 18Q32 8 40 8Z" fill="none" stroke="var(--red)" stroke-width="1.15"/><circle cx="17" cy="70" r="3" fill="var(--gold)"/><circle cx="283" cy="70" r="3" fill="var(--gold)"/></svg>'
header_fleur = '<svg viewBox="0 0 150 32" aria-hidden="true" fill="currentColor"><path d="M0 15H56V17H0ZM94 15H150V17H94ZM75 2C68 10 69 15 75 23C81 15 82 10 75 2ZM71 23C62 10 54 12 59 19C62 22 67 16 71 23ZM79 23C88 10 96 12 91 19C88 22 83 16 79 23ZM69 23H81V25H69ZM75 25L71 28L75 31L79 28Z"/></svg>'
header_landscape = datauri('pasaporte_montana_dorada.png')
header_ambato = datauri('sello_raices_ambatenas.png')
header_right = (f'<img class="bh-engraving bh-mountain" src="{header_landscape}" alt="" aria-hidden="true">' if header_landscape else '') + (f'<img class="bh-engraving bh-ambato" src="{header_ambato}" alt="" aria-hidden="true">' if header_ambato else '')
# Botanical linework, a small secondary ornament inspired by the gardens of Ambato.
header_flower = '<svg class="bh-botanical" viewBox="0 0 180 170" aria-hidden="true" fill="none" stroke="currentColor" stroke-width=".9"><defs><g id="bh-petal"><path d="M0 0C-8 -10 0 -13 3 -6C7 -14 13 -7 7 0C15 6 8 12 2 6C-2 14 -11 9 -6 3C-15 -1 -8 -9 0 0Z"/><circle cx="1" cy="1" r="1.6"/></g><g id="bh-cluster">' + ''.join(f'<use href="#bh-petal" transform="translate({x} {y}) scale({k})"/>' for x,y,k in [(0,0,1),(-15,0,.85),(15,1,.9),(-7,-13,.85),(9,-13,.9),(-21,-13,.65),(23,-9,.7),(-14,14,.85),(3,16,.9),(19,13,.7),(-1,-25,.7),(-27,3,.65),(30,4,.65)]) + '</g></defs><path d="M44 165Q52 110 49 46M48 110Q80 98 111 90M49 132Q23 119 12 90M105 166Q115 133 111 90" stroke-width="1.6"/><path d="M47 129Q9 128 5 102Q34 96 47 129M49 113Q82 68 105 73Q95 103 49 113M107 145Q134 113 161 129Q143 150 107 145M47 150Q24 132 15 143Q24 161 47 150M105 145Q79 117 69 125Q78 143 105 145"/><path d="M10 107L43 126M22 107L25 117M30 103L36 121M99 78L53 110M87 82L83 97M74 88L69 101M154 131L111 144M140 129L133 138M128 131L122 140"/><use href="#bh-cluster" transform="translate(47 48) scale(1.05)"/><use href="#bh-cluster" transform="translate(111 88) scale(1.25)"/></svg>'
header_rail = '<svg viewBox="0 0 150 23" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="square"><path d="M4 6H146M4 17H146" stroke-width="2.5"/>' + ''.join(f'<path d="M{x} 2V21" stroke-width="2.4"/>' for x in range(10,145,10)) + '</svg>'
st.markdown(f'<header class="brand-header brand-plaque" aria-label="ANDÉN 1900 · Hotel temático de experiencias">{header_outline}{header_corners}{header_flower}{header_right}<div class="bh-content"><div class="bh-logo-row"><span class="bh-flourish">{header_fleur}</span><div class="brand-logo">{header_plate}{logo_html}</div><span class="bh-flourish">{header_fleur}</span></div><div class="brand-location">HOTEL TEMÁTICO DE EXPERIENCIAS<span>AMBATO · ECUADOR</span></div><div class="bh-rail-row"><i></i><div class="brand-rail">{header_rail}</div><i></i></div></div></header>',unsafe_allow_html=True)
# Una sola navegación funcional: superior en escritorio/tablet, inferior en móvil (CSS).
with st.container(key='bottomnav'):
    columns=st.columns(5,gap='small')
    for col,(target,label,icon) in zip(columns,[('Inicio','Andén',':material/home:'),('Explorar','Explorar',':material/explore:'),('Mi viaje','Mi boleto',':material/confirmation_number:'),('Pasaporte','Pasaporte',':material/loyalty:'),('Perfil','Perfil',':material/person:')]):
        with col:
            st.button(label,icon=icon,key='nav_'+target,type='primary' if page==target else 'secondary',on_click=go,args=(target,),use_container_width=True)

if page!='Inicio':
    with st.container(key='backlink'):
        st.button('Volver al andén',icon=':material/arrow_back:',on_click=go,args=('Inicio',))
if page=='Inicio':
    hero('estacion.jpg','El andén te espera','Bienvenida a bordo','Un viaje por la historia, los sabores y la esencia de Ambato.')
    st.markdown(f'<div class="welcome-strip"><span>HOLA, {esc(S.prefs["name"].split()[0].upper() if S.prefs["name"].split() else "VIAJERA")}</span><h2>Tu viaje comienza en esta estación.</h2><p>Viaja al pasado sin renunciar a la comodidad.</p></div><div class="rail-divider">ELIGE TU DESTINO</div>',unsafe_allow_html=True)
    with st.container(key='destinations'):
        a,b=st.columns(2,gap='small')
        with a:
            st.button('Mi estancia',icon=':material/bed:',key='dest_room',on_click=go,args=('Explorar','Camarotes'),use_container_width=True)
        with b:
            st.button('Coche comedor',icon=':material/restaurant:',key='dest_food',on_click=go,args=('Explorar','Coche comedor'),use_container_width=True)
        a,b=st.columns(2,gap='small')
        with a:
            st.button('Explora Ambato',icon=':material/location_on:',key='dest_ambato',on_click=go,args=('Explorar','Ambato'),use_container_width=True)
        with b:
            st.button('Información del hotel',icon=':material/info:',key='dest_info',on_click=go,args=('Explorar','Información'),use_container_width=True)
    with st.container(key='home_passport'):
        st.markdown('<div class="rail-divider">TU PASAPORTE DE VIAJERO</div>',unsafe_allow_html=True)
        passport_card(S.wallet)
        st.button('Abrir mi Pasaporte 1900',icon=':material/menu_book:',on_click=go,args=('Pasaporte',),type='primary',use_container_width=True,key='open_home_passport')
    heading('01','Pensado para ti','Cada viaje merece dejar una historia.')
    interests=S.prefs['interests']; suggestions=[e for e in EXPERIENCES if e[1] in interests or (S.prefs['occasion'] in ('Aniversario','Escapada en pareja') and e[1]=='Romance')]
    if not suggestions: suggestions=EXPERIENCES[:2]
    with st.container(key='home_suggestions'):
        cols=st.columns(2,gap='small')
        for col,e in zip(cols,suggestions[:2]):
            with col: photo_card(e[4],e[1],e[0],e[5],f'{e[3]} h · ${e[2]} por persona')
        st.button('Descubre más experiencias',on_click=go,args=('Explorar','Ambato'),use_container_width=True)
    menu_item('Mi itinerario','Boleto, reservas y asistencia personalizada.',':material/confirmation_number:','Mi viaje',key='home_trip')
elif page=='Explorar':
    
    if 'explore_section' not in S: S.explore_section='Camarotes'
    if 'explore_choice' not in S: S.explore_choice=S.explore_section
    with st.container(key='explore_menu'):
        st.radio('Experiencias del hotel',['Camarotes','Coche comedor','Ambato','Información'],key='explore_choice',horizontal=True,label_visibility='collapsed',on_change=lambda: S.update(explore_section=S.explore_choice))
    section=S.explore_section
    if section=='Camarotes':
        hero('mi_estancia.jpg','Del andén al camarote','Mi estancia','Tu camarote, tu descanso.')
        with st.container(key='room_shortcuts'):
            menu_item('Mi boleto digital','Consulta tus reservas y gestiona tu estadía.',':material/confirmation_number:','Mi viaje','Mis boletos',key='room_ticket')
            menu_item('Conserjería','Limpieza, almohadas extra y asistencia.',':material/room_service:','Mi viaje','Conserjería',key='room_concierge')
            menu_item('Mi cuenta y check-out','Consulta tus consumos y completa tu estadía.',':material/receipt_long:','Mi viaje','Mi cuenta',key='room_account')
        panel('Elige tu camarote','Descansa entre historias.')
        with st.container(key='rooms_grid'):
            for i,r in enumerate(ROOMS):
                with st.container(key=f'editorial_room_{i}',border=True):
                    editorial_card(r['image'],r['name'],r['desc'],f'${r["price"]} / noche · hasta {r["capacity"]} huéspedes')
        heading('02','Tu boleto al pasado','Selecciona las fechas y revisa el importe antes de reservar.')
        with st.container(key='room_reservation',border=True):
            room=st.selectbox('Elige tu camarote',[r['name'] for r in ROOMS]); r=next(x for x in ROOMS if x['name']==room)
            c,d=st.columns(2)
            with c: start=st.date_input('Llegada',date.today()+timedelta(days=1),min_value=date.today())
            with d: end=st.date_input('Salida',date.today()+timedelta(days=2),min_value=date.today())
            guests=st.number_input('Huéspedes',min_value=1,max_value=r['capacity'],value=2)
            nights=max(0,(end-start).days); total=r['price']*nights
            st.markdown(f'<div class="quote"><span>{nights} noche(s) · {guests} huésped(es)</span><b>${total:,.2f}</b><small>Importe · desayuno incluido</small></div>',unsafe_allow_html=True)
            submit=st.button('Confirmar reserva',type='primary',use_container_width=True,disabled=end<=start)
            if end<=start: st.caption('Selecciona una salida posterior a la llegada.')
        if submit:
            if end<=start: st.error('La salida debe ser posterior a la llegada.')
            else:
                b=booking('Alojamiento',room,start,r['price']*(end-start).days,end=str(end),guests=guests); st.success('¡Tu boleto al pasado está listo!'); ticket(b)
    elif section=='Coche comedor':
        hero('comedor.jpg','A la mesa en el coche comedor','Coche comedor','Sabores que viajan en el tiempo.')
        panel('Carta gastronómica','Descubre nuestros platos y sus historias.')
        cat=st.selectbox('Explora el menú',['Todos']+list(dict.fromkeys(x[0] for x in MENU)))
        with st.container(key='dining_grid'):
            for category,name,price,desc in MENU:
                if cat in ('Todos',category):
                    st.markdown(f'<div class="menu-editorial"><div><h3>{esc(name)}</h3><p>{esc(desc)}</p></div><strong>${price:.2f}</strong></div>',unsafe_allow_html=True)
        panel('Reserva tu mesa','Desayuno, almuerzo o cena.')
        with st.container(key='dining_reservation'):
            with st.form('diningform'):
                food=st.selectbox('Experiencia o plato',[x[1] for x in MENU]); ddate=st.date_input('Fecha de mesa',date.today()+timedelta(days=1),min_value=date.today()); hour=st.selectbox('Horario',['08:00','09:00','12:30','14:00','19:00','20:00']); people=st.number_input('Personas',1,8,2); restrictions=st.text_input('Preferencias alimentarias',value=S.prefs['food']); sub=st.form_submit_button('Reservar mesa',type='primary',use_container_width=True)
            if sub:
                price=next(x[2] for x in MENU if x[1]==food); b=booking('Gastronomía',food,f'{ddate} · {hour}',price*people,guests=people,notes=restrictions); st.success('Mesa añadida a Mi viaje.'); ticket(b)
        with st.expander('Servicio a la habitación'):
            with st.form('roomservice'):
                item=st.selectbox('Selecciona un plato',[x[1] for x in MENU]); count=st.number_input('Porciones',1,8,1); notes=st.text_input('Indicaciones'); order=st.form_submit_button('Solicitar servicio a la habitación',type='primary')
            if order:
                S.requests.append(('Servicio a la habitación',f'{count} × {item} · {notes}')); st.success('Tu solicitud se ha registrado en Mi viaje.')
    elif section=='Ambato':
        hero('ambato.jpg','Próxima parada','Explora Ambato','Descubre nuevos destinos.')
        panel('Rutas y experiencias','Gastronomía, cultura y patrimonio local.')
        filt=st.selectbox('Filtrar por intereses',['Todos','Gastronomía','Cultura','Historia','Romance','Naturaleza']); day=st.date_input('Día de la experiencia',date.today()+timedelta(days=1),min_value=date.today()); hour=st.selectbox('Hora de inicio',['09:00','11:00','15:00','17:00','19:00']); qty=st.number_input('Participantes',1,8,2)
        with st.container(key='experiences_grid'):
            for i,e in enumerate(EXPERIENCES):
                if filt not in ('Todos',e[1]): continue
                with st.container(key=f'editorial_exp_{i}',border=True):
                    editorial_card(e[4],e[0],e[5],f'{e[3]} h · ${e[2]} por persona',f'+{e[6]} millas extra al completar')
                    if st.button('Añadir al itinerario  →',key=f'exp{i}',type='primary',use_container_width=True):
                        if any(b['name']==e[0] and b['when']==f'{day} · {hour}' and b['status']!='Cancelado' for b in S.bookings): st.warning('Esta experiencia ya está en tu itinerario para ese horario.')
                        else: booking('Experiencia',e[0],f'{day} · {hour}',e[2]*qty,category=e[1],bonus=e[6],guests=qty); st.success('Experiencia añadida a Mi viaje.')
    elif section=='Información':
        hero('estacion.jpg','Antes de partir','Información del hotel','Todo lo que necesitas para tu viaje.')
        with st.container(key='info_grid'):
            for label,detail,symbol in [('Ubicación','Ambato, Tungurahua, Ecuador. Sector y dirección exacta por definir.','⌖'),('Horarios previstos','Recepción: 24 h · Desayuno: 07:00–10:00 · Almuerzo: 12:30–15:00 · Cena: 19:00–22:00.','◷'),('Café-estación','Horario previsto: 15:00–19:00.','☕'),('Contacto','Consulta al jefe de estación a través de la conserjería.','✉')]:
                st.markdown(f'<div class="info-row"><span>{symbol}</span><div><b>{esc(label)}</b><p>{esc(detail)}</p></div></div>',unsafe_allow_html=True)
        menu_item('Contactar al jefe de estación','Atención personalizada y solicitudes.',':material/room_service:','Mi viaje','Conserjería',key='info_help')
    st.caption('No se realizan reservas ni cobros reales.')
elif page=='Mi viaje':
    hero('boleto.jpg','Mi itinerario','Mi boleto y mi estancia','Cada estación guarda una historia.')
    if 'trip_section' not in S: S.trip_section='Mis boletos'
    if 'trip_choice' not in S: S.trip_choice=S.trip_section
    with st.container(key='trip_menu'):
        st.radio('Secciones de mi viaje',['Mis boletos','Mi cuenta','Conserjería'],key='trip_choice',horizontal=True,label_visibility='collapsed',on_change=lambda: S.update(trip_section=S.trip_choice))
    active=[b for b in S.bookings if b['status']!='Cancelado']
    if S.trip_section=='Mis boletos':
        panel('Mis paradas','Consulta, modifica o completa tus reservas.')
        active=[b for b in S.bookings if b['status']!='Cancelado']; st.metric('Total de reservas',f'${sum(b["price"] for b in active):.2f}')
        if not S.bookings: st.info('Tu itinerario está vacío. Explora los camarotes, el coche comedor y Ambato.'); st.button('Planificar mi viaje',on_click=go,args=('Explorar',))
        with st.container(key='itinerary_list'):
            for b in sorted(S.bookings,key=lambda b:b['when']):
                st.markdown(f'<div class="station"><b>{esc(b["name"])}</b><br>{esc(b["when"])} · {esc(b["status"])}</div>',unsafe_allow_html=True)
                with st.expander(f'Ver boleto · {b["id"]}'):
                    render_ticket(b, S.prefs.get('name'), asset('logo.png'))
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
                        with c: st.button('Completar reserva',key='done'+b['id'],on_click=complete,args=(b,),type='primary')
                        with d:
                            if st.button('Cancelar',key='cancel'+b['id']): b['status']='Cancelado'; st.rerun()
    elif S.trip_section=='Mi cuenta':
        panel('Mi cuenta y check-out','Consulta tus consumos y finaliza tu viaje.')
        st.metric('Total de reservas',f'${sum(b["price"] for b in active):.2f}')
        st.caption('Completa tus reservas para sumar millas una sola vez. No se realizan cobros.')
        if not active: st.info('Aún no tienes consumos o reservas activas.')
        for b in active:
            with st.container(border=True):
                st.write(f'**{b["name"]}** · ${b["price"]:.2f}'); st.caption(b['status'])
                if b['status']=='Reservado': st.button('Completar reserva',key='account_'+b['id'],on_click=complete,args=(b,),type='primary',use_container_width=True)
        st.button('Ver mis millas',on_click=go,args=('Pasaporte',),use_container_width=True)
    else:
        panel('Jefe de estación','Conserjería y servicio personalizado.'); st.caption('Estamos para ayudarte a disfrutar tu viaje. Las solicitudes se guardan solo durante esta sesión.')
        with st.container(key='concierge_form'):
            with st.form('concierge'):
                req=st.selectbox('¿En qué podemos ayudarte?',['Limpieza del camarote','Almohadas adicionales','Organizar una sorpresa','Recomendaciones turísticas','Consultar horarios','Decoración romántica','Servicio a la habitación','Asistencia']); detail=st.text_area('Detalles opcionales'); ok=st.form_submit_button('Enviar solicitud')
            if ok: S.requests.append((req,detail)); st.success('Tu solicitud ha quedado registrada.')
        for req,detail in S.requests: st.write(f'✓ {req}'); st.caption(detail or 'Solicitud recibida')
elif page=='Pasaporte':
    w=S.wallet; current=level(w['lifetime']); nextlevel=next((l for l in LEVELS if l[0]>w['lifetime']),None)
    with st.container(key='passport_overview'):
        hero('recuerdos.jpg','Historias que viajan contigo','Pasaporte 1900','Tu lealtad merece ser reconocida.')
        passport_card(w, overview=True)
        st.markdown(f'<div class="pc-summary-wrap" style="box-sizing:border-box;padding:20px 0 12px;"><aside class="pc-summary" aria-label="Millas acumuladas y beneficios de tu categoría"><div class="pc-summary-kicker">TU HISTORIA COMO VIAJERO</div><div class="pc-summary-total">{w["lifetime"]:,} millas acumuladas</div><div class="pc-summary-benefits">{esc(current[2])}</div></aside></div>',unsafe_allow_html=True)
    if nextlevel: st.progress(min(1,(w['lifetime']-current[0])/(nextlevel[0]-current[0]))); st.caption(f'Te faltan {nextlevel[0]-w["lifetime"]} millas para {nextlevel[1]}.')
    else: st.progress(1.0); st.caption('Has alcanzado el nivel máximo.')
    a,b,c=st.tabs(['Sellos','Recompensas','Mis millas'])
    with a:
        st.subheader('Colecciona historias'); st.write(f'{len(w["stamps"])} de {len(STAMPS)} sellos · Colección completa: 200 millas adicionales.')
        stamp_cards = ''.join(stamp_card(name, desc, name in w['stamps']) for name, (_, desc) in STAMPS.items())
        st.markdown('<div class="engraved-stamp-grid">'+stamp_cards+'</div>', unsafe_allow_html=True)
        st.info('Completa tus reservas desde Mi viaje para sumar millas y coleccionar sellos.')
    with b:
        st.subheader('La estación de premios')
        with st.container(key='rewards_grid'):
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
        st.write('**Cómo ganas millas:** 5 por dólar elegible, 50 por experiencia y 100 por ruta temática.')
        if st.button('Registrar referido con primera estadía completada',disabled='referido-demo' in w['events']): award(w,'referido-demo',100,'Referido con estadía completada'); st.rerun()
        st.subheader('Historial')
        for label,amount in reversed(w['history']): st.write(f'{"Primera visita" if label == "Saldo inicial de demostración" else label} · {amount:+d} millas')
elif page=='Perfil':
    hero('perfil_viajero.jpg','Perfil del viajero','Mi perfil','Cada viaje cuenta una historia.')
    panel('Mis datos y preferencias','Personaliza tu próxima estadía.')
    st.caption('Utiliza datos ficticios para proteger tu privacidad.')
    with st.container(key='profile_preferences'):
        with st.form('prefs'):
            name=st.text_input('Nombre del viajero',S.prefs['name'],max_chars=50); occasions=['Escapada en pareja','Aniversario','Cumpleaños','Viaje cultural','Descanso','Otro']; occ=st.selectbox('Motivo del viaje',occasions,index=occasions.index(S.prefs['occasion'])); interests=st.multiselect('Tus intereses',['Gastronomía','Cultura','Historia','Romance','Naturaleza'],default=S.prefs['interests']); food=st.text_input('Preferencias alimentarias',S.prefs['food']); room=st.text_input('Preferencias de camarote',S.prefs['room']); save=st.form_submit_button('Guardar preferencias',type='primary')
        if save: S.prefs.update(name=name.strip() or 'Valeria Torres',occasion=occ,interests=interests,food=food,room=room); st.success('Preferencias actualizadas. Tus recomendaciones se adaptarán a ellas.')
    with st.container(key='travel_memories'):
        panel('Historias sobre rieles','La conexión con el pasado nos acompaña incluso después de partir.')
        st.markdown('<div class="memory-heading"><span>LA PENÚLTIMA ESTACIÓN</span><h2>Postal de recuerdos</h2><p>Llévate contigo un pedacito de Ambato y de lo que viviste a bordo.</p></div>',unsafe_allow_html=True)
        st.markdown(memory_postcard(S.prefs['name'], S.wallet['visits'], S.wallet['stamps']),unsafe_allow_html=True)
        st.download_button('Guardar mi postal de recuerdos',data=postcard_download(S.prefs['name'], S.wallet['visits'], S.wallet['stamps']),file_name='postal-anden1900.svg',mime='image/svg+xml',key='memory_postcard_download',use_container_width=True)
        st.markdown('<div class="memory-transition"><i></i><span>UN RECUERDO · UNA HUELLA</span><i></i></div><div class="memory-heading"><span>LA ÚLTIMA ESTACIÓN</span><h2>Libro de viajeros</h2><p>Tu historia también forma parte de la nuestra. Cuéntanos cómo fue tu paso por ANDÉN 1900.</p></div>',unsafe_allow_html=True)
        # Keep stored reviews separate from all Streamlit widget/form keys.
        if 'traveler_review_saved' not in S:
            legacy_review = S.get('survey')
            S.traveler_review_saved = (
                tuple(legacy_review) if isinstance(legacy_review, (tuple, list))
                and len(legacy_review) == 2 and isinstance(legacy_review[0], int)
                and 1 <= legacy_review[0] <= 5 and isinstance(legacy_review[1], str)
                else None
            )
        saved_review = S.traveler_review_saved
        if 'traveler_review_submitted' not in S:
            S.traveler_review_submitted = saved_review is not None
        if 'traveler_review_stars' not in S and saved_review:
            S.traveler_review_stars = saved_review[0] - 1
        if 'traveler_review_comments' not in S:
            S.traveler_review_comments = saved_review[1] if saved_review else ''
        with st.form('traveler_review_form'):
            st.markdown('<div class="memory-rating-label">¿Cómo fue tu viaje?</div>',unsafe_allow_html=True)
            rating=st.feedback('stars',key='traveler_review_stars')
            comments=st.text_area('Deja tu huella en el libro de viajeros (opcional)',key='traveler_review_comments',placeholder='Un instante, un sabor o un detalle que quieras recordar…')
            ok=st.form_submit_button('Dejar mi huella',type='primary',use_container_width=True)
        if ok:
            if rating is None: st.warning('Selecciona las estrellas de tu experiencia antes de dejar tu huella.')
            else:
                review = (rating + 1, comments)
                # One saved review per session: repeated submissions are idempotent.
                # A different submission updates that review, rather than adding another.
                if not S.traveler_review_submitted or S.traveler_review_saved != review:
                    S.traveler_review_saved = review
                    S.traveler_review_submitted = True
                    st.success('Tu huella quedó registrada en nuestro Libro de viajeros. ¡Gracias por compartir tu experiencia!')
                else:
                    st.success('Tu huella ya está registrada en nuestro Libro de viajeros.')
        if S.traveler_review_submitted and S.traveler_review_saved:
            st.caption(f'Tu última huella: {S.traveler_review_saved[0]} de 5 estrellas.')
            traveler=esc(S.prefs['name'].split()[0] if S.prefs['name'].split() else 'Viajero')
            st.markdown(f'<aside class="memory-farewell"><span>HASTA NUESTRA PRÓXIMA ESTACIÓN</span><h3>Gracias por viajar con nosotros, {traveler}.</h3><p>Nos alegra haber sido parte de tu historia. Que este recuerdo sea el comienzo de tu próximo viaje.</p><div>Cada viaje cuenta una historia.</div></aside>',unsafe_allow_html=True)
            st.button('Volver al andén',key='memory_return_home',on_click=go,args=('Inicio',),use_container_width=True)
    st.divider(); st.caption('Tus datos se conservan únicamente durante esta sesión.')
    if st.button('Reiniciar recorrido de prueba'):
        for k in list(S.keys()): del S[k]
        st.rerun()
st.markdown('<div class="brand-footer"><div>ANDÉN 1900</div><span>HISTORIA · SABORES · CULTURA · EXPERIENCIA</span><p>Proyecto académico de Introducción al Marketing, USFQ.<br>Prototipo con datos simulados · No es un hotel operativo.</p></div>',unsafe_allow_html=True)
