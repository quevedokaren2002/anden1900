"""Boleto ornamental ANDEN 1900. SVG autónomo con grabado independiente, datos de una reserva, QR real."""
from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path
from math import sin,cos,pi
import qrcode

CREAM='#EDE8D4'; RED='#85201A'; TEAL='#0E7C86'; INK='#25241F'; GOLD='#B49B69'
SEPIA='#624227'; DARK='#382518'

def _safe(v): return escape(str(v),quote=True)
def _value(v): return str(v) if v is not None and str(v).strip() else 'No registrado'
def _text(x,y,v,size=28,color=INK,anchor='start',weight='normal',extra=''):
    return f'<text x="{x}" y="{y}" font-family="Georgia, Liberation Serif, serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}" {extra}>{_safe(v)}</text>'
def _date(v):
    try:
        d=date.fromisoformat(str(v)[:10]); return f'{d.day:02d} {("ene.","feb.","mar.","abr.","may.","jun.","jul.","ago.","sep.","oct.","nov.","dic.")[d.month-1]} {d.year}'
    except (ValueError,TypeError): return _value(v)
def _price(v):
    try: return '$'+f'{float(v):,.2f}'.translate(str.maketrans(',.','.,'))
    except (ValueError,TypeError): return 'No registrado'
# Conservative font metrics keep text inside the available width in browser and export.
_WIDTHS = {' ': 0.369, '!': 0.465, '"': 0.588, '#': 0.888, '$': 0.738, '%': 1.06, '&': 0.957, "'": 0.324, '(': 0.502, ')': 0.502, '*': 0.554, '+': 0.888, ',': 0.369, '-': 0.44, '.': 0.369, '/': 0.387, '0': 0.738, '1': 0.738, '2': 0.738, '3': 0.738, '4': 0.738, '5': 0.738, '6': 0.738, '7': 0.738, '8': 0.738, '9': 0.738, ':': 0.391, ';': 0.391, '<': 0.888, '=': 0.888, '>': 0.888, '?': 0.621, '@': 1.06, 'A': 0.822, 'B': 0.896, 'C': 0.844, 'D': 0.919, 'E': 0.808, 'F': 0.753, 'G': 0.905, 'H': 1.002, 'I': 0.496, 'J': 0.53, 'K': 0.921, 'L': 0.745, 'M': 1.173, 'N': 0.969, 'O': 0.923, 'P': 0.797, 'Q': 0.923, 'R': 0.881, 'S': 0.766, 'T': 0.789, 'U': 0.924, 'V': 0.822, 'W': 1.191, 'X': 0.822, 'Y': 0.766, 'Z': 0.774, '[': 0.502, '\\': 0.387, ']': 0.502, '^': 0.888, '_': 0.53, '`': 0.53, 'a': 0.687, 'b': 0.741, 'c': 0.645, 'd': 0.741, 'e': 0.674, 'f': 0.456, 'g': 0.741, 'h': 0.771, 'i': 0.403, 'j': 0.384, 'k': 0.734, 'l': 0.403, 'm': 1.122, 'n': 0.771, 'o': 0.707, 'p': 0.741, 'q': 0.741, 'r': 0.558, 's': 0.597, 't': 0.49, 'u': 0.771, 'v': 0.642, 'w': 0.912, 'x': 0.685, 'y': 0.616, 'z': 0.602, '{': 0.682, '|': 0.593, '}': 0.682, '~': 0.888}
def _width(v,size,spacing=0):
    import unicodedata
    chars=''.join(c for c in unicodedata.normalize('NFKD',str(v)) if not unicodedata.combining(c))
    return sum(_WIDTHS.get(c,1.15) for c in chars)*size + max(0,len(chars)-1)*spacing

def _fit(v,size,width,spacing=0):
    return min(size, max(1,(width-max(0,len(str(v))-1)*spacing)/max(_width(v,1),.01)))

def _lines(v,size,width):
    lines=[]; line=''
    for word in _value(v).split():
        candidate=(line+' '+word).strip()
        if _width(candidate,size)<=width:
            line=candidate; continue
        if line: lines.append(line); line=''
        for char in word:
            if line and _width(line+char,size)>width:
                lines.append(line); line=''
            line+=char
    if line: lines.append(line)
    return lines or ['No registrado']

def _photo():
    root=Path(__file__).resolve().parent
    for p in (root/'assets'/'boleto_grabado.jpg',root/'boleto_grabado.jpg',root/'assets'/'boleto_tren.jpg',root/'assets'/'paisaje.jpg'):
        if p.is_file():
            uri='data:image/jpeg;base64,'+b64encode(p.read_bytes()).decode('ascii')
            return f'<g clip-path="url(#artclip)"><image x="0" y="0" width="792" height="252" href="{uri}" xlink:href="{uri}" preserveAspectRatio="xMidYMid slice"/></g>'
    return _text(396,133,'ANDÉN 1900',40,RED,'middle','bold')

def _qr(identifier,x,y,size=150):
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=1,border=4); qr.add_data(identifier); qr.make(fit=True)
    m=qr.get_matrix(); n=len(m); p=''.join(f'M{j} {i}h1v1h-1z' for i,row in enumerate(m) for j,on in enumerate(row) if on)
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="#fff"/><path d="{p}" fill="#000"/></svg>'

def _scroll(x,y,sx=1,sy=1):
    # Hand-drawn acanthus scroll, mirrored in four corners.
    return f'''<g transform="translate({x} {y}) scale({sx} {sy})" fill="none" stroke="#d8b773" stroke-linecap="round" stroke-linejoin="round">
    <path stroke-width="3" d="M0 94C5 50 38 24 82 18S145 9 151 23c5 15-20 18-19 4M4 75C30 73 45 49 37 35S10 23 12 42c2 12 19 9 17-1M25 57C56 52 79 36 70 23S43 10 41 22M58 35C87 46 103 34 100 25S83 18 81 26M91 18c14-16 36-18 40-8M6 91c16-12 31-6 37 1M14 70c22 3 34-6 41-19M35 55c12 8 35 4 48-10"/>
    <path stroke-width="1" fill="#d8b773" d="M14 65Q6 45 23 52Q30 60 14 65M32 48Q22 24 40 30Q47 37 32 48M50 39Q45 15 60 20Q67 27 50 39M68 33Q77 9 89 13Q95 22 68 33M88 23Q96 7 109 10Q113 20 88 23M27 73Q48 65 56 72Q51 82 27 73M46 53Q68 43 77 51Q66 63 46 53M74 38Q95 30 105 38Q96 48 74 38"/>
    <path stroke-width="1" d="M0 104V0H161M8 101V8H161"/><circle cx="150" cy="23" r="2" fill="#d8b773"/></g>'''

def _sprig(x,y,sx=1,sy=1,color=GOLD):
    out=f'<g transform="translate({x} {y}) scale({sx} {sy})" fill="none" stroke="{color}" stroke-width="2"><path d="M0 35Q48 36 98 0"/>'
    for i in range(5):
        xx=12+i*16; yy=34-int((i/5)**1.4*29)
        out+=f'<path d="M{xx} {yy}q-19 -6 -20 -23q21 3 20 23m0 0q15 7 27 -5q-16 -8 -27 5" fill="{color}" fill-opacity=".22"/><path d="M{xx} {yy}l-15 -17m15 17l20 -4" stroke-width="1"/>'
    return out+'</g>'

def _icon(name,x,y):
    shapes={'person':'<circle cx="20" cy="20" r="18"/><circle cx="20" cy="14" r="6"/><path d="M8 33q0-14 12-14t12 14"/>','group':'<circle cx="12" cy="12" r="6"/><circle cx="29" cy="12" r="6"/><path d="M0 33v-3q0-12 12-12t12 12v3zM24 20q17-6 17 10v3H28"/>','calendar':'<rect x="3" y="7" width="34" height="31" rx="4"/><path d="M3 17h34M12 2v10M28 2v10M11 23h4m7 0h4m-15 7h4m7 0h4"/>','clock':'<circle cx="20" cy="20" r="18"/><path d="M20 8v13h12"/>','pin':'<path d="M20 39S4 22 4 15a16 16 0 0 1 32 0c0 7-16 24-16 24Z"/><circle cx="20" cy="15" r="6"/>','price':'<ellipse cx="12" cy="23" rx="10" ry="5"/><path d="M2 23v10c0 7 20 7 20 0V23M2 28c0 7 20 7 20 0"/><ellipse cx="29" cy="7" rx="10" ry="5"/><path d="M19 7v12M39 7v22c0 5-12 7-17 4M19 13c0 7 20 7 20 0M19 19c0 7 20 7 20 0M23 25q12 4 16-1"/>'}
    return f'<g transform="translate({x} {y})" stroke="#98703a" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" fill="none">{shapes[name]}</g>'

def _stars(color):
    return ''.join('<polygon points="'+' '.join(f'{x+(r if j%2==0 else r*.43)*cos(j*pi/5-pi/2):.2f},{-27+(r if j%2==0 else r*.43)*sin(j*pi/5-pi/2):.2f}' for j in range(10))+f'" fill="{color}" stroke="none"/>' for x,r in [(-60,7),(-31,9),(0,12),(31,9),(60,7)])

def _outline(h,perf):
    # concave ticket corners and perforation notches, transparent outside.
    return f'M84 20H916Q916 62 970 68V{perf-34}Q934 {perf-30} 934 {perf}T970 {perf+34}V{h-68}Q916 {h-62} 916 {h-20}H84Q84 {h-62} 30 {h-68}V{perf+34}Q66 {perf+30} 66 {perf}T30 {perf-34}V68Q84 62 84 20Z'

def build_ticket_svg(booking, guest, logo_path):
    if not booking or not booking.get('id'): return None
    identifier=str(booking['id']); name=_value(booking.get('name')); kind=_value(booking.get('kind')); status=_value(booking.get('status'))
    guest=_value(booking.get('guest_name') or booking.get('guest') or guest)
    cat=str(booking.get('category') or '').casefold(); k=kind.casefold()
    if 'alojamiento' in k or 'camarote' in k or 'suite' in k: category='ESTANCIA FERROVIARIA'; subtitle='Descansa entre historias, viaja entre recuerdos.'
    elif 'paquete' in k: category='PAQUETE DE EXPERIENCIAS'; subtitle='Una historia, muchas estaciones.'
    elif 'gastronom' in k or 'gastronom' in cat: category='EXPERIENCIA GASTRONÓMICA'; subtitle='Descubre el destino a través de sus sabores.'
    elif cat in ('cultura','historia'): category='EXPERIENCIA CULTURAL'; subtitle='Descubre las historias que guarda cada estación.'
    else: category=kind.upper(); subtitle='Tu próxima historia comienza en el andén.'
    when=_value(booking.get('when')); time=when.split('·',1)[1].strip() if '·' in when else ''
    if time: time=time.replace(':','h')
    guests=booking.get('guests'); guests=f'{guests:02d}' if isinstance(guests,int) else _value(guests)
    rows=[(('VIAJERO TITULAR',guest,'person'),('VIAJEROS',guests,'group')),
          (('LLEGADA' if booking.get('end') else 'FECHA DEL VIAJE',_date(when),'calendar'),('SALIDA',_date(booking['end']),'calendar') if booking.get('end') else ('HORA DEL ENCUENTRO',time or 'No registrada','clock')),
          (('DESTINO',_value(booking.get('destination') or 'Ambato, Ecuador'),'pin'),('IMPORTE DEMO',_price(booking.get('price')),'price'))]
    # Width-aware wrapping and independent row heights prevent overlap.
    # A compact single-line heading for ordinary names; long names wrap without clipping.
    title_size=_fit(name,52,810)
    if title_size>=35: title_lines=[name]
    else: title_size=43; title_lines=_lines(name,title_size,810)
    title_step=round(title_size*1.20)
    title_y=620; subtitle_size=26; subtitle_lines=_lines(subtitle,subtitle_size,800)
    subtitle_y=title_y+(len(title_lines)-1)*title_step+39
    rule=subtitle_y+(len(subtitle_lines)-1)*32+29
    cursor=rule+18; content=[]
    for row in rows:
        widths=(345,286); positions=(110,548); value_size=33
        vals=[_lines(item[1],value_size,w) for item,w in zip(row,widths)]
        n=max(map(len,vals)); row_h=49+n*36
        for (label,value,ic),lines,x,w in zip(row,vals,positions,widths):
            content.append(_icon(ic,x,cursor+16))
            label_size=_fit(label,17,w,1.1)
            content.append(_text(x+57,cursor+20,label,label_size,DARK,weight='bold',extra='letter-spacing="1.1"'))
            for j,line in enumerate(lines):
                content.append(_text(x+57,cursor+53+j*36,line,value_size,DARK,weight='bold'))
        content.append(f'<path d="M525 {cursor+5}v{row_h-12}M106 {cursor+row_h}H894" stroke="#a88a55" stroke-width="1.3"/>'); cursor+=row_h+5
    sy=cursor+4; perf=sy+154; stub=perf+26; height=stub+218
    logo=Path(logo_path) if logo_path else None
    if logo and logo.is_file():
        mime='image/png' if logo.suffix.lower()=='.png' else 'image/jpeg'; uri=f'data:{mime};base64,'+b64encode(logo.read_bytes()).decode()
        mark=f'<image x="326" y="40" width="348" height="126" href="{uri}" xlink:href="{uri}" preserveAspectRatio="xMidYMid meet"/>'
    else: mark=_text(500,115,'ANDEN 1900',48,RED,'middle','bold')
    status_color=TEAL if status.casefold()=='reservado' else RED if status.casefold()=='cancelado' else INK
    status_size=_fit(status.upper(),35,365,1)
    stamp=f'''<g transform="translate(500 {sy+71}) rotate(-7)" stroke="{status_color}" fill="none"><path d="M-203 -49h406l20 17v64l-20 17h-406l-20-17v-64Z" stroke-width="4"/><path d="M-195 -40h390l18 14v52l-18 14h-390l-18-14v-52Z" stroke-width="1.6"/><path d="M-183 -19h99m168 0h99M-183 28h146m74 0h146" stroke-width="1.5"/>{_stars(status_color)}{_text(0,19,status.upper(),status_size,status_color,'middle','bold',extra='letter-spacing="1"')}<circle cy="34" r="10"/><path d="M-10 34h20m-10-10v20m-7-17 14 14m0-14-14 14"/></g>'''
    seal=f'''<g transform="translate(822 {stub+67}) rotate(-10)" stroke="{RED}" fill="none"><circle r="69" stroke-width="2.5"/><circle r="62" stroke-width="1.2"/><path d="M-50 21l30-27 15 9 15-30 43 46M-49 26q45-12 97 0M10-27l-7 25 11-9 14 12" stroke-width="2"/>{_text(0,-34,'ANDEN 1900',15,RED,'middle','bold',extra='letter-spacing="1"')}{_text(0,47,'AMBATO',13,RED,'middle','bold')}<path d="M-15 33q15 17 30 0"/></g>'''
    idsize=_fit(identifier,38,330)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="ticketTitle"><title id="ticketTitle">Boleto ANDEN 1900 · {_safe(identifier)}</title>
<defs>
<linearGradient id="paper" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff0cf"/><stop offset=".45" stop-color="#f5e4bf"/><stop offset="1" stop-color="#ebd3a5"/></linearGradient>
<linearGradient id="wine" x2="1" y2="1"><stop stop-color="#641a18"/><stop offset=".5" stop-color="{RED}"/><stop offset="1" stop-color="#591716"/></linearGradient>
<pattern id="grain" width="29" height="23" patternUnits="userSpaceOnUse"><path d="M2 4l3 1m12 8l2 1m-13 6h4m15-19 2 1" stroke="#a4854c" stroke-opacity=".10" stroke-width=".7"/><circle cx="20" cy="19" r=".7" fill="#946c3c" opacity=".12"/></pattern>
<pattern id="mountHatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(24)"><path d="M0 0v7m3 0V0" stroke="#735335" stroke-width=".8" opacity=".5"/></pattern><pattern id="fieldHatch" width="8" height="5" patternUnits="userSpaceOnUse"><path d="M0 2h8M3 5h3" stroke="#907047" opacity=".38" stroke-width=".6"/></pattern><pattern id="trainHatch" width="5" height="6" patternUnits="userSpaceOnUse"><path d="M0 0v6" stroke="#4e3522" stroke-width=".7" opacity=".65"/></pattern>
<clipPath id="artclip"><rect width="792" height="252" rx="14"/></clipPath><clipPath id="ticketclip"><path d="{_outline(height,perf)}"/></clipPath></defs>
<g clip-path="url(#ticketclip)"><path d="{_outline(height,perf)}" fill="url(#wine)"/><rect width="1000" height="{height}" fill="url(#grain)"/><rect x="52" y="39" width="896" height="{height-78}" rx="29" fill="none" stroke="#d8b773" stroke-width="5"/><rect x="63" y="50" width="874" height="{height-100}" rx="25" fill="none" stroke="#edcf8c" stroke-width="1.7"/>
<path d="M80 215Q80 205 102 205H898Q920 205 920 215V{height-64}Q920 {height-48} 898 {height-48}H102Q80 {height-48} 80 {height-64}Z" fill="url(#paper)" stroke="#d8b773" stroke-width="4"/><rect x="86" y="207" width="828" height="{height-262}" fill="url(#grain)"/><rect x="91" y="211" width="818" height="{height-270}" rx="14" fill="none" stroke="#a88a55" stroke-width="1.4"/>
{_scroll(74,56)}{_scroll(926,56,-1,1)}{_scroll(86,219,.31,.31)}{_scroll(914,219,-.31,.31)}{_scroll(64,height-49,.37,-.37)}{_scroll(936,height-49,-.37,-.37)}
<path d="M325 25H675Q691 25 697 46Q726 48 726 97Q726 145 697 151Q691 173 675 173H325Q309 173 303 151Q274 145 274 97Q274 48 303 46Q309 25 325 25Z" fill="#ece7d4" stroke="#e7c580" stroke-width="6"/><path d="M329 33H671Q686 33 689 53Q718 54 718 97Q718 137 689 144Q685 165 671 165H329Q315 165 311 144Q282 137 282 97Q282 54 311 53Q314 33 329 33Z" fill="none" stroke="#956e3b" stroke-width="1.8"/>{mark}
{_text(500,193,'AMBATO · ECUADOR',20,CREAM,'middle','bold',extra='letter-spacing="5"')}<path d="M140 185h145m430 0h145" stroke="#e2bf79" stroke-width="3"/>
<rect x="104" y="222" width="792" height="252" rx="14" fill="#e9d4ad" stroke="#956e3b" stroke-width="4"/><g transform="translate(104 222)">{_photo()}</g><rect x="104" y="222" width="792" height="252" rx="14" fill="none" stroke="#b08a50" stroke-width="3"/>{_scroll(113,233,.28,.28)}{_scroll(887,233,-.28,.28)}
{_sprig(104,516,1.05,1)}{_sprig(896,516,-1.05,1)}
<path d="M199 508Q500 458 801 508L771 538 794 580Q500 548 206 580L229 538Z" fill="{TEAL}" stroke="#d6b573" stroke-width="5"/><path d="M211 513Q500 469 789 513L760 538 781 571Q500 540 219 571L240 538Z" fill="none" stroke="#e7cd90" stroke-width="1.8"/>
{_text(500,521,'BOLETO DIGITAL',30,CREAM,'middle','bold',extra='letter-spacing="4"')}{_text(500,551,category,_fit(category,22,495,1),CREAM,'middle','bold',extra='letter-spacing="1"')}
{''.join(_text(500,title_y+i*title_step,line,title_size,RED,'middle','bold',extra='font-style="italic"') for i,line in enumerate(title_lines))}{''.join(_text(500,subtitle_y+i*32,line,subtitle_size,DARK,'middle',extra='font-style="italic"') for i,line in enumerate(subtitle_lines))}
<path d="M110 {rule}H464m72 0H890" stroke="#a88a55" stroke-width="2"/>{_sprig(475,rule-6,.31,.31)}{_sprig(525,rule-6,-.31,.31)}
{''.join(content)}{_sprig(150,sy+40,1.15,1)}{_sprig(850,sy+40,-1.15,1)}{stamp}
<path d="M69 {perf}H931" stroke="#78502c" stroke-width="3.2" stroke-dasharray="9 10" stroke-linecap="round"/>
{_qr(identifier,120,stub+1,138)}<path d="M282 {stub+4}v141M718 {stub+4}v141" stroke="{RED}" stroke-width="1.6"/>{_text(500,stub+19,'N.º DE RESERVA',18,DARK,'middle','bold',extra='letter-spacing="2"')}<path d="M326 {stub+30}H674l12 11v39l-12 11H326l-12-11v-38Z" fill="none" stroke="#a88a55" stroke-width="1.5"/>{_text(500,stub+70,identifier,idsize,RED,'middle','bold')}{_text(500,stub+110,'Cada viaje cuenta una historia.',_fit('Cada viaje cuenta una historia.',24,400),DARK,'middle',extra='font-style="italic"')}{_text(500,stub+137,'DEMOSTRACIÓN · SIN VALIDEZ COMERCIAL',_fit('DEMOSTRACIÓN · SIN VALIDEZ COMERCIAL',13,400,.8),DARK,'middle','bold',extra='letter-spacing=".8"')}{seal}
</g></svg>'''

def render_ticket(booking, guest, logo_path):
    import streamlit as st
    svg=build_ticket_svg(booking,guest,logo_path)
    if svg is None:
        st.info('Todavía no tienes una reserva con boleto.'); return
    payload=svg.encode('utf-8'); uri='data:image/svg+xml;base64,'+b64encode(payload).decode('ascii')
    st.markdown(f'<div class="anden-ticket-v40" style="width:100%;max-width:680px;margin:12px auto 20px;box-sizing:border-box"><img src="{uri}" alt="Boleto digital ANDEN 1900, reserva {_safe(booking["id"])}" style="display:block;width:100%;height:auto;filter:drop-shadow(0 7px 9px #25241f26)"/></div>',unsafe_allow_html=True)
    # Keyed container scopes the button styling to this specific ticket.
    key='anden_ticket_save_'+str(booking['id'])
    with st.container(key=key):
        st.markdown(f'<style>.st-key-{_safe(key)} [data-testid="stDownloadButton"] button{{background:{RED};color:{CREAM};border:1.5px solid {GOLD};border-radius:14px;font-family:Georgia,serif;font-size:1.12rem;font-weight:700;padding:.65rem 1rem;min-height:3rem;}}.st-key-{_safe(key)} [data-testid="stDownloadButton"] button:hover{{background:#641a18;color:{CREAM};border-color:{GOLD};}}</style>',unsafe_allow_html=True)
        st.download_button('Guardar mi boleto',data=payload,file_name=f'{booking["id"]}.svg',mime='image/svg+xml',key='v40_download_'+str(booking['id']),use_container_width=True,icon=':material/download:')
