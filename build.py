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
slugs=list(pages)
blocks=''
for group,label in enumerate(groups):
    blocks+=f'<section id="g{group}"><h2>{label}</h2><div class="grid">'
    for n,(slug,(g,title,desc,content)) in enumerate(pages.items()):
        if group!=g:continue
        blocks+=f'<article><small>{["Oblicz","Przeczytaj","CSV + PDF","Podgląd"][g]} ↗</small><h3><a href="./{slug}/">{title}</a></h3><p>{desc}</p></article>'
        related=[slugs[n%3+3*j] for j in range(3)] if g!=3 else ['kosztorys-remontu','wycena-malowania']
        links=''.join(f'<a href="../{s}/">{pages[s][1]} →</a>' for s in related if s!=slug)
        dest=out/slug
        dest.mkdir(exist_ok=True)
        url=base+slug+'/'
        meta=json.dumps({'@context':'https://schema.org','@type':'Article' if g==1 else 'WebPage','name':title,'headline':title,'url':url,'description':desc,'inLanguage':'pl-PL','author':{'@type':'Organization','name':'Kris AI Studio'}},ensure_ascii=False)
        (dest/'index.html').write_text(f'''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Kris AI Studio</title><link rel="canonical" href="{url}">
<meta name="description" content="{escape(desc)}"><meta property="og:title" content="{title}">
<meta property="og:url" content="{url}"><script type="application/ld+json">{meta}</script><style>{style}{extra}</style></head>
<body><nav><a class="logo" href="../"><b>K</b>Kris AI Studio</a><a href="../kosztorys-pwa/">Kosztorys online ↗</a></nav>
<main><a href="../#g{g}"><small>← {label}</small></a><h1>{title}</h1><p>{desc}</p>{content}
<aside><h2>Przyda Ci się również</h2>{links}<a href="../kosztorys-pwa/">Przygotuj własną wycenę →</a></aside></main>
<footer>© Kris AI Studio <a href="../">Strona główna</a></footer></body></html>''',encoding='utf8')
    blocks+='</div></section>'
home=home.replace('<section id="katalog">',blocks+'<section id="katalog">')
home=home.replace('Mniej papierologii.<br><em>Więcej czasu.</em>','Policz koszt<br><em>remontu.</em>').replace('href="#katalog">Zobacz produkty ↓','href="#g0">Kalkulatory ↓</a> <a class="btn" href="#katalog">Katalog')
home=home.replace('</header>','''</header><div class="line" style="padding-top:18px"><a href="#g1">Poradniki</a><a href="#g2">Kosztorysy do pobrania</a><a href="#g3">Produkty</a></div>''')
home=home.replace('Kris AI Studio – kosztorys budowlany, prompty AI i checklisty','Kris AI Studio – kalkulatory budowlane i kosztorysy remontu')
home=home.replace('Kris AI Studio udostępnia bezpłatny kosztorys budowlany na telefon. Poznaj też przykładowy katalog promptów AI, arkuszy wycen i list odbioru remontu.','Policz zużycie farby, płytek i paneli. Pobierz przykładowe kosztorysy remontu w CSV lub PDF i przygotuj własną wycenę na telefonie.')
assert home.count('id="g0"')==1 and '#g0">Kalkulatory' in home
(out/'index.html').write_text(home,encoding='utf8')
urls=[base,base+'kosztorys-pwa/']+[base+s+'/' for s in slugs]
root=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for url in urls:
    html=(out/url[len(base):]/'index.html').read_text(encoding='utf8')
    assert f'rel="canonical" href="{url}"' in html
    ET.SubElement(ET.SubElement(root,'url'),'loc').text=url
ET.indent(root)
ET.ElementTree(root).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(out/'sitemap.txt').write_text('\n'.join(urls)+'\n',encoding='utf8')
print(len(urls),'adresów')

# Osobne raporty pokrycia w Search Console, bez zmiany dotychczasowych URL.
namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
index = ET.Element("sitemapindex", xmlns=namespace)
listed = []
for number, key in enumerate(("narzedzia","poradniki","wyceny","katalog")):
    subset = urls[:2] if number == 0 else []
    subset.extend(base + slug + "/" for slug, value in pages.items() if value[0] == number)
    if not subset:
        continue
    part = ET.Element("urlset", xmlns=namespace)
    for address in subset:
        ET.SubElement(ET.SubElement(part,"url"),"loc").text = address
    listed.extend(subset)
    filename = "mapa-" + key + ".xml"
    ET.indent(part)
    ET.ElementTree(part).write(out/filename, encoding="utf-8", xml_declaration=True)
    ET.SubElement(ET.SubElement(index,"sitemap"),"loc").text = base + filename
assert sorted(listed) == sorted(urls) and len(set(listed)) == len(urls)
ET.indent(index)
ET.ElementTree(index).write(out/"sitemap-index.xml", encoding="utf-8", xml_declaration=True)
