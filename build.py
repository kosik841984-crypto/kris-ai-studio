"""Budowa statycznego poradnika w katalogu public. Tylko biblioteka standardowa."""
from pathlib import Path
import csv, json, shutil, re
from xml.etree import ElementTree as ET
from html import escape

out = Path('public')
out.mkdir(exist_ok=True)
base = 'https://kosik841984-crypto.github.io/kris-ai-studio/'
for f in ['googled4f2b46f15ac5b2a.html','kosztorys-pwa/index.html','kosztorys-pwa/manifest.json',
          'kosztorys-pwa/sw.js','kosztorys-pwa/192.png','kosztorys-pwa/512.png']:
    (out/f).parent.mkdir(exist_ok=True)
    shutil.copyfile(f,out/f)

groups = ['Kalkulatory budowlane','Poradniki remontowe','Przykładowe kosztorysy','Katalog demonstracyjny']
pages = {}
def page(group,slug,title,desc,content):
    assert slug not in pages and re.fullmatch('[a-z0-9-]+', slug)
    pages[slug] = group,title,desc,content

calcjs = r"""
<script>
const fields=Array.from(document.querySelectorAll('input'));
const result=document.querySelector('output');
const fmt=n=>n.toLocaleString('pl-PL',{maximumFractionDigits:4});
function recalc(){
 const vals=fields.map(f=>{
   const s=f.value.trim().replace(',','.'),v=Number(s);
   const ok=/^\d+(\.\d{1,4})?$/.test(s)&&v>=Number(f.dataset.min)&&v<=Number(f.dataset.max);
   f.setAttribute('aria-invalid',!ok);
   return ok?v:NaN;
 });
 if(!vals.every(Number.isFinite)){result.textContent='Sprawdź zaznaczone pola i zakresy. Podaj do 4 miejsc po przecinku.';return}
 const [a,b,c,d,e,f]=vals;
 const need=FORMULA;
 if(!(need>0)){result.textContent='Otwory muszą być mniejsze niż powierzchnia ścian.';return}
 const packs=Math.max(1,Math.ceil(need/f-Number.EPSILON*Math.max(1,need/f)*4));
 result.textContent=fmt(need)+' UNIT · '+fmt(packs)+' opak. × '+fmt(f)+' UNIT = '+fmt(packs*f)+' UNIT';
}
fields.forEach(f=>f.oninput=recalc);
document.querySelector('#reset').onclick=()=>{fields.forEach(f=>f.value=f.defaultValue);recalc()};
recalc();
</script>"""
def calc(slug,title,desc,fields,formula,unit,note):
    html='<section class="calc"><div class="inputs">'
    for name,val,lo,hi in fields:
        html+=f'<label>{name}<input inputmode="decimal" value="{val}" data-min="{lo}" data-max="{hi}"><small>{lo} – {hi}</small></label>'
    html+='</div><output aria-live="polite"></output><button id="reset">Przywróć przykład</button></section>'
    page(0,slug,title,desc,html+'<h2>Jak liczymy?</h2>'+note+calcjs.replace('FORMULA',formula).replace('UNIT',unit))

dims=[('Długość (m)',5,0.01,1000),('Szerokość (m)',4,0.01,1000)]
waste=('Zapas (%)',10,0,100)
calc('ile-farby','Kalkulator farby do ścian','Oblicz litry farby na prostokątny pokój po odjęciu drzwi i okien. Wynik nie obejmuje sufitu.',
 dims+[('Wysokość (m)',2.5,0.01,100),('Otwory razem (m²)',5,0,100000),('Wydajność (m²/l)',10,0.01,1000),('Puszka (l)',5,0.01,1000)],
 '(2*(a+b)*c-d)*2/e','l','''<p>Przyjmujemy <b>dwie warstwy</b>. Obwód pokoju mnożymy przez wysokość, odejmujemy otwory, podwajamy wynik i dzielimy przez wydajność jednej warstwy z etykiety farby.</p>
<p>Pokój 5 × 4 m ma obwód 18 m. Przy wysokości 2,5 m i otworach 5 m² zostaje 40 m² ścian. Dwie warstwy przy 10 m²/l wymagają 8 l. Kupując tylko puszki po 5 l, zamówisz 10 l.</p>''')
calc('ile-plytek','Kalkulator płytek na podłogę','Policz zapas na docinki i liczbę pełnych paczek. Podaj powierzchnię paczki z etykiety.',
 dims+[('Powierzchnia pomijana (m²)',0,0,1000000),waste,('Dodatkowa wnęka (m²)',0,0,1000000),('Paczka (m²)',1.44,0.01,1000)],
 '(a*b-c+e)*(1+d/100)','m²','''<p>Do pola podłogi dodajemy wnękę i odejmujemy powierzchnię pomijaną. Dopiero wtedy naliczamy zapas. Wynik dzielimy przez metraż paczki i zaokrąglamy w górę.</p><p>Dla 20 m² z zapasem 10% potrzeba 22 m². Piętnaście paczek po 1,44 m² daje tylko 21,6 m². Szesnaście daje 23,04 m². Dla wzoru po skosie dobierz zapas według rozrysowanych docinek.</p>''')
calc('ile-paneli','Kalkulator paneli podłogowych','Sprawdź liczbę paczek do dwóch pomieszczeń przy jednym wzorze paneli i wspólnym zapasie.',
 dims+[('Drugi pokój (m²)',12,0,1000000),waste,('Powierzchnia wyłączona (m²)',0,0,1000000),('Paczka (m²)',2.2,0.01,1000)],
 '(a*b+c-e)*(1+d/100)','m²','''<p>Sumujemy pola, odejmujemy wyłączenia, dodajemy procent na odpady i zaokrąglamy do paczek. Dla jednego pokoju wpisz 0 w drugim polu powierzchni.</p><p>Przykład: 20 + 12 m² po doliczeniu 10% daje 35,2 m², czyli dokładnie 16 paczek po 2,2 m². Jeśli pokoje mają inne dekory, wykonaj dwa osobne obliczenia.</p>''')

page(1,'pomiar-scian','Jak zmierzyć ściany do malowania?','Zapisz wymiary tak, by oddzielić metraż do malowania od ilości kupowanej farby.','''
<h2>1. Zmierz każdy odcinek</h2><p>W prostokątnym pokoju 5 × 4 m dodaj długości czterech ścian. To 18 m, a przy wysokości 2,5 m otrzymasz 45 m². Przy uskoku podziel ścianę na prostokąty. Zmierz też boki wnęk, jeśli mają być malowane.</p>
<h2>2. Odlicz niemalowane miejsca</h2><p>Drzwi 1 × 2 m oraz okno 2 × 1,5 m zajmują łącznie 5 m². Pozostaje 40 m². Sufit ma osobne 20 m². Jeśli używasz innej farby na sufit, policz ją osobno.</p>
<h2>3. Uzgodnij zakres z wykonawcą</h2><p>W kosztorysie wpisz 40 m² i zaznacz, że cena obejmuje dwie warstwy. Wpisanie 80 m² przy tej samej stawce podwoiłoby robociznę. Osobno opisz gruntowanie, naprawy i zabezpieczenie podłogi.</p>''')
page(1,'plytki-zapas','Jak policzyć zapas płytek i docinki?','Sprawdź, kiedy sama powierzchnia podłogi zaniża zamówienie.','''
<h2>Rozrysuj układ</h2><p>Na szkicu zaznacz kierunek układania, próg i wnęki. Przy szerokości 2,1 m i płytkach szerokości 60 cm trzy całe płytki zajmują 1,8 m. Pozostaje pas około 30 cm przed uwzględnieniem spoin i szczelin. Sprawdź, czy odcięty fragment da się wykorzystać po drugiej stronie.</p>
<h2>Porównaj warianty zakupu</h2><p>Dla 20 m² przy paczce 1,44 m² zapas 5% oznacza 21 m² i 15 paczek. Przy 10% wyjdzie 22 m² i 16 paczek. Dopłata to cena jednej paczki. To dwa scenariusze do porównania, a nie uniwersalne zalecenie.</p>
<h2>Rozdziel zakup i montaż</h2><p>Materiał wyceń według pełnych opakowań, a ułożenie według ustalonego rzeczywistego metrażu. Wyjaśnij wątpliwości przed zamówieniem, zwłaszcza koszt wiercenia otworów i obróbki krawędzi.</p>''')
page(1,'kosztorys-remontu','Jak przygotować kosztorys remontu?','Przejdź od pomiarów do oferty, którą można porównać z inną wyceną.','''
<h2>Zacznij od jednostek</h2><p>Panele wpisz w paczkach, montaż w m², listwy w metrach bieżących, a transport jako komplet. Dla pokoju 5 × 4 m z drzwiami szerokości 1 m potrzebujesz 17 mb listew przed docinkami. Nie przeliczaj ich według 20 m² podłogi.</p>
<h2>Oddziel koszty od ceny</h2><p>Jeżeli materiał kosztuje 800 zł netto, a robocizna 600 zł, podstawą jest 1400 zł. Narzut 10% to 140 zł, rezerwa 5% to 70 zł. W naszym kosztorysie oba liczymy od podstawy. Cena przed VAT wynosi 1610 zł. Zweryfikuj właściwą stawkę dla swojego zlecenia.</p>
<h2>Przed wysłaniem PDF</h2><p>Sprawdź, kto kupuje materiał, czy cena zawiera transport i wyniesienie odpadów oraz jak rozliczacie prace dodatkowe. Wyślij widok klienta. Wewnętrzny CSV zawiera koszty zakupu.</p>''')

def estimate(slug,title,desc,rows):
    folder=out/slug
    folder.mkdir(exist_ok=True)
    total=0
    body='<section><p>Przykład edukacyjny. Kwoty netto w złotych są umowne, bez VAT, narzutu i rezerwy.</p><table>'
    with (folder/'kosztorys.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        labels=['Pozycja','Ilość','J.m.','Cena netto (zł)','Wartość netto (zł)']
        writer.writerow(labels)
        body+='<tr>'+''.join(f'<th>{x}</th>' for x in labels)+'</tr>'
        for name,n,u,price in rows:
            total+=n*price
            cells=[name,n,u,price,n*price]
            writer.writerow(cells)
            body+='<tr>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>'
        writer.writerow(['Razem netto','','','',total])
    page(2,slug,title,desc,body+f'</table><h2>Razem netto · {total} zł</h2><a class="btn primary" download href="./kosztorys.csv">Pobierz CSV</a> <button onclick="window.print()">Drukuj / PDF</button></section><p>Otwórz CSV w arkuszu, wybierając średnik jako separator. Plik zawiera stałe wartości. Do przeliczenia własnych cen użyj kosztorysu online.</p>')
estimate('wycena-malowania','Kosztorys malowania 40 m² ścian','Dwie warstwy białej farby, przygotowane podłoże. Bez malowania sufitu i napraw tynku.',[
('Farba 5 l',2,'szt.',130),('Folia i taśma',1,'kpl.',45),('Malowanie dwukrotne',40,'m²',22)])
estimate('wycena-plytek','Kosztorys układania płytek na 20 m²','Płytki po 1,44 m² w paczce. Bez skuwania, wyrównywania i hydroizolacji.',[
('Płytki',16,'pacz.',115),('Klej i fuga',1,'kpl.',270),('Układanie',20,'m²',105)])
estimate('wycena-paneli','Kosztorys paneli na 32 m²','Dwa pokoje z jednym wzorem paneli. Podłoże gotowe, bez listew i demontażu.',[
('Panele 2,2 m²',16,'pacz.',120),('Podkład 10 m²',4,'rol.',65),('Montaż',32,'m²',35)])

for slug,title,desc,sample in [
 ('prompty-ai','10 promptów AI dla firm usługowych','PDF · Przykład przygotowania odpowiedzi na zapytanie o remont.','„Na podstawie poniższego zakresu napisz krótkie potwierdzenie otrzymania zapytania. Wypisz trzy pytania potrzebne do wyceny. Nie obiecuj terminu ani ceny. Zakres: malowanie dwóch pokoi po zalaniu”. Przed użyciem usuń dane klienta i sprawdź odpowiedź.'),
 ('arkusz-pro','Kalkulator Wyceny i Kosztorysu PRO','XLSX / Google Sheets · Zobacz, jak rozdzielić materiał i robociznę w arkuszu.','W kolumnie A wpisz zakres, B — ilość, C — materiał na jednostkę, D — robociznę na jednostkę. W E2 wpisz =B2*(C2+D2). Dla 12 m², materiału po 25 zł i robocizny po 40 zł otrzymasz 780 zł netto.'),
 ('odbior-remontu','Check-lista odbioru remontu','PDF · Przykładowy wpis do protokołu odbioru prac malarskich.','Zapisz pomieszczenie, dokładne miejsce, uwagę, numer zdjęcia i termin ponownego sprawdzenia. Przykład: salon, ściana przy oknie, widoczny pas niewymalowanej powierzchni nad listwą, zdjęcie 03. Przy ponownym odbiorze dopisz datę i wynik.'),
 ('pakiet-start','Pakiet START dla wykonawcy','ZIP · Prompty, arkusz i lista odbioru w jednym przykładowym procesie.','Najpierw przygotuj pytania o metraż i stan podłoża. Po pomiarze podziel wycenę na materiał i montaż. Na odbiorze przypisz każdej pozycji z wyceny status, uwagę i datę sprawdzenia. Dzięki temu od razu widać prace spoza ustalonego zakresu.')]:
    page(3,slug,title,desc,f'<h2>Przykład użycia</h2><p>{sample}</p><p>Prezentacja produktu cyfrowego. Sprzedaż jest wyłączona.</p><a href="../#katalog">Zobacz katalog demonstracyjny →</a>')

home=Path('index.html').read_text(encoding='utf8')
style=home.split('<style>')[1].split('</style>')[0]
extra="""main{max-width:820px}h1{font-size:clamp(32px,5vw,52px)}h2{font-size:24px;margin-top:32px}
p{line-height:1.75}section{margin:24px 0;padding:clamp(12px,3vw,26px);background:#e8f6f1;border-radius:20px}
.inputs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr));gap:16px}
label{font-weight:600;font-size:15px}input{display:block;width:100%;margin-top:5px;font-size:16px}
label small{letter-spacing:0}input[aria-invalid=true]{border:2px solid #aa3821}
output{display:block;background:#10243f;color:white;padding:18px;border-radius:12px;margin:18px 0;font-weight:700;font-size:20px}
table{width:100%;font-size:clamp(11px,2.4vw,16px);border-collapse:collapse;table-layout:fixed;overflow-wrap:anywhere}
td,th{padding:9px 2px;text-align:right;border-bottom:1px solid #b5cfc4}td:first-child,th:first-child{text-align:left;width:30%}
aside{margin:36px 0}aside a{display:block;border-top:1px solid #d6dfe5;padding:12px 0;color:#076951}
@media print{nav,aside,button,.btn,footer{display:none!important}body{background:white}}"""
page(0,'kalkulator-remontu','Kalkulator kosztów remontu mieszkania','Policz budżet pomieszczenie po pomieszczeniu. Porównaj materiały i robociznę, dolicz koszty stałe i rezerwę, a potem zapisz wynik w PDF.',Path('flat.html').read_text(encoding='utf-8-sig'))
slugs=list(pages)

# Dwie witryny w jednym artefakcie GitHub Pages.
sites = {'remontiq':'RemontIQ','kodoplot':'KodoPlot'}
logos = {
'remontiq': '''<rect width="100" height="100" rx="23" fill="#103f39"/><path d="M14 48 50 17 86 48" stroke="#fdba58" stroke-width="9" stroke-linejoin="round" fill="none"/><path d="M27 47V78H76" stroke="white" stroke-width="9" fill="none"/><path d="M43 69v8m13-14v14m13-8v8" stroke="#fff" stroke-width="4"/><circle cx="65" cy="48" r="6" fill="#fdba58"/>''',
'kodoplot': '''<rect width="100" height="100" rx="23" fill="#25164c"/><path d="M25 21v58M70 21 41 50l29 29" stroke="#ae96ff" stroke-width="10" stroke-linecap="round" fill="none"/><path d="M25 50h48" stroke="#60efd5" stroke-width="7"/><circle cx="75" cy="50" r="10" fill="#60efd5"/>'''}
for key,brand in sites.items():
    folder=out/key
    folder.mkdir(exist_ok=True)
    (folder/'logo.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>{brand}</title>{logos[key]}</svg>',encoding='utf8')
    shutil.copyfile(out/'googled4f2b46f15ac5b2a.html',folder/'googled4f2b46f15ac5b2a.html')

def write(folder,html):
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'index.html').write_text(html,encoding='utf8')

def redirect(folder,path):
    target=base+path
    write(folder,f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Nowy adres</title>
<link rel="canonical" href="{target}"><meta http-equiv="refresh" content="0;url={target}"></head>
<body><a href="{target}">Przejdź do nowego adresu</a></body></html>''')

def sitemap(dest,items):
    assert len(items)==len(set(items))
    tree=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for address in items:
        html=(out/address[len(base):]/'index.html').read_text(encoding='utf8')
        assert f'rel="canonical" href="{address}"' in html
        ET.SubElement(ET.SubElement(tree,'url'),'loc').text=address
    ET.indent(tree)
    ET.ElementTree(tree).write(dest,encoding='utf-8',xml_declaration=True)

theme='''
.logo{display:flex;align-items:center;gap:10px;font-size:23px}
.logo img{width:42px;height:42px}nav{gap:10px}nav a:nth-child(2){order:0}
header{margin-top:5px}header h1{font-size:clamp(34px,4.7vw,62px)}
header p{font-size:17px}header .btn{margin:4px 5px 4px 0}
.grid article{padding:24px;position:relative}article h3{margin-bottom:4px;font-size:22px}
article p{margin-bottom:2px}.jump:after{content:"";position:absolute;inset:0}
#rooms fieldset{margin:16px 0;border:1px solid #91b6a7;border-radius:16px;min-width:0;break-inside:avoid}#rooms input,#reserve,#extra{width:100%;padding:10px;font-size:16px}input[aria-invalid=true]{outline:2px solid #bd3215}#budget{display:block;background:#103f39;color:white;padding:18px;border-radius:14px;margin:16px 0}main button.btn:not(.primary){color:#103f39;background:#edf6f1}@media print{body:has(#rooms) :is(button,nav,footer){display:none}#budget{color:black;background:white}}
article:has(.jump):hover{border-color:currentColor}section{scroll-margin:20px}
@media(min-width:850px){.trio{grid-template-columns:repeat(3,1fr)}}
@media(max-width:540px){nav a:nth-child(2){order:3}section{margin:32px 0}h2{font-size:26px}}
'''
colors={
'remontiq':'''body{background:#fcfbf6;color:#103f39}header{background:#103f39;color:white}header p{color:#d5e8df}header small,header em{color:#fdba58}header .primary{background:#fdba58;color:#103f39}article{border-color:#e5e3d8}''',
'kodoplot':'''body{background:#f8f7ff;color:#25164c}header{background:#25164c;color:white}header p{color:#e2dafa}header small,header em{color:#60efd5}header .primary{background:#60efd5;color:#25164c}.active,.primary,.dark{background:#5236a5}small,aside a{color:#5236a5}.line.trust span:before{color:#5236a5}'''}

def head(key,path,title,desc,kind='WebPage',detail=False):
    brand=sites[key]
    url=base+key+'/'+path
    icon=('../' if detail else './')+'logo.svg'
    info={'@context':'https://schema.org','@type':kind,'name':title,'headline':title,'inLanguage':'pl-PL','url':url,'description':desc,'publisher':{'@type':'Organization','name':brand,'logo':base+key+'/logo.svg'}}
    return f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><link rel="icon" href="{icon}"><link rel="canonical" href="{url}">
<meta name="description" content="{escape(desc)}"><meta property="og:site_name" content="{brand}">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{url}">
<script type="application/ld+json">{json.dumps(info,ensure_ascii=False)}</script>
<style>{style}{theme}{extra if detail else ''}{colors[key]}</style></head><body>'''

def nav(key,detail=False):
    prefix='../' if detail else './'
    controls='<a class="btn primary" href="'+prefix+'kosztorys-pwa/">Otwórz kosztorys ↗</a>' if key=='remontiq' else '<a href="'+prefix+'#uslugi">Usługi</a><a href="'+prefix+'#katalog">Katalog</a>'
    if key=='kodoplot' and not detail:controls+='<button class="dark" id="basket">Koszyk · <span id="count">0</span></button>'
    return f'<nav><a class="logo" href="{prefix}"><img width="42" height="42" alt="" src="{prefix}logo.svg">{sites[key]}</a>{controls}</nav>'

blocks=['']*4
paths={k:[base+k+'/'] for k in sites}
for n,(slug,(g,title,desc,content)) in enumerate(pages.items()):
    key='kodoplot' if g==3 else 'remontiq'
    brand=sites[key]
    dest=out/key/slug
    paths[key].append(base+key+'/'+slug+'/')
    blocks[g]+=f'<article><small>{["Oblicz","Przeczytaj","CSV + PDF","Zobacz przykład"][g]} ↗</small><h3><a class="jump" href="./{slug}/">{title}</a></h3><p>{desc}</p></article>'
    related=[slugs[n%3+3*j] for j in range(3)] if g!=3 else [s for s in slugs if pages[s][0]==3]
    if g!=3: related.append("kalkulator-remontu")
    links=''.join(f'<a href="../{s}/">{pages[s][1]} →</a>' for s in related if s!=slug)
    if g!=3:links+='<a href="../kosztorys-pwa/">Przygotuj własną wycenę →</a>'
    if g==2:
        dest.mkdir(exist_ok=True)
        shutil.copyfile(out/slug/'kosztorys.csv',dest/'kosztorys.csv')
    write(dest,head(key,slug+'/',title+' | '+brand,desc,'Article' if g==1 else 'WebPage',True)+nav(key,True)+f'''
<main><a href="../#g{g}"><small>← {groups[g]}</small></a><h1>{title}</h1><p>{desc}</p>{content}
<aside><h2>Przyda Ci się również</h2>{links}</aside></main><footer>© {brand}<a href="../">Strona główna</a></footer></body></html>''')
    redirect(out/slug,key+'/'+slug+'/')

def section(g):
    return f'<section id="g{g}"><h2>{groups[g]}</h2><div class="grid trio">{blocks[g]}</div></section>'

hero='''<main><header><div><small>Dom • remont • wycena</small><h1>Policz, zanim<br><em>zaczniesz remont.</em></h1>
<p>Sprawdź, ile materiałów kupić i ile zapłacisz za prace. Przygotuj kosztorys na telefonie, również bez internetu.</p>
<a class="btn primary" href="./kalkulator-remontu/">Policz remont mieszkania →</a><a class="btn" href="#g2" style="color:#103f39">Przykłady wycen</a></div>
<svg viewBox="0 0 420 300" aria-hidden="true"><defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M0 20V0H20" fill="none" stroke="#7cd4ae" opacity=".22"/></pattern></defs>
<rect width="420" height="300" fill="url(#grid)"/><g transform="translate(56 45)">
<path d="M0 0H305V203H0Z" fill="#214f46" stroke="#fff6dc" stroke-width="8"/>
<path d="M183 0V70M183 113V203M183 85H305M0 147H55M100 147H183" stroke="#fff6dc" stroke-width="6"/>
<path d="M5 -17H301M0 -23v12M305 -23v12M-19 0v203M-25 0h12M-25 203h12" fill="none" stroke="#fdba58" stroke-width="2"/>
<path d="M58 147v-42a42 42 0 0 1 42 42M183 70h-43a43 43 0 0 0 43 43" fill="none" stroke="#fdba58"/>
<g fill="#fff6dc" font-family="system-ui" text-anchor="middle" font-size="14"><text x="152" y="-25">5,00 m</text><text x="84" y="65" font-size="24">20 m²</text><text x="246" y="49">7 m²</text></g>
<g transform="translate(126 205) rotate(-23)"><rect width="212" height="36" rx="4" fill="#fdba58"/><path stroke="#103f39" stroke-width="2" d="M12 0v18m12-18v10m12-10v10m12-10v10m12-10v18m12-18v10m12-10v10m12-10v10m12-10v18m12-18v10m12-10v10m12-10v10m12-10v18m12-18v10m12-10v10m12-10v10m12-10v18"/></g></g></svg></header>
<div class="line trust"><a href="#g0">Kalkulatory</a><a href="#g1">Poradniki</a><a href="#g2">Wyceny CSV i PDF</a></div>'''
write(out/'remontiq',head('remontiq','','RemontIQ – darmowy kalkulator remontu i kosztorys budowlany online','Policz zużycie farby, płytek i paneli. Pobierz przykładowe kosztorysy i przygotuj bezpłatną ofertę PDF.')+nav('remontiq')+hero+''.join(section(g) for g in range(3))+'''<section><h2>Darmowa aplikacja dla fachowca</h2><p>Podczas oględzin wpisz ilości i osobne stawki materiałów oraz robocizny. Dla 12 m² płytek po 80 zł i pracy po 100 zł wpisz 12, 80 i 100. Przed narzutami otrzymasz 2 160 zł netto. Zapisz CSV dla siebie, a klientowi wydrukuj ofertę bez cen zakupu.</p><p>Na Androidzie otwórz aplikację w Chrome i wybierz dodanie do ekranu głównego. Przed wyjazdem otwórz ją z internetem i sprawdź w trybie samolotowym. Dane zostają w tej przeglądarce.</p><a class="btn primary" href="./kosztorys-pwa/">Kosztorys budowlany online →</a></section></main><footer>© RemontIQ <a href="./kosztorys-pwa/">Kosztorys na telefon ↗</a></footer></body></html>''')

studio='''<main><header><div><small>Studio cyfrowe • Python i AI</small><h1>Powtarzasz to<br><em>co tydzień?</em></h1>
<p>Tworzymy skrypty, które porządkują dane i zamieniają arkusze w gotowe raporty. Zobacz, jak może wyglądać Twój proces.</p>
<a class="btn primary" href="#uslugi">Poznaj usługi ↓</a></div>
<svg viewBox="0 0 420 300" aria-hidden="true"><g fill="none" stroke="#ad95ff" stroke-width="2">
<rect x="28" y="30" width="246" height="178" rx="18" fill="#352266"/><path d="M28 66H274M54 95h106M54 118h63M54 141h94M54 164h49" stroke-width="5"/>
<circle cx="49" cy="49" r="4" fill="#ad95ff"/><circle cx="66" cy="49" r="4"/><circle cx="83" cy="49" r="4"/>
<rect x="178" y="102" width="211" height="166" rx="16" fill="#f3efff"/>
<path d="M202 128h88m-88 12h52" stroke="#5133a9" stroke-width="5"/>
<path stroke="#ad95ff" stroke-width="19" d="M218 243v-38M251 243v-54M284 243v-33M317 243v-72M350 243v-88"/>
<path d="M120 239H80V188" stroke="#60efd5" stroke-width="4"/><path d="M284 59h60v24" stroke="#60efd5" stroke-width="4"/></g>
<circle cx="120" cy="239" r="7" fill="#60efd5"/><path d="M333 80h22l-11 13z" fill="#60efd5"/></svg></header>
<section id="uslugi"><h2>Co możemy przygotować?</h2><div class="grid trio">
<article><small>01 / Automatyzacja</small><h3>Skrypty w Pythonie</h3><p>Łączenie plików CSV, wykrywanie powtórzeń i porządkowanie nazw. Wynik może zawierać osobną listę rekordów do sprawdzenia.</p></article>
<article><small>02 / Dane</small><h3>Arkusze i raporty PDF</h3><p>Zestawienie sprzedaży, porównanie okresów i podsumowanie kosztów w formie arkusza lub raportu do wydruku.</p></article>
<article><small>03 / Grafika i AI</small><h3>Materiały do publikacji</h3><p>Seria grafik do mediów społecznościowych i szablony poleceń AI dopasowane do opisu usługi.</p></article></div></section>'''
catalog=home[home.index('<section id="katalog">'):]
catalog=catalog.replace('Kris AI Studio','KodoPlot').replace('KRIS AI','KODOPLOT')
catalog=catalog.replace('<a href="./kosztorys-pwa/">Bezpłatna aplikacja</a>','<a href="../remontiq/kosztorys-pwa/">Aplikacja RemontIQ</a>')
catalog=re.sub('<footer>.*?</footer>','<footer>© KodoPlot · Wersja demonstracyjna <a href="https://useme.com/pl/roles/contractor/kris-ai-studio,740108/">Portfolio na Useme ↗</a></footer>',catalog)
write(out/'kodoplot',head('kodoplot','','KodoPlot – automatyzacja w Pythonie, analiza danych i grafika','Poznaj przykłady automatyzacji pracy, raporty PDF, narzędzia AI i katalog demonstracyjny produktów cyfrowych.')+nav('kodoplot')+studio+section(3)+catalog)

app=out/'remontiq'/'kosztorys-pwa'
app.mkdir(exist_ok=True)
paths['remontiq'].append(base+'remontiq/kosztorys-pwa/')
for folder in [out/'kosztorys-pwa',app]:
    for filename in ['manifest.json','sw.js','index.html','192.png','512.png']:
        src=Path('kosztorys-pwa')/filename
        if filename.endswith('png'):
            shutil.copyfile(src,folder/filename)
            continue
        text=src.read_text(encoding='utf8').replace('Kris AI Studio','RemontIQ').replace(base+'kosztorys-pwa/',base+'remontiq/kosztorys-pwa/').replace("version=prefix+'2'","version=prefix+'3'")
        if folder!=app:
            text=text.replace('href="../">← RemontIQ','href="../remontiq/">← RemontIQ')
        (folder/filename).write_text(text,encoding='utf8')

# Zachowaj dawny adres jako wybór projektów.
(out/'studio.webp').write_bytes(Path('studio.webp').read_bytes())
write(out,'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KRIS AI Studio – wybierz stronę</title><link rel="canonical" href="'''+base+'''"><style>'''+style+theme+'''.grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr))}article{position:relative}article .jump:after{content:"";position:absolute;inset:0}main section{padding:24px 0;margin:0 auto}main .studio{display:block;width:clamp(142px,26vh,250px);height:auto;margin:auto;border-radius:50%;box-shadow:0 10px 30px #102e4826}main h1{text-align:center;margin:20px auto 30px;font-size:clamp(32px,5vw,58px)}@media(max-width:650px){main article{padding:16px}article p{margin:6px 0 0}main .studio{width:152px}main .grid{gap:12px}}</style></head>
<body><main><section><img class="studio" src="./studio.webp" alt="KRIS AI Studio" width="220" height="220"><h1>Wybierz stronę</h1><div class="grid">
<article><a class="logo jump" href="./remontiq/"><img src="./remontiq/logo.svg" alt="">RemontIQ</a><p>Kalkulatory budowlane, poradniki i kosztorysy.</p></article>
<article><a class="logo jump" href="./kodoplot/"><img src="./kodoplot/logo.svg" alt="">KodoPlot</a><p>Automatyzacja, dane i produkty cyfrowe.</p></article>
<article><a class="logo jump" href="./twoj-refren/"><img src="./twoj-refren/logo.svg" alt="">Twój Refren</a><p>Piosenki na prezent. Posłuchaj utworu „Dopóki jesteś, Mamo”.</p></article><article><a class="logo jump" href="./wydruki-3d/"><img src="./wydruki-3d/logo.svg" alt="">Wydruki 3D</a><p>Propozycje wydruków i wycena projektów na QIDI Plus 4.</p></article></div></section>''' + Path('portfolio.html').read_text('utf-8-sig') + '''</main></body></html>''')
shutil.copytree(Path('wydruki-3d'), out/'wydruki-3d', dirs_exist_ok=True)
paths['wydruki-3d']=[base+'wydruki-3d/']
music=out/'twoj-refren'
music.mkdir(exist_ok=True)
for name in ('index.html','logo.svg','okladka.svg','prezent.svg','mamo.mp3','baryton.mp3','duet-pelny.mp3','kobiecy.mp3','meski.mp3','duet.mp3'):
    (music/name).write_bytes((Path('twoj-refren')/name).read_bytes())
paths['twoj-refren']=[base+'twoj-refren/']
urls=[base]
index=ET.Element('sitemapindex',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for key,items in paths.items():
    urls.extend(items)
    sitemap(out/key/'sitemap.xml',items)
    ET.SubElement(ET.SubElement(index,'sitemap'),'loc').text=base+key+'/sitemap.xml'
ET.indent(index)
ET.ElementTree(index).write(out/'sitemap-index.xml',encoding='utf-8',xml_declaration=True)
sitemap(out/'sitemap.xml',urls)
(out/'sitemap.txt').write_text('\n'.join(urls)+'\n',encoding='utf8')
print({k:len(v) for k,v in paths.items()})

# Fail the Pages build if the two brand maps overlap or omit canonical pages.
seen=set()
for brand, expected in paths.items():
    doc=ET.parse(out/brand/'sitemap.xml')
    addresses=[el.text for el in doc.findall('{*}url/{*}loc')]
    assert addresses==expected and len(set(addresses))==len(addresses)
    assert all(url.startswith(base+brand+'/') and url not in seen for url in addresses)
    seen.update(addresses)
assert seen==set(urls)-{base}
