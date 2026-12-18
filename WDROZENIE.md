# Kris AI Studio
W katalogu głównym uruchom `python -m http.server 8080 --bind 127.0.0.1`. Otwórz http://127.0.0.1:8080/ i sprawdź wyszukiwanie, koszyk i blokadę płatności.
W kosztorysie wpisz 10 × (20 + 30), narzut 10%, rezerwę 5% i VAT 23%. Wynik to 707,25 zł brutto. Sprawdź CSV i druk oferty. Po komunikacie o gotowości offline odłącz sieć i odśwież aplikację. W Chrome na Androidzie wybierz instalację z menu. Zapis dotyczy jednego projektu w tej przeglądarce. CSV jest wewnętrzny.
W Settings → Pages wybierz GitHub Actions. Push na main lub Actions → Pages → Run workflow publikuje stronę główną i PWA z listy dozwolonych plików. Przy zmianach w aplikacji zwiększ numer version w sw.js. Zamknij poprzednie karty po aktualizacji.
Pages służy wyłącznie do prezentacji projektu. Sprzedaż wymaga innego hostingu (https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Patrz produkty/README_PLIKI.txt.

## Pełna wersja z poradnikami
Przed lokalnym testem uruchom python build.py (Python 3.10+), a następnie python -m http.server 8080 --bind 127.0.0.1 --directory public. Polecenie z początku dokumentu pokazuje jedynie szablon. GitHub Actions buduje stronę od nowa i publikuje wyłącznie public/. Teksty, przykłady i obliczenia są w build.py. Obie mapy powstają podczas budowy. Po zmianie adresów zaktualizuj również kopię sitemap.xml w repozytorium z katalogu public.

## RemontIQ i KodoPlot
Wersja produkcyjna powstaje przez python build.py. Adres / zawiera wybór projektów, /remontiq/ portal, /kodoplot/ studio. Zachowaj stary zakres aplikacji /kosztorys-pwa/ i klucz pamięci, aby nie utracić dostępu do wycen. Logo i osobne mapy generuje build.py. Testuj w świeżym katalogu public zbudowanym z czystego checkoutu. Katalog cyfrowy pozostaje demonstracją.
