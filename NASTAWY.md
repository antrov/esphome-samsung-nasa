# Nastawy krzywej grzewczej, CWU i chłodzenia – plan i historia

> **Status (05.12.2026): plan v3.1 wdrożony.** Właściciel zgłosił wprowadzenie całej tabeli z sekcji 5 (17 wartości), w tym przedłużenia krzywej na mróz i dezynfekcji 70 °C / 10 min. Wartości są zapisane według zgłoszenia, bez odczytu zwrotnego z magistrali. **Teraz:** przez 2–3 doby nic nie zmieniaj, sprawdź punkty z sekcji 5 („Po wdrożeniu") i 6.1, a obserwacje dopisz w sekcji 10. Zapis weryfikacji planu: sekcja 12. **07.12.2026:** do v3.1 dochodzi sześć czujników temperatury w pomieszczeniach i odczyt z rekuperatora (tylko pomiar, nastawy z sekcji 5 bez zmian); posłużą do weryfikacji nastaw v3.1 i ich korekty w v3.2 lub v4, zob. [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md).
>
> **14.12.2026, po tygodniu z czujnikami:** od 09.12 00:36 obowiązuje przesunięcie krzywej **−2,5** (ustawione przez właściciela, wcześniej −1,5). Temperaturę przy nim właściciel uznał za idealną i docelową: parter ok. 23 °C, poddasze ok. 21,3 °C. Krzywa i zawór mieszający działają zgodnie z planem. Dezynfekcja 11/12.12 zakończyła się błędem E919, bo w zasobniku nie ma grzałki (właściciel, 14.12), a sterownik ma FSV 3031 = 1. COP ogrzewania jest niski także w stanie ustalonym (2,36 przy wodzie ok. 30 °C), a gaz tłoczony jest tylko 1–3 K cieplejszy od wody. Praca sprężarki na mokro to hipoteza, a przyczyna nie jest ustalona; kroki sprawdzające bez serwisu są w sekcji 5.10 raportu [W]. Raport z wnioskami i propozycjami v3.2 (do decyzji): [`analizy/2026-12-14-tydzien-1.md`](analizy/2026-12-14-tydzien-1.md); wpis w sekcji 10.
>
> Dokument pełni dwie role: (1) **wpis do historii** nastaw instalacji (co było, co i dlaczego zmieniono, jakie wersje planu odrzucono), (2) **punkt wyjścia do kolejnych zmian** – sekcja 5 to jedyna aktualna tabela nastaw, sekcja 6 mówi, jak je dostrajać, sekcja 9 wylicza, czego nie wiemy, sekcja 10 jest dziennikiem zmian, a sekcja 12 zapisem weryfikacji.

Opisy rejestrów, encji i FSV są w [`catalog/`](catalog/README.md); ten dokument jest o **doborze wartości**. Dokumentacja dla właściciela jest po polsku.

**Legenda źródeł:** **M** – instrukcja Samsunga [`MIM-E03EN.pdf`](MIM-E03EN.pdf) (numery stron PDF) · **V** – Purmo Vido S2, *Instrukcja obsługi i montażu*, wydanie 2021-11-01 (plik właściciela, nie ma go w repozytorium) · **C** – raport z kalkulatora cieplo.app (plik właściciela, nie ma go w repozytorium) · **U** – dane właściciela: menu sterownika, eksporty historii z HA z 10.11 i 05.12.2026 · **K** – kod komponentu · **W** – wniosek lub szacunek, do potwierdzenia.

## 1. Podsumowanie

- **Cel:** 22 °C w domu przez cały rok, CWU 45–50 °C, chłodzenie poddasza latem, jak najmniej ręcznych poprawek krzywej. Kryteria oceny każdej nastawy (05.12.2026): **stała temperatura**, **minimalny koszt** i **brak szkody dla żywotności pompy** (sekcja 12).
- **Dlaczego trzeba było poprawiać:** po częściowym resecie wszystkie punkty krzywej są fabryczne. Zasilanie pompy idzie według fabrycznej krzywej klimakonwektorów WL2 (50 °C przy −10 °C, 35 °C przy +15 °C), czyli ok. 40 °C przy 0 °C. To o ok. 7 K za dużo dla tego domu i nawet przesunięcie −4 nie usuwa przegrzewania (sekcja 3.3).
- **Co wdrożono (05.12.2026):** niższe zasilanie klimakonwektorów (**37 °C przy −10 °C → 27 °C przy +15 °C**, ta sama prosta przedłużona do **41 °C przy −20 °C**), podłogówka przez zawór mieszający (**33 °C przy −10 °C → 25 °C przy +15 °C**, przedłużona do 36 °C przy −20 °C), przesunięcie krzywej z powrotem na 0, samoczynne wyłączanie grzania powyżej 18 °C na zewnątrz, zasobnik CWU 45–50 °C, chłodzenie stałą nastawą wody. Razem 17 wartości (sekcja 5).
- **Wynik weryfikacji (sekcja 12):** kierunek planu jest dobry dla wszystkich trzech celów (niższe zasilanie to jednocześnie mniej przegrzewania, wyższe COP i dłuższe, łagodniejsze cykle sprężarki). Poprawiono pięć opisów niezgodnych z instrukcją (chłodzenie, FSV 1031, 1051, 3021, progi CWU w katalogu), przedłużono krzywą na mróz i dopisano, co mierzyć, żeby cele dało się sprawdzić.
- **Czego nie wiemy:** czy nowa krzywa trafia (brak obserwacji po wdrożeniu), tego, **gdzie** (parter czy poddasze) jest za ciepło, oraz liczby i mocy klimakonwektorów przy niskich temperaturach (sekcja 9).

## 2. Dane wejściowe

### 2.1 Budynek [C]

Raport cieplo.app (dom parterowy z poddaszem, szkielet drewniany). Wartości liczbowe z raportu:

| Wielkość | Wartość |
|---|---|
| Temperatura projektowa (średnia dobowa) | −20 °C |
| Maks. moc na ogrzewanie przy −20 °C i 23 °C w domu | **4,0 kW** (39 W/m²) |
| Dodatkowa moc na CWU | 0,5 kW; razem 4,5 kW (właściciel podał „ok. 4,6 kW") |
| Przeciętna moc przy średniej dobowej +1,8 °C | 2,0 kW |
| Moc potrzebna przy temperaturze biwalentnej −6 °C | 2,7 kW |
| Powierzchnia ogrzewana / kubatura | ok. 102 m² (parter i poddasze po ok. 60 m² wewn.) / ok. 250 m³ |
| Przegrody | ściany 32 cm (wełna 14 cm + styropian 10 cm), dach wełna 20 cm, podłoga styropian 10 cm, okna trójszybowe ok. 27 m² |
| Wentylacja | mechaniczna z odzyskiem ciepła |
| Udział w stratach | okna 26 %, ściany 19 %, dach 18 %, wentylacja 18 %, podłoga 14 %, drzwi 4 % |

Do doboru krzywej liczy się **4,0 kW** (CWU nie idzie przez krzywą grzewczą).

### 2.2 Instalacja i wymagania [U]

- **Urządzenia:** jednostka zewnętrzna AE060RXEDEG i jednostka wewnętrzna (hydro) AE090RNYDEG, czyli system split; czynnik najpewniej R32 [W]. Źródło: protokoły naprawy gwarancyjnej (wymiana zaworu 4-drożnego 28.09.2026, bo się zacinał; wymiana sprężarki i ponownie zaworu 4-drożnego: protokół z 17.11, z danych najpewniej 24.11; naprawa jednostki wewnętrznej po E101/E604: protokół z 25.11, dane z pompy znów od 03.12) [U/W]. Urządzenie kupione 28.02.2022 [U].
- **Strefa 1 – parter:** podłogówka wodna, **z zaworem mieszającym** (potwierdzone przez właściciela 05.12.2026).
- **Strefa 2 – poddasze:** klimakonwektory Purmo Vido S2, model VS 13 (2-rurowy).
- **CWU:** zasobnik ok. 300 l, pompka cyrkulacyjna raz na godzinę. Oczekiwana temperatura 45–50 °C. **Zasobnik nie ma grzałki** (właściciel, 14.12.2026), choć FSV 3031 = 1.
- **Latem:** pompa chłodzi poddasze klimakonwektorami. Oczekiwana temperatura w domu: 22 °C przez cały rok.
- **Wentylacja:** Zehnder ComfoAir Q, projekt 230 m³/h nawiewu i 230 m³/h wywiewu (tabela 1.4 właściciela). Na parterze wywiew przewyższa nawiew o 40 m³/h, na piętrze odwrotnie, więc netto 40 m³/h płynie z piętra na parter [W]. Podział na pomieszczenia: [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcja 2.
- **Sterowanie:** tryb Auto, odniesienie temperatury „Water Out", dwie strefy (FSV 4061 = 1), termostaty zewnętrzne nieużywane (FSV 2091 = 2092 = 0). Brak realnego czujnika pokojowego w pompie, więc regulacja idzie tylko krzywą i ręcznym przesunięciem.
- **Dlaczego nie odniesienie „Indoor" (czujnik sterownika):** przy odniesieniu do temperatury pokojowej tryb Auto, a z nim krzywa grzewcza, jest niedostępny ([M s. 6, 8]). Zostaje stała temperatura wody i włączanie/wyłączanie sprężarki czujnikiem (FSV 2093), czyli gorsze COP i częstsze starty [W]. Krzywa pogodowa bez termostatu jest właściwym wyborem dla kosztów i żywotności; stałość temperatury zapewnia się dokładnością krzywej i powolną korektą przesunięcia (sekcja 6.3).

### 2.3 Klimakonwektory Vido S2 [V]

| Parametr | Wartość | Strona |
|---|---|---|
| Start wentylatora w grzaniu | czujnik wody 10 kΩ na wymienniku pokazuje **co najmniej 30 °C** | 25, 26 |
| Start wentylatora w chłodzeniu | czujnik pokazuje **poniżej 20 °C** | 25 |
| Poniżej progów | wentylator stoi, na wbudowanym panelu miga symbol grzania lub chłodzenia; wersja z pilotem LED: „1 mignięcie + przerwa" | 35; 29 |
| Po osiągnięciu wartości zadanej (przełącznik DIP B) | OFF (fabrycznie): cyklicznie 4 min praca / 10 min przerwa; ON: stale minimalna prędkość | 25 |
| Temperatura wody zasilania maks. / min. | 80 °C / 4 °C | 7 |
| Pojemność wodna VS 13-2P | 1,46 l | 7 |

Karta produktu (krótki PDF „Karta produktu Vido S2") **nie zawiera** progu 30 °C ani mocy dla konkretnego modelu: podaje tylko listy mocy bez przypisania do rozmiarów. Katalog techniczny Purmo 07/2022 nie był dostępny. Moc VS 13 przy niskich temperaturach jest więc szacunkiem (sekcja 4).

## 3. Stan wyjściowy – 05.12.2026 (przed wdrożeniem v3.1)

Sekcja opisuje stan **sprzed** wdrożenia planu; słowo „teraz" oznacza tu 05.12.2026 przed zmianą nastaw. Stan po wdrożeniu: sekcja 5.

### 3.1 Menu sterownika, FSV 20xx i inne [U]

Wszystkie punkty krzywej są **fabryczne** (kolumna MIM-E03EN, [M s. 26](MIM-E03EN.pdf)). Etykiety menu „niska/wysoka" przypisałem do FSV tak: punkty temperatury zewnętrznej #2011/#2012, woda #2021–#2032 (grzanie), #2051/#2052 (zewn., chłodzenie), #2061–#2072 (woda, chłodzenie).

| FSV | Co | Wartość | Fabryczna? |
|---|---|---|---|
| 2011 / 2012 | temp. zewn. – punkt zimny / ciepły (grzanie) | −10 / 15 °C | tak |
| 2021 / 2022 | WL1 (podłogówka): woda przy punkcie zimnym / ciepłym | 40 / 25 °C | tak |
| 2031 / 2032 | WL2 (klimakonwektory): woda przy punkcie zimnym / ciepłym | 50 / 35 °C | tak |
| 2041 | typ krzywej grzania | WL1 (podłoga) | tak (ignorowane przy 2 strefach, [M s. 27]) |
| 2051 / 2052 | temp. zewn. – punkt dolny / górny (chłodzenie) | 30 / 40 °C | tak |
| 2061 / 2062 | WL1 chłodzenie: woda przy 2051 / 2052 | 25 / 18 °C | tak |
| 2071 / 2072 | WL2 chłodzenie: woda przy 2051 / 2052 | 18 / 5 °C | tak |
| 2081 | typ krzywej chłodzenia | WL1 (podłoga) | tak |
| 2091 / 2092 | termostaty zewnętrzne | nieużywane | tak |
| 2093 | termostat pokojowy sterownika | Thermostat On/Off + WL #3 (4) | tak |
| 4013 | temp. zewn. wyłączająca grzanie w trybie Auto | 35 °C | tak |
| 3032 | opóźnienie grzałki booster | 20 min | tak |
| 4041 | zawór mieszający | **1** (wg różnicy temperatur; odczytane przy wdrożeniu 05.12.2026) | nie (fabrycznie 0) |
| 4042 | docelowa różnica temperatur zaworu mieszającego (grzanie) | **5** (odczytane 05.12.2026) | nie (fabrycznie 10) |

### 3.2 Nastawy z eksportów historii HA: 10.11.2026 („przed") i 05.12.2026 („teraz") [U]

Stan „przed" pochodzi z okna awarii (09–10.11), więc część nastaw (np. wyłączone CWU) mogła być doraźna.

| Nastawa | Przed | Teraz |
|---|---|---|
| FSV 1011 chłodzenie, woda maks. | 18 | 25 |
| FSV 1012 chłodzenie, woda min. | 5 | 16 |
| FSV 1021 chłodzenie, pokój maks. | 28 | 30 |
| FSV 1031 grzanie, woda maks. | 37 | **65** |
| FSV 1032 grzanie, woda min. | 19 | 25 |
| FSV 1051 / 3021 CWU maks. | 55 / 55 | 58 / 58 |
| FSV 3022 różnica wyłączenia CWU | 2 | 0 |
| FSV 3025 maks. czas CWU | 90 min | 60 min |
| FSV 3026 maks. czas ogrzewania między cyklami CWU | 1 h | 3 h |
| CWU włączone / tryb CWU | wył. / Eco | wł. / Standard |
| Przesunięcie krzywej | +0,5 | **−4,0** (03–05.12: 0 → +2 → 0 → −1,5 → −4 → −5 → −4) |
| Zadana CWU | 45 | 45 |

Bez zmian: FSV 1022, 1041, 1042, 1052, 3011, 3023, 3024, 3031–3033, 3041–3045, 3051, 3052, 3061, 3071, 4061 (= 1), 5011–5019, 5022; tryb Auto; odniesienie „Water Out".

### 3.3 Diagnoza [W]

1. **Zasilanie idzie po krzywej klimakonwektorów (WL2), nie podłogówki.** Zadana woda `0x427F` po odjęciu przesunięcia to 44,0 − 0,57·T (dopasowanie z danych). Fabryczna WL2 (50 °C przy −10 °C, 35 °C przy +15 °C) daje 44,0 − 0,6·T, czyli 44,60 °C przy −1 °C wobec 44,57 °C z dopasowania. Fabryczna WL1 dałaby 34,6 °C. Przy dwóch strefach FSV 2041 jest pomijane (M s. 27), a krzywa WL2 jest wszędzie wyższa od WL1, więc zasilanie wyznacza WL2. Zgadza się to z rysunkiem w instrukcji przy zaworze mieszającym (M s. 40): temperaturę zasilania Tw2 wyznacza „FCU WL", a podłogówka dostaje „FCU WL − FSV 4042" (FSV 4041 = 1) albo „Floor WL" (FSV 4041 = 2).
2. **Krzywa efektywna z przesunięciem −4 jest nadal za ciepła:** 46 / 43 / 40 / 37 / 34 / 31 °C przy −10 / −5 / 0 / +5 / +10 / +15 °C. Właściciel zgłasza, że mimo −4 jest za ciepło.
3. **Dawna krzywa** (do 10.11): zadana ok. 32,9 − 0,10·T plus przesunięcie +0,5 K, czyli ok. 33 °C płasko. Działała dobrze w zakresie ok. 0…+12 °C (dane z października i listopada), poza słońcem przy ok. +5 °C. **W mrozie nie była sprawdzona.**
4. **Temperatury wody w strefach** (mediana w czasie grzania): strefa 1 27,5 → 29,1 °C, strefa 2 30,4 → 38,7 °C. Zmiana zasilania o ok. +7 K przełożyła się głównie na strefę 2 (klimakonwektory). Strefa 1 wzrosła tylko o 1,6 K, ale przy tak niskich temperaturach to dużo: nadwyżka ponad 22 °C w pokoju rośnie z ok. 5,5 do ok. 7 K, więc podłogówka oddaje rząd 30 % więcej ciepła. Przegrzewanie może więc pochodzić z obu stref (weryfikacja 05.12.2026).
5. **Zawór mieszający pracował w trybie różnicy temperatur** (FSV 4041 = 1, odczytane przy wdrożeniu 05.12.2026) [U]. Podłogówka dostawała zasilanie pomniejszone o FSV 4042 (M s. 40), a krzywa WL1 nie była w ogóle używana, więc każda zmiana zasilania przesuwała podłogówkę o tyle samo. FSV 4042 = 5 (odczytane 05.12.2026) [U], czyli podłogówka miała dostawać wodę o 5 K chłodniejszą od zasilania. Stan „przed" to potwierdza: zadana 33 °C − 5 K = 28 °C wobec zmierzonych 27,5 °C. Stan „teraz" już nie: przy zadanej ok. 40 °C podłogówka powinna mieć ok. 35 °C, a mediana strefy 1 to 29,1 °C (9,6 K poniżej strefy 2). Zawór nie doszedł więc do celu albo nie mógł; przyczyna nieznana (możliwe: za wolna regulacja przy zmienianym co kilka godzin przesunięciu, ograniczenie hydrauliczne, sposób liczenia mediany) [W]. Dla nowej krzywej nie jest to przeszkodą, bo WL1 celuje w ok. 30 °C przy 0 °C, czyli w temperaturę, którą zawór osiągał.
6. **Wniosek:** krzywa musi przechodzić przez ok. 33 °C przy 0 °C (tyle działało), przy +5 °C być niższa (ok. 31 °C), rosnąć w mrozie i dla podłogówki być osobną, niższą krzywą przez zawór mieszający.

## 4. Model obliczeniowy [W]

Cel modelu: sprawdzić, czy krzywa oparta na danych z listopada ma sens fizyczny w mrozie, gdzie brak pomiarów.

- **Strata budynku:** H = 4000 W / (23 − (−20)) K ≈ **93 W/K**. Q(T) = H · (22 − T). Przy −20 °C 3,9 kW, przy 0 °C 2,0 kW, przy +10 °C 1,1 kW. Zgadza się z raportem C: 2,0 kW przy +1,8 °C.
- **Podział na strefy (szacunek z udziałów strat):** poddasze 44,5 %, parter 55,5 %. Przy −20 °C parter ok. 2,2 kW, poddasze ok. 1,7 kW.
- **Podłogówka:** czynne ok. 55 m²; oddawanie 5,5 (płytki) lub 3,8 (drewno) W/(m²·K); zasilanie ≈ 22 + Q/(A·K) + 2 K.
- **Klimakonwektor VS 13:** ok. 2,4 kW na średnim biegu przy 45/35/20 °C (szacunek, nie z katalogu); moc ∝ (ΔT średnie)^1,25; zasilanie = 22 + 20·(Q/2400)^(1/1,25) + 2,5 K.

| Temp. zewn. [°C] | Q domu [W] | Parter [W] | Poddasze [W] | Podłogówka: potrzebne zasilanie, płytki / drewno [°C] | Klimakonwektory: potrzebne zasilanie [°C] |
|---|---|---|---|---|---|
| −20 | 3907 | 2168 | 1739 | 31,2 / 34,4 | 40,0 |
| −15 | 3442 | 1910 | 1532 | 30,3 / 33,1 | 38,5 |
| −10 | 2977 | 1652 | 1325 | 29,5 / 31,9 | 36,9 |
| −5 | 2512 | 1394 | 1118 | 28,6 / 30,7 | 35,4 |
| 0 | 2047 | 1136 | 911 | 27,8 / 29,4 | 33,7 |
| +5 | 1581 | 878 | 704 | 26,9 / 28,2 | 32,0 |
| +10 | 1116 | 620 | 497 | 26,0 / 27,0 | 30,2 |
| +15 | 651 | 361 | 290 | 25,2 / 25,7 | 28,2 |

Model jest **spójny** z danymi: dla klimakonwektorów daje ok. 33,7 °C przy 0 °C, a ok. 33 °C działało. Nie jest to niezależne potwierdzenie (poprawka z weryfikacji 05.12.2026): moc klimakonwektorów 2,4 kW jest szacunkiem, a nie wartością z katalogu, więc zgodność w jednym punkcie mogła wyjść z doboru założeń. Model służy do nadania krzywej sensownego **nachylenia**, a poziom wyznaczają dane.

**Ograniczenia:**

- Podział stref, rodzaj posadzki, **liczba** i moc klimakonwektorów VS 13 to założenia (model liczy poddasze jak jedno urządzenie 2,4 kW).
- Kalibracja opiera się na dwóch punktach (dawna krzywa dobra, obecna za ciepła), oba z zakresu 0…+12 °C.
- Model pomija zyski wewnętrzne i słoneczne (ludzie, sprzęt, okna 27 m²). Przy zyskach rzędu 0,4–0,6 kW dom przestaje potrzebować ogrzewania już przy ok. 16–17 °C na zewnątrz (22 °C − zyski / 93 W/K), więc w łagodną pogodę model **zawyża** potrzebę, a w mrozie błąd jest mały [W].
- Klimakonwektory mają własną nastawę temperatury (V s. 25), więc poddasze reguluje się samo, o ile woda jest dość ciepła (próg 30 °C, sekcja 5.1). Krzywa WL2 musi więc być **wystarczająca**, a niekoniecznie dokładna; dokładna musi być krzywa podłogówki WL1, bo parter nie ma żadnej regulacji pokojowej [W].

Skrypt do odtworzenia: załącznik A.

## 5. Plan nastaw (jedyna aktualna tabela)

Wdrożone 05.12.2026 według zgłoszenia właściciela [U]. Kolumna „Przed" to stan sprzed wdrożenia i zarazem **instrukcja cofnięcia**. Rejestry 20xx, 4013 i 4041 mają od 14.12.2026 encje w YAML (sekcja 8), ale zapisu z Home Assistant nie sprawdzono, więc na razie zmieniaj je na sterowniku.

| Wdrożone | Sekcja | Rejestr | Komunikat NASA | Przed | Ustawiono | Po co |
|---|---|---|---|---|---|---|
| [x] | Krzywa | FSV 2011 – temp. zewn. punktu zimnego krzywej | `0x4254` | −10 | **−20** (v3.1; v3: −10) | Krzywa ma rosnąć także w mrozie. W v3 była płaska poniżej −10 °C, co przy −15 °C dawało klimakonwektorom ok. 87 %, a przy −20 °C ok. 77 % potrzebnej mocy (podłogówce 98 % i 87 %) – wymagałoby to ręcznego przesunięcia, czyli kłóci się z celem „stała temperatura" [W] |
| [x] | Krzywa | FSV 2021 – WL1 podłogówka, woda przy punkcie zimnym (−20 °C i poniżej) | `0x4256` | 40 | **36** (v3.1; v3: 33 przy −10 °C) | Ta sama prosta co w v3: 32,9 °C przy −10 °C, 29,7 °C przy 0 °C. Podłogówka potrzebuje ok. 29–30 °C przy 0 °C; fabryczne 40 °C jest za ciepłe |
| [x] | Krzywa | FSV 2031 – WL2 klimakonwektory, woda przy punkcie zimnym (−20 °C i poniżej) | `0x4258` | 50 | **41** (v3.1; v3: 37 przy −10 °C) | Zasilanie pompy. Ta sama prosta co w v3: 37 °C przy −10 °C, 33 °C przy 0 °C (tyle działało); model daje 40 °C przy −20 °C |
| [x] | Krzywa | FSV 2032 – WL2 klimakonwektory, woda przy +15 °C | `0x4259` | 35 | **27** | Krzywa ma przy +5 °C dać ok. 31 °C (słońce przy +5 °C było za ciepłe przy 33 °C) |
| [x] | Krzywa | FSV 4041 – zawór mieszający | `0x40C0` | 1 | **2** | Podłogówka ma iść wg własnej krzywej WL1, a nie wg stałej różnicy od zasilania (M s. 40). Zawór był już sterowany przez pompę (tryb 1), więc parametry siłownika FSV 4044–4046 są dobrane; zmienia się tylko to, do jakiej temperatury zawór dąży |
| [x] | Krzywa | Heating Curve Shift | `0x4248` | −4 | **0** → obecnie **−2,5** (właściciel, 09.12.2026 00:36; wcześniej −1,5) | −4 było łatą na fabryczną krzywą; nowa krzywa jest już wycelowana. **Po wdrożeniu okazała się o ok. 2,5 K za ciepła:** przy −2,5 temperatura jest wg właściciela idealna [U], przesunięcie działa na WL2 i WL1 (sekcja 10, wpis 14.12.2026). Utrwalenie w FSV: propozycja nr 5 w raporcie z 14.12 [W] |
| [x] | Krzywa | FSV 4013 – temp. zewn. wyłączająca grzanie | `0x426E` | 35 | **18** | W trybie Auto grzanie samo się zatrzymuje powyżej 18 °C (M s. 39, 53). Mniej pracy w pogodę, w której dom nie potrzebuje ciepła, to mniej krótkich cykli sprężarki; do obniżenia na 16, jeśli sprężarka taktuje przy 14–18 °C (sekcja 6.2) |
| [x] | Limity | FSV 1031 – woda grzewcza maks. | `0x424E` | 65 | **45** | Górny limit **nastawy** wody grzewczej (M s. 24–25); nie przycina krzywej (szczyt 41 °C plus ewentualne przesunięcie). To nie jest zabezpieczenie podłogówki: chroni ją zawór mieszający. Ładowania CWU limit nie dotyczy (log 08.10.2026: przy FSV 1031 = 37 cel wylotu w czasie CWU wynosił 70 °C, [`catalog/dhw.md`](catalog/dhw.md)) |
| [x] | CWU | Hot Water Target Temperature | `0x4235` | 45 | **50** → obecnie **49,5** (właściciel, 11.12.2026 08:34) | Przy celu nie wyższym niż FSV 3021 pompa kończy przy celu i startuje przy celu − FSV 3023 (5 K), czyli okno 45–50 °C (M s. 32, 34). Koszt wymagania 45–50 °C: rząd 10–15 % więcej energii na CWU niż przy celu 45 °C [W] |
| [x] | CWU | FSV 1051 – CWU maks. nastawa | `0x4252` | 58 | **55** | Tylko górny limit nastawy CWU (M s. 24–25). Przy celu 50 °C nie wpływa na czas pracy ani koszt; zmiana porządkowa (blokuje przypadkowe ustawienie celu powyżej 55 °C) **Stan 14.12.2026:** w eksporcie 07–14.12 wartość **58**, nie 55 [U] |
| [x] | CWU | FSV 3021 – CWU maks. samą pompą | `0x4260` | 58 | **55** | Przy celu 50 °C bez wpływu na codzienną pracę (M s. 34). Liczy się przy dezynfekcji: do tej temperatury grzeje sprężarka, wyżej grzałka. 55 zamiast 58 °C to niższe ciśnienie skraplania (łagodniej dla sprężarki) za ok. 0,5 kWh grzałki więcej na cykl [W]. Wartość domyślna zależy od jednostki (55/63/70, M s. 30) **Stan 14.12.2026:** w eksporcie 07–14.12 wartość **58**, nie 55 [U]. Zasobnik nie ma grzałki, więc to górna granica jego temperatury (raport z 14.12, sekcja 5.4) |
| [x] | CWU | FSV 3025 – maks. czas CWU przy jednoczesnym ogrzewaniu | `0x4264` | 60 | **90** | Ma być większe niż FSV 3032 (M s. 33) |
| [x] | CWU | FSV 3032 – opóźnienie grzałki booster | `0x4266` | 20 | **60** | Pompa ma godzinę, zanim dołączy grzałka (COP 1). Dogrzanie zasobnika o 5 K to ok. 1,7 kWh ciepła, czyli ok. 25–35 min pracy pompy [W], więc poza dezynfekcją grzałka nie powinna się włączać (kontrola: sekcja 6.1) **Stan 14.12.2026:** zasobnik nie ma grzałki [U]; po FSV 3031 = 0 ta nastawa traci znaczenie |
| [x] | CWU | FSV 3041 – dezynfekcja | `0x4099` | 0 | **1** (wybrano 70 °C / 10 min) | Cyrkulacja i 45–50 °C sprzyjają legionelli. Koszt przy domyślnych 70 °C / 10 min (piątek 23:00): grzałka ok. 5–7 kWh na tydzień, ok. 270–360 kWh rocznie [W]. Tańszy wariant na przyszłość: FSV 3044 = 60 °C i FSV 3045 = 60 min, ok. 2–3,5 kWh na tydzień [W] (takie parametry Samsung stosuje przy dezynfekcji samą pompą R290, M s. 35). Po zmianie FSV 3041–3046 **reset zasilania** jednostki (M s. 24). Wymaga zaworu mieszającego na wyjściu CWU (oparzenia) **Stan 14.12.2026:** zasobnik nie ma grzałki [U], a bez niej dezynfekcja nie działa (M s. 37; wyjątek: jednostki R290 przy FSV 3031 = 0, M s. 35). Pierwsza próba 11/12.12: E919, 8 h bez dogrzewania CWU. Propozycja: FSV 3031 = 0 i FSV 3041 = 0, ewentualnie ładowanie do 58 °C samą pompą raz w tygodniu (raport z 14.12, sekcja 8, pkt 1) [W] |
| [x] | Chłodzenie | FSV 1011 – woda chłodząca maks. | `0x424A` | 25 | **18** | Górny limit nastawy wody w chłodzeniu (M s. 24–25). Wentylator Vido w chłodzeniu rusza tylko poniżej 20 °C (V), więc limit 18 °C nie pozwala ustawić wody, przy której klimakonwektory nie ruszą |
| [x] | Chłodzenie | FSV 1012 – woda chłodząca min. | `0x424B` | 16 | **12** | Dolny limit nastawy: pozwala ustawić chłodniejszą wodę, sam niczego nie zmienia. Zaczynaj od nastawy 17–18 °C (sekcja 7). Bez paroszczelnej izolacji rur zostaw 16 |
| [x] | Chłodzenie | FSV 2072 – WL2 chłodzenie, woda przy 40 °C | `0x425F` | 5 | **12** | Wg instrukcji w trybie Cool obowiązuje stała nastawa wody, a nie krzywa (M s. 8), więc zmiana najpewniej nie ma skutku. Zabezpiecza przed 5 °C, gdyby krzywa chłodzenia jednak zadziałała [W] |

**Powrót do wersji v3** (gdyby przedłużenie krzywej na mróz się nie sprawdziło): FSV 2011 = −10, FSV 2021 = 33, FSV 2031 = 37. W zakresie −10…+15 °C obie wersje dają to samo (różnica do 0,15 K na podłogówce); różnią się tylko poniżej −10 °C.

**Świadomie bez zmian:** FSV 2012 = 15, 2022 = 25 (to zarazem minimum z FSV 1032), 1032 = 25 (niżej nie schodzić, bo tyle wynosi koniec krzywej podłogówki), 2041 i 2081 (ignorowane przy dwóch strefach), 2051–2062 i 2071 (fabryczne wystarczają), 3022 = 0 (przy celu nie wyższym niż FSV 3021 bez znaczenia, M s. 34), 3023 = 5 (najmniejsza dozwolona; większa dałaby rzadsze starty na CWU, ale zasobnik poniżej 45 °C), 3026 = 3 h, tryb CWU Standard (tryb Economic obniża cel o FSV 5021, domyślnie 5 K, M s. 42, więc okno spadłoby do 40–45 °C; grzałkę trzyma z dala opóźnienie FSV 3032), FSV 1061 = 0 (histereza wody grzewczej; zmieniać dopiero przy taktowaniu, sekcja 6.2), FSV 4042–4046 (parametry zaworu mieszającego muszą pasować do siłownika), 4061 = 1, 4062/4063.

**Po wdrożeniu (do zrobienia):**

1. **Reset zasilania jednostki**, jeśli nie był zrobiony po zmianie FSV 3041: bez niego dezynfekcja może się nie uaktywnić (M s. 24).
2. Odczytaj i zapisz FSV 4044–4046 (sekcja 10). Potwierdzone: FSV 4041 było 1, jest 2; FSV 4042 = 5 (przy FSV 4041 = 2 nieużywane, potrzebne tylko do cofnięcia).
3. Sprawdź krzywą na żywo. Dla temperatury zewnętrznej T między −20 a +15 °C: `Water law target flow temperature` ≈ 33 − 0,4·T, a `Mixing valve temperature` w czasie grzania dąży do 29,7 − 0,31·T (sekcja 6.1).
4. Przygotuj pomiary celów z sekcji 6.1: czujniki temperatury w pomieszczeniach (od 07.12.2026 `climate_02…06` i `Temperature/Humidity Sensor 7B1F`, a także `sensor.comfoairq_inside_temperature` z rekuperatora; opis i plan: [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md)), licznik startów sprężarki, czas pracy grzałki.
5. Przez 2–3 doby nic więcej nie zmieniaj; potem dopisz obserwacje w sekcji 10 i dostrajaj według sekcji 6.2.
6. Pierwsza dezynfekcja: najbliższy piątek, 11.12.2026, 23:00. Sprawdź, czy `Warm water` doszło do 70 °C i czy nie ma błędu E919.
7. Przed latem: nastawa wody strefy 2 w trybie Cool (17–18 °C, sekcja 7).

### 5.1 Krzywe wynikowe [°C]

| Temp. zewn. | −20 i poniżej | −15 | −10 | −5 | 0 | +5 | +10 | +15 i powyżej |
|---|---|---|---|---|---|---|---|---|
| **Zasilanie, WL2 (v3.1)** – `0x427F` | **41** | **39** | **37** | **35** | **33** | **31** | **29** | **27** |
| **Podłogówka, WL1 (v3.1)** – `0x428C` | **36** | **34,4** | **32,9** | **31,3** | **29,7** | **28,1** | **26,6** | **25** |
| Wersja v3 (płaska poniżej −10 °C): WL2 / WL1 | 37 / 33 | 37 / 33 | 37 / 33 | 35 / 31,4 | 33 / 29,8 | 31 / 28,2 | 29 / 26,6 | 27 / 25 |
| Przed wdrożeniem: fabryczna WL2 z przesunięciem −4 | 46 | 46 | 46 | 43 | 40 | 37 | 34 | 31 |
| Dawna krzywa (do 10.11; sprawdzona tylko w 0…+12 °C) | – | – | – | – | ok. 33 | 33 | 33 | – |
| Potrzeba wg modelu: klimakonwektory | 40,0 | 38,5 | 36,9 | 35,4 | 33,7 | 32,0 | 30,2 | 28,2 |
| Potrzeba wg modelu: podłogówka (drewno) | 34,4 | 33,1 | 31,9 | 30,7 | 29,4 | 28,2 | 27,0 | 25,7 |

**Mróz poniżej −10 °C (zmiana v3.1).** W v3 krzywa była płaska poniżej −10 °C (punkt #2011 = −10) i przy −20 °C leżała 1–3 K poniżej szacunku modelu; brak miał być korygowany ręcznym przesunięciem +1…+2. Weryfikacja uznała to za sprzeczne z celem „stała temperatura": przy −15 °C klimakonwektory dostawałyby ok. 87 % potrzebnej mocy, przy −20 °C ok. 77 %, a podłogówka 98 % i 87 % [W, model z sekcji 4]. W v3.1 punkt zimny jest przesunięty na −20 °C tak, żeby **proste zostały te same** (WL2 identyczna, WL1 różni się o najwyżej 0,15 K), więc w skalibrowanym zakresie nic się nie zmienia, a w mrozie krzywa dalej rośnie. Koszt: żaden powyżej −10 °C; poniżej woda jest cieplejsza tylko wtedy, gdy dom rzeczywiście potrzebuje więcej ciepła. Ryzyko: zakres poniżej 0 °C nadal nie ma pomiarów, a WL1 przy −20 °C leży ok. 1,6 K powyżej modelu dla drewna, więc w pierwsze mrozy sprawdź parter (sekcja 6.2).

**Próg wentylatora Vido.** Zasilanie 27–41 °C zbliża się w łagodną pogodę do progu 30 °C. Zasilanie osiąga 30 °C przy temp. zewn. ok. +7,5 °C, a 31,5 °C (30 °C plus ok. 1,5 K strat na rurach) przy ok. +4 °C. Powyżej tych temperatur klimakonwektory mogą nie ruszać, a poddasze ogrzeje się od parteru. Dawna krzywa (33 °C) miała ten sam efekt i działała dobrze, więc plan zakłada, że to akceptowalne (sekcja 6: jak to skorygować).

## 6. Weryfikacja i dostrajanie

### 6.1 Co sprawdzić po wdrożeniu (encje w HA)

**Czy nastawy działają:**

| Encja | Oczekiwana wartość |
|---|---|
| `Water law target flow temperature` (`0x427F`) | 41 °C przy −20 °C, 37 °C przy −10 °C, 33 °C przy 0 °C, 31 °C przy +5 °C, 27 °C przy +15 °C |
| `Mixing valve temperature` (`0x428C`) | ok. 30 °C przy 0 °C (podłogówka); jeśli podłogówka zimna, a wartość niższa, FSV 4041 nie jest na 2 albo siłownik ma inne parametry |
| `Flow temperature` (`0x4238`) | w trakcie grzania zbliża się do `0x427F` |
| `Water Outlet Zone 1` / `Zone 2` (`0x42D8`, `0x42D9`) | strefa 1 niższa od strefy 2 |
| `Heating Curve Shift` (`0x4248`) | 0 |

**Czy spełnione są trzy cele** (dopisane przy weryfikacji 05.12.2026; bez tych pomiarów plan można wdrożyć, ale nie da się go ocenić):

| Cel | Co mierzyć | Czym | Oczekiwane |
|---|---|---|---|
| Stała temperatura | temperatura powietrza na parterze i na poddaszu | osobne czujniki pokojowe w HA (od 07.12.2026 `climate_02…06` i `Temperature/Humidity Sensor 7B1F`, [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md)); pompa ich nie ma (`Zone 1 room temperature` pokazuje stałe 20,0 °C, a `Zone 2 room temperature` temperaturę wody, [`catalog/zones.md`](catalog/zones.md)) | 22 °C ± 0,5 K; brak zależności od temperatury zewnętrznej |
| Koszt | zużycie energii na dobę i COP dobowy | `Outdoor Cumulative Energy` (`0x8414`), `Heat pump produced energy (total)` (`0x4427`); COP liczony w HA | przy tej samej temperaturze zewnętrznej mniej niż przed zmianą. Szacunek: zasilanie niższe o ok. 7 K to rząd 13–19 % mniej energii na ogrzewanie (2–3 % na 1 K) [W]. Punkt odniesienia: COP od instalacji ok. 2,83 (08.10.2026, [`catalog/energy-diagnostics.md`](catalog/energy-diagnostics.md)) |
| Koszt | czas pracy grzałek | `Booster Heater` (`0x4087`), `Backup Heater` (`0x406C`) | grzałka booster: zero poza oknem dezynfekcji; 03–04.12.2026 pracowała ok. 11,5 h, czyli 23–35 kWh przy grzałce 2–3 kW [W, moc grzałki nieznana]. **Stan 14.12.2026:** grzałki nie ma [U]; „On” w `0x4087` oznacza tylko, że sterownik dolicza ok. 3 kW do liczników |
| Żywotność | liczba startów sprężarki na dobę i długość cyklu | `Compressor Running` (`0x8010`) i czujnik `history_stats` w HA (niżej) | brak taktowania: cykl grzania co najmniej 10–15 min, nie więcej niż ok. 3 starty na godzinę [W: reguła ogólna dla sprężarek, nie dane Samsunga]. Zapisz stan sprzed zmiany, żeby było z czym porównać |
| Żywotność | błędy | `error_code` (`0x8235`) | 0; w chłodzeniu szczególnie 911 (niski przepływ) |

Liczniki w Home Assistant (plik `configuration.yaml` w HA, nie w ESPHome; `entity_id` dopasuj do swoich encji):

```yaml
sensor:
  - platform: history_stats
    name: "Starty sprężarki dziś"
    entity_id: binary_sensor.TWOJE_URZADZENIE_compressor_running
    state: "on"
    type: count
    start: "{{ today_at() }}"
    end: "{{ now() }}"
  - platform: history_stats
    name: "Grzałka CWU dziś"
    entity_id: binary_sensor.TWOJE_URZADZENIE_booster_heater
    state: "on"
    type: time
    start: "{{ today_at() }}"
    end: "{{ now() }}"
```

### 6.2 Objaw → działanie

Zmieniaj **jedną rzecz naraz**, obserwuj co najmniej 2 doby przy podobnej temperaturze zewnętrznej i wpisz wynik do sekcji 10. Przesunięcie (`0x4248`) służy do szybkiej korekty ±1 K; gdy się sprawdzi, utrwal je w punktach krzywej.

| Objaw | Działanie |
|---|---|
| Parter za zimny w mrozie (poniżej −5 °C), w łagodną pogodę dobrze | FSV 2021 +1…+2 |
| Parter za ciepły w mrozie (poniżej −10 °C), w łagodną pogodę dobrze | FSV 2021 −1…−2 (WL1 przy −20 °C leży ok. 1,6 K nad szacunkiem modelu) |
| Parter za ciepły lub za zimny przy +5…+12 °C | FSV 2022 ±1 (minimum 25; niżej obniż też FSV 1032) |
| Za ciepło wszędzie | przesunięcie −1, potem utrwal: FSV 2021, 2022, 2031, 2032 po −1 |
| Poddasze za zimne w mrozie (poniżej −5 °C) | najpierw wyższy bieg wentylatora klimakonwektora, potem FSV 2031 +2 |
| Poddasze za zimne przy +5…+10 °C, wentylator stoi, na panelu miga symbol grzania | FSV 2032 +3 (do 30) |
| Poddasze za ciepłe | najpierw sprawdź panel klimakonwektora i przełącznik DIP B (minimalny bieg po osiągnięciu zadanej, V s. 25); dopiero potem FSV 2031/2032 −1 [W] |
| Słońce, goście, gotowanie: chwilowo za ciepło mimo dobrej krzywej | nie jest to sprawa krzywej; powolna korekta przesunięcia temperaturą pokojową (sekcja 6.3) |
| Mróz poniżej −15 °C, poddasze chłodne mimo krzywej v3.1 | doraźnie przesunięcie +1…+2; po mrozie utrwal w FSV 2031 |
| Sprężarka taktuje (krótkie cykle, wiele startów) przy +8…+18 °C | po kolei: FSV 4013 z 18 na 16; potem FSV 1061 (histereza wody grzewczej, 0…7 K, tylko na sterowniku, M s. 24–25) z 0 na 2–3. Rzadsze starty kosztem większych wahań temperatury wody, których podłogówka nie odczuje [W] |
| Grzałka booster pracuje poza dezynfekcją | sprawdź, czy ładowanie CWU trwa ponad 60 min; FSV 3032 = 90 i FSV 3025 = 95 (maksimum) albo tryb CWU Economic z FSV 5021 = 0 (sama pompa, bez obniżki celu; M s. 33, 42) |

### 6.3 Korekta przesunięcia temperaturą pokojową (propozycja, niewdrożona) [W]

> **07.12.2026:** czujniki są (sześć pokojowych i odczyt z rekuperatora; w v3.1 tylko pomiar), a posłużą przede wszystkim do weryfikacji nastaw v3.1 i ich korekty w v3.2 lub v4 ([`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcje 3 i 6). Automatyka z tej sekcji jest tylko opcją: nie zatwierdzona, a jej wejście (które pomieszczenia, jak uwzględnić kierunek przepływu powietrza) opisuje sekcja 2 tamtej notatki. Reguła poniżej jest punktem wyjścia, nie zatwierdzoną nastawą.

Krzywa pogodowa nie widzi słońca, wiatru, gości ani błędów własnej kalibracji, a parter nie ma żadnej regulacji pokojowej. Stałą temperaturę bez ręcznych poprawek da dopiero powolne sprzężenie zwrotne od temperatury w domu. Zamiast termostatu włącz/wyłącz (gorszy dla COP i żywotności, sekcja 2.2) proponowana jest automatyzacja w HA, która lekko przesuwa krzywę:

- **Wejście:** czujnik temperatury w reprezentatywnym pomieszczeniu parteru (średnia z 6 h).
- **Reguła:** co 6 h: średnia powyżej 22,5 °C → `Heating Curve Shift` −0,5; poniżej 21,5 °C → +0,5; w przedziale 21,5–22,5 °C bez zmian.
- **Ograniczenia:** przesunięcie tylko w zakresie −2…+2; nie częściej niż co 6 h (podłogówka reaguje godzinami, szybsza korekta rozkołysze temperaturę).
- **Utrwalanie:** jeśli przesunięcie przez tydzień stoi po jednej stronie (np. stale −1), przenieś je do punktów krzywej (sekcja 6.2) i wyzeruj.
- **Koszt i żywotność:** obniża zasilanie, gdy dom ma zyski (taniej); zmiany są małe i rzadkie, więc nie zwiększają liczby startów sprężarki. `Heating Curve Shift` to nastawa użytkownika, a nie FSV; kilka zapisów na dobę odpowiada zwykłemu używaniu sterownika (trwałość pamięci jednostki nie jest udokumentowana).

## 7. Chłodzenie i przełączanie lato/zima

**Grzanie wyłącza się samo.** W trybie Auto ogrzewanie zatrzymuje się, gdy temperatura zewnętrzna przekroczy FSV 4013 (M s. 39, 53). Plan: 18 °C zamiast fabrycznych 35 °C.

**Nie odłączaj zasilania pompy na lato.** Instrukcja ostrzega (M s. 54), że w czasie dłuższego postoju zasilanie musi zostać włączone: jednostka okresowo porusza silnikami, żeby się nie zablokowały. FSV 4013 zatrzymuje grzanie bez odłączania zasilania.

**Chłodzenie nie włącza się samo.** Tryb Auto dotyczy ogrzewania, a Cool trzeba wybrać (M s. 6). Do tego służy encja `Operation mode` (`0x4001`, już w YAML). Propozycja automatyzacji w HA (progi do oceny właściciela, niewdrożona) [W]:

- **Do Cool:** temperatura poddasza powyżej 25,5 °C przez 30 min i `Outdoor temperature` powyżej 18 °C. Jednocześnie wyłącz `Zone 1 heating On/Off control` (podłogówki nie wolno chłodzić poniżej 16 °C, M s. 27).
- **Z powrotem do Auto:** średnia dobowa temperatura zewnętrzna poniżej 15 °C przez dwa dni z rzędu. Włącz strefę 1.
- **Histereza:** nie zmieniaj trybu częściej niż raz na dobę.
- **Czujnik:** potrzebny czujnik temperatury poddasza w HA (od 07.12.2026 są `climate_05` i `climate_06`; zob. [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcja 6). `Zone 2 room temperature` (`0x42D4`) pokazuje w tej instalacji temperaturę wody, nie pokoju ([`catalog/zones.md`](catalog/zones.md)).

**Jaka woda w trybie Cool (poprawka z weryfikacji 05.12.2026).** Według instrukcji (M s. 8) przy odniesieniu „Water Outlet" krzywa (Water Law) działa w trybie Auto, a w trybach Cool i Heat obowiązuje **stała nastawa wody**. W trybie Cool temperaturę zasilania wyznacza więc `Zone 2 Water Outlet Target Temperature` (`0x42D7`) w granicach FSV 1012…1011, a nie krzywa chłodzenia FSV 2051–2072. Instrukcja nie mówi, kiedy krzywa chłodzenia jest używana (tryb Auto opisuje jako tryb ogrzewania, M s. 6). Poprzednia wersja tej sekcji zakładała, że FSV 2072 = 12 da 15 °C wody przy 35 °C na zewnątrz; instrukcja tego nie potwierdza. Do sprawdzenia latem: w trybie Cool porównaj `Requested flow temperature` (`0x4202`) z nastawą `0x42D7` [W].

**Nastawy chłodzenia.** FSV 1011 = 18 °C (górny limit nastawy: wentylator Vido rusza poniżej 20 °C), FSV 1012 = 12 °C (dolny limit). Nastawę wody strefy 2 w trybie Cool zacznij od **17–18 °C** i obniżaj po 1 K tylko wtedy, gdy poddasze nie schodzi do oczekiwanej temperatury: cieplejsza woda to wyższa sprawność chłodzenia i mniej skroplin [W]. Karta produktu podaje moc chłodniczą klimakonwektorów do ok. 1,4 kW przy wodzie 17/19 °C; 22 °C w upały może się więc nie udać, realne jest 24–25 °C [W]. **Brak danych z lata**, wynik wymaga potwierdzenia.

**Chłodzenie a żywotność pompy** (dopisane przy weryfikacji) [W]:

- Przy wyłączonej strefie 1 cały przepływ idzie przez klimakonwektory. Instrukcja uprzedza (M s. 29), że w chłodzeniu poniżej 16 °C zawór podłogówki może się zamknąć, a przy zbyt małym przepływie przez klimakonwektory wystąpi błąd E911. Po pierwszym przełączeniu na Cool sprawdź `Flow` (`0x42E9`) i `error_code`.
- Obieg samych klimakonwektorów ma małą pojemność wodną (1,46 l na sztukę, V) i małą moc chłodniczą, więc sprężarka może pracować krótkimi cyklami. Licz starty (sekcja 6.1). Jeśli taktuje: zwiększ FSV 1062 (histereza wody w chłodzeniu, 1…7 K, tylko na sterowniku, M s. 24–25); trwałym rozwiązaniem jest większa pojemność obiegu (zbiornik buforowy, decyzja instalatora).
- Woda 12–18 °C skrapla wilgoć na nieizolowanych rurach i w klimakonwektorach: potrzebna izolacja paroszczelna i drożny odpływ skroplin.

## 8. Sterowanie FSV przez NASA

Komponent ma definicje tych FSV i są one już w rejestrze na `main` (sprawdzone 05.12.2026: brak różnicy w `components/` między gałęzią a `origin/main`), więc wystarczą wpisy w `samsung_hvac.yaml`. **Stan: dodane do YAML 14.12.2026** razem z pozostałymi FSV z rejestru komponentu (nazwy encji i opisy: [`catalog/fsv.md`](catalog/fsv.md)). Odczyt pojawi się w HA po wgraniu firmware; zapis nadal nietestowany (uwagi niżej).

| FSV | Komunikat | Typ | Zakres w komponencie [K] | Co |
|---|---|---|---|---|
| 2011 / 2012 | `0x4254` / `0x4255` | number | −20…5 / 10…20 | temp. zewn. punktów krzywej grzania |
| 2021 / 2022 | `0x4256` / `0x4257` | number | 17…65 | WL1 (podłogówka) |
| 2031 / 2032 | `0x4258` / `0x4259` | number | 17…65 | WL2 (klimakonwektory) |
| 2041 / 2081 | `0x4093` / `0x4094` | select | WL1, WL2 | typ krzywej grzania / chłodzenia |
| 2051 / 2052 | `0x425A` / `0x425B` | number | 25…35 / 35…45 | temp. zewn. punktów krzywej chłodzenia |
| 2061 / 2062 | `0x425C` / `0x425D` | number | 5…25 | WL1 chłodzenie |
| 2071 / 2072 | `0x425E` / `0x425F` | number | 5…25 | WL2 chłodzenie |
| 4013 | `0x426E` | number | 10…45 | temp. zewn. wyłączająca grzanie |
| 4041 | `0x40C0` | select | 0, 1, 2 | zawór mieszający |
| 4042 / 4043 | `0x4286` / `0x4287` | number | 5…15 | docelowe ΔT zaworu (grzanie / chłodzenie) |
| 4044, 4045, 4046 | `0x40C1`, `0x4288`, `0x4289` | number | 1…5, 1…30 min, 60…240 s co 30 (M: 6…24 „×10”) | współczynnik, interwał, czas przebiegu zaworu |

Przykład wpisu (format jak istniejące FSV w `number:`):

```yaml
  - platform: samsung_nasa
    message: 0x4256
    nasa_device_id: nasa_device_1
    name: "FSV 2021 WL1 heating water at cold point"
```

**Uwagi:**

- **Największy zysk to odczyt:** po dodaniu encji HA zapisze historię punktów krzywej (dziś jej nie ma w żadnym eksporcie, więc krzywą wnioskowano z danych), a FSV 4041 pokaże, co ustawiono.
- **Zapis nie nadaje się do częstych zmian.** FSV są trwałe w pamięci jednostki, jak ustawienie ze sterownika. Do bieżącego dostrajania służy `Heating Curve Shift`.
- **Czego nie da się przez NASA:** FSV 4062/4063, 4054, histerezy 1061–1064 i FSV 6022 nie mają znanych komunikatów; ustawia się je tylko na sterowniku ([`catalog/unused.md`](catalog/unused.md), sekcja C).
- **Zapis nie był testowany na tej jednostce.** Odczyt FSV działa (są w eksporcie). Zapis sprawdź na jednej wartości z odczytem zwrotnym.
- **Wymóg repozytorium** ([`AGENTS.md`](AGENTS.md)): dodanie encji = przeniesienie wierszy z `unused.md` do plików tematycznych, `python3 tools/check_catalog.py` i wpis w commicie.

## 9. Niepewności i rzeczy do potwierdzenia

| # | Co | Dlaczego ważne | Jak potwierdzić |
|---|---|---|---|
| 1 | Wartości FSV 4044–4046 i to, czy zawór mieszający dochodzi do celu | FSV 4041 (1 → 2) i FSV 4042 (5) są znane. Przed wdrożeniem podłogówka była ok. 5 K poniżej celu zaworu (sekcja 3.3, punkt 5), więc trzeba sprawdzić, czy zawór nadąża; FSV 4044–4046 decydują o szybkości regulacji | Po wdrożeniu `Mixing valve temperature` w czasie grzania powinna dochodzić do 29,7 − 0,31·T; jeśli stale jest niżej, odczytaj FSV 4044–4046 i sprawdź zawór. **Stan 14.12.2026:** zawór dochodzi do celu. `0x428C` różni się od WL1 + przesunięcie średnio o +0,2 K przy przesunięciu −2,5 i o −0,1 K przy −1,5 [U]. FSV 4044–4046 nadal nieodczytane, ale nie ma powodu ich zmieniać. Od 14.12.2026 są encjami w YAML (`FSV 4044 Mixing valve control factor` … `FSV 4046 Mixing valve running time`), więc odczyt będzie w HA po wgraniu firmware |
| 2 | **Gdzie** jest za ciepło (parter / poddasze) i przy jakiej temp. zewn. | Rozstrzyga, który koniec krzywej poprawiać | Obserwacja po wdrożeniu, sekcja 6.2; od 07.12.2026 z czujników pokojowych ([`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcje 3 i 5) |
| 3 | Podział mocy 55,5 % / 44,5 % | Wpływa na wymagania poddasza | Rozstaw rur i powierzchnie z projektu |
| 4 | Rodzaj posadzki i rozstaw rur podłogówki | Zmienia potrzebną temperaturę parteru o 2–3 K | Projekt instalacji |
| 5 | Liczba klimakonwektorów i moc VS 13 przy niskich temperaturach | Margines w mrozie; model liczy poddasze jak jedno urządzenie 2,4 kW (szacunek) | Policz urządzenia; katalog techniczny Purmo 07/2022 (nie był dostępny, przy weryfikacji 05.12.2026 strony Purmo były zablokowane w środowisku sesji) |
| 6 | Czy FSV 1031/1032 przycinają także wynik krzywej | Instrukcja nie mówi | Porównanie `0x427F` z krzywą po zmianie |
| 7 | Mapowanie WL1/WL2 przy 2 strefach | Dane (sekcja 3.3) i rysunek przy zaworze mieszającym (M s. 40: zasilanie = „FCU WL") są zgodne; instrukcja nie mówi tego wprost dla FSV 4041 = 0, ale ta instalacja miała FSV 4041 = 1, a teraz ma 2 – oba przypadki są na rysunku | Porównanie `0x427F` i `0x428C` po wdrożeniu |
| 8 | Czy zapis FSV przez NASA działa na tej jednostce | Warunek sekcji 8 | Zapis jednej wartości z odczytem zwrotnym |
| 9 | Zakres poniżej 0 °C | Dawna krzywa nie była sprawdzona w mrozie | Pierwsze dni mrozu po wdrożeniu. **Stan 14.12.2026:** krzywa rośnie zgodnie z planem do −11 °C (noc 14.12: zadana 34,9 °C) [U]. Skutku w pokojach nie zmierzono, bo czujniki były w pojemniku. Działanie krzywej w pokojach zmierzono tylko przy −3,5…+5,8 °C |
| 10 | Chłodzenie: czy w trybie Cool obowiązuje stała nastawa wody (M s. 8), czy krzywa FSV 2051–2072; czy sprężarka nie taktuje na samych klimakonwektorach | Brak danych z lata; od tego zależy sens FSV 2072 i ryzyko krótkich cykli | Lato 2027: `0x4202` wobec `0x42D7`, liczba startów, `Flow` |
| 11 | Grzałka zasobnika pracowała ok. 11,5 h (03–04.12) | Największy pojedynczy podejrzany o zbędny koszt: 23–35 kWh w dwie doby przy grzałce 2–3 kW. Prawdopodobna przyczyna: opóźnienie FSV 3032 = 20 min krótsze niż zwykłe ładowanie zasobnika [W] | Czas pracy `Booster Heater` po zmianie FSV 3032 na 60 (sekcja 6.1); moc grzałki z tabliczki lub FSV 3083. **Stan 14.12.2026:** w czasie dezynfekcji 11/12.12 grzałka była „On” przez 8 h, a zasobnik stygł (49,5 → 46,0 °C), na koniec błąd E919. Liczniki `0x8413` i `0x4426` dopisują wtedy ok. 3 kW, których nie widać w mocy z przepływu [U]. **Rozstrzygnięte 14.12.2026:** w zasobniku nie ma grzałki [U]. Sterownik „włącza” ją, bo FSV 3031 = 1, i dolicza jej moc do liczników. 11,5 h z 03–04.12 to ten sam objaw, a nie koszt [W]. Propozycja: FSV 3031 = 0 (raport z 14.12, sekcja 8, pkt 1) |
| 12 | Czy `Heating Curve Shift` przesuwa obie krzywe (WL1 i WL2) | Zakłada to sekcja 6.2 i 6.3 | Zmień przesunięcie o 1 K i porównaj `0x427F` oraz `0x428C`. **Rozstrzygnięte 14.12.2026:** tak. `0x427F` = 33,04 − 0,400·T + 1,00·przesunięcie (błąd 0,01 K), a zawór mieszający trzyma WL1 + przesunięcie z dokładnością ok. 0,2 K (dane 07–13.12, przesunięcie −1,5 i −2,5) [U] |
| 13 | Histereza progu FSV 4013 | Przy 17–19 °C grzanie może się przełączać | Obserwacja `Heating Status` wiosną |
| 14 | Czy sterownik tej jednostki ma FSV 1061–1064 i 6022 | Narzędzia przeciw taktowaniu (sekcja 6.2, 7) | Menu serwisowe sterownika |
| 15 | Minimalna moc sprężarki | Od niej zależy, od jakiej temperatury zewnętrznej pompa musi taktować. Z logu 08.10.2026: 16 Hz przy rozruchu i ok. 4 kW przy 55 Hz, czyli rząd 1,2 kW [W], tyle co potrzeba domu przy ok. +9 °C | `Compressor current frequency` (`0x8238`) i `0x4426` w łagodną pogodę. **Stan 14.12.2026:** przy −3…+5 °C sprężarka pracuje ok. 21 h na dobę w cyklach ok. 21 min pracy i 3,3 min postoju, 55–59 startów na dobę. Postoje zaczynają się, gdy pompa obiegowa zjedzie do 30–44 % PWM; podejrzewany mechanizm to FSV 4052 = 5 K przy rzeczywistej różnicy 1,3–2,5 K [U/W]. Test: FSV 4054 (raport z 14.12, propozycja nr 4) |
| 16 | Dane klimakonwektorów oznaczone V (progi 30/20 °C, DIP B, 1,46 l) | Instrukcji Purmo nie ma w repozytorium, więc weryfikacja 05.12.2026 ich nie sprawdziła | Plik właściciela |
| 17 | Wiarygodność czujników pokojowych (`climate_02…06`, `7B1F`) i znaczenie `sensor.comfoairq_inside_temperature`: offsety, położenie względem strumienia nawiewu i klimakonwektorów, wpływ kierunku przepływu powietrza (projekt wentylacji, sekcja 2 notatki) na odczyty | Regulacja na błędnym pomiarze byłaby gorsza niż brak regulacji | Noc, wyrównany dom; testy z sekcji 4.2 [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md). **Stan 14.12.2026:** offsety z testu w pojemniku −0,23…+0,17 K, stabilne. `inside` ma zmienny offset +0,4…+1,1 K i nadaje się tylko do kontroli krzyżowej ([`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcja 1.2) |
| 18 | Próg 30 °C wentylatora klimakonwektorów a poddasze | Przy przesunięciu −2,5 zasilanie spada poniżej 30 °C już od ok. +1 °C na zewnątrz. Poddasze ma wtedy 20–21 °C zamiast ok. 22 °C (dane 07–13.12: przy wodzie strefy 2 ≤ 29,5 °C średnio 20,4 °C, przy > 31 °C 22,0 °C) [U] | Decyzja właściciela, czy to akceptowalne; jeśli nie, FSV 2032 27 → 31 (raport z 14.12, propozycja nr 2) |
| 19 | Sprawność sprężarki: tłoczenie bliskie temperaturze skraplania | COP ogrzewania w stanie ustalonym 2,36 przy wodzie ok. 30 °C, czyli tyle co przy CWU 45–55 °C. Tłoczenie `0x820A` przez 99 % stabilnej pracy ponad 15 K poniżej celu `0x8223` (mediana 32,4 przy celu ok. 66 °C) i tylko 0,2–0,5 K powyżej `0x4206` [U]. Porównanie z 17.10–06.11 przy tej samej temperaturze zewnętrznej (średnie godzinowe): tłoczenie było wtedy 13–18 K nad zasilaniem (teraz 1–3 K); według liczników pompy COP jest teraz o 18–25 % niższy, a ciepło na 1 Hz o 23–42 %; luka do celu była już wtedy, więc sama nie jest objawem usterki [U]. Brak przegrzania pojawił się najpewniej z listopadową naprawą; wielkość spadku COP jest mniej pewna; podejrzenie (niepotwierdzone): za dużo czynnika albo EEV lub jego sterowanie [W]. Nastawy v3.1 go nie wywołały: 04–05.12, przed v3.1, przy wodzie 39 °C było tak samo bez przegrzania, z COP 1,64; v3.1 podniosło COP do 2,38 [U] (raport, sekcja 5.8). Plan v3.1 zakładał wzrost COP z obniżeniem wody; bez sprawnego obiegu ten zysk jest mniejszy | Najpierw kroki sprawdzające bez serwisu (raport, sekcja 5.10): wpływ odszraniania w grudniu, kilkudniowy zapis EEV1, termometr na grubszej rurze czynnika przy obu jednostkach, niezależny licznik energii, temperatura cieczy po wymienniku (`0x4205`). Niewykonalne z braku danych (właściciel, 14.12) [U]: zero ΔT sprzed wymiany płytki, odszranianie w październiku, pełna lista zmian FSV, odniesienie sprzed września. Potem ewentualnie pomiar serwisowy (manometry, przegrzanie, dochłodzenie, EEV, ilość czynnika napełniona 28.09 i ok. 24.11 i czy na wagę). `EEV1 position` (`0x8229`) zapisywana od 14.12.2026 ok. 14:55 (odpytywanie co minutę): sterownik prowadzi zawór przez cały zakres 0–480 kroków (kroki zadane, nie zmierzone położenie [W]), a przegrzania nadal nie ma; potrzebny zapis z co najmniej godzinnego biegu. `Indoor EEV1 position` (`0x4217`) i „EEV Step” na sterowniku mają 0 ([`catalog/hydraulics.md`](catalog/hydraulics.md)). Historii sprzed 08.10.2026 nie ma (właściciel) [U]. Raport z 14.12, sekcje 5.5–5.10 |

## 10. Historia zmian

| Data | Wersja | Zmiana | Powód / wynik |
|---|---|---|---|
| 21–28.09.2026 | – | Naprawa gwarancyjna [U]: wymiana zaworu 4-drożnego („zacina się zawór czterodrogowy”) | Obieg chłodniczy otwarty i napełniony pierwszy raz, przed początkiem danych w HA (08.10). Dane sprzed tej naprawy nie są przeanalizowane |
| do 10.11.2026 | stan „przed" | Własna, prawie płaska krzywa ok. 33 °C (przesunięcie +0,5), FSV 1031 = 37, 1032 = 19, CWU wył. | Dawała dobry wynik w 0…+12 °C; za ciepło przy ok. +5 °C ze słońcem. Okno awarii |
| 16.11 – 03.12.2026 | – | Naprawa gwarancyjna [U]: w jednostce zewnętrznej wymiana sprężarki i zaworu 4-drożnego („brak ciśnienia na tłoczeniu”; protokół z datą 17.11, z danych najpewniej 24.11 [W]); naprawa jednostki wewnętrznej po E101 i E604 (protokół z 25.11). Sprężarka nie pracowała od 10.11 ok. 11:00 do 24.11; brak danych z pompy 24.11 ok. 18:00 – 03.12 19:00 | Koniec awarii z 07–10.11. Stan obiegu po naprawie: sekcja 9, pkt 19 |
| 03–05.12.2026 | stan „teraz" | Wszystkie punkty #20xx fabryczne (częściowy reset), FSV 1031 = 65, przesunięcie 0 → … → −4 | Zasilanie po fabrycznej WL2 (ok. 40 °C przy 0 °C), za ciepło mimo −4 |
| 05.12.2026 | plan v1 – **odrzucony** | #2011 = −20, WL1 35 → 25, WL2 42 → 35 | Oparty tylko na obliczeniach, bez kalibracji na danych |
| 05.12.2026 | plan v2 – **odrzucony** | #2011 = −10, #2021 = 34, #2031 = 42 | Dawał 39,2 °C przy 0 °C, a w ciepłe dni więcej niż obecna krzywa z −4 (np. 36,4 wobec 34 °C przy +10 °C), więc nie usunąłby przegrzewania |
| 05.12.2026 | plan v3 – **zastąpiony przez v3.1** | #2011 = −10, #2021 = 33, #2031 = 37, #2032 = 27; reszta jak w sekcji 5 | Kalibracja na dwóch punktach: dawna ok. 33 °C działała, obecna ok. 40 °C przy −1 °C jest za ciepła. Model fizyczny jest spójny z kalibracją (33,7 °C przy 0 °C) |
| 05.12.2026 | plan v3.1 (weryfikacja v3) | #2011 −10 → −20, #2021 33 → 36, #2031 37 → 41 (te same proste, przedłużone na mróz). Bez zmiany wartości: poprawione uzasadnienia FSV 1031, 1051, 3021, 2072 i opis chłodzenia; dopisane pomiary celów (6.1), korekta przesunięcia (6.3), koszt dezynfekcji | Sprawdzenie planu z instrukcją, kodem komponentu i celami: stała temperatura, minimalny koszt, żywotność pompy. Szczegóły: sekcja 12 |
| 05.12.2026 | wdrożenie v3.1 – **obecny stan** | Cała tabela z sekcji 5 (17 wartości), łącznie z FSV 1051 = 55 i FSV 2072 = 12; dezynfekcja włączona z parametrami domyślnymi 70 °C / 10 min. FSV 4041: 1 → 2 (potwierdzone przez właściciela); FSV 4042 = 5 bez zmiany (odczytane). Według zgłoszenia właściciela, bez odczytu zwrotnego z magistrali [U] | Obserwacje: brak (wpis w dniu wdrożenia) |
| 07.12.2026 | v3.1 + czujniki pokojowe (eksperyment) | Dodano sześć czujników temperatury (`climate_02…06` i `Temperature/Humidity Sensor 7B1F`; parter: kuchnia, salon, gabinet, spiżarnia; poddasze: łazienka, pokój dziecięcy) i odczyt `sensor.comfoairq_inside_temperature` z rekuperatora (wg opisów źródeł temperatura powietrza wyciąganego w centrali [W]). **Nastawy z sekcji 5 bez zmian**; w v3.1 czujniki tylko mierzą. Na ich podstawie weryfikacja nastaw v3.1 i ich korekta w v3.2 lub v4; wersja i zakres korekty nie wybrane [U] | Cel „stała temperatura” był niemierzalny (sekcja 12.3). Projekt wentylacji (tabela 1.4, nawiew i wywiew w m³/h) i kierunek przepływu powietrza podał właściciel. Mapa nastaw na czujniki, zasady odczytu i protokół oceny: [`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md) |
| między 05 a 07.12.2026 | v3.1, korekta | `Heating Curve Shift` 0 → **−1,5** (właściciel; dokładnej daty brak w eksporcie) [U] | Właściciel zgłosił obniżanie krzywej, bo było trochę za ciepło [U]; która zmiana dotyczyła którego objawu, nie wiadomo |
| 09.12.2026 00:36 | v3.1, korekta | `Heating Curve Shift` −1,5 → **−2,5** [U] | Nadal trochę za ciepło. Po zmianie temperatura wg właściciela **idealna i docelowa** [U]: parter ok. 23,3 °C (salon 23,1, gabinet 22,8), poddasze ok. 21,3 °C (po korekcie offsetów, średnie 09.12 12:36 – 13.12 21:19) |
| 11.12.2026 08:11–08:34 | – | `Hot Water Target Temperature` 50 → 53,5 → **49,5** [U] | Zmiana właściciela, powód nieznany |
| 11/12.12.2026 23:00–07:00 | – | Pierwsza dezynfekcja (FSV 3041 = 1, 70 °C / 10 min) | **Nieudana, błąd E919.** Grzałka „On” przez 8 h, zasobnik stygł 49,5 → 46,0 °C; liczniki dopisały ok. 3 kW, których nie ma w mocy z przepływu. Grzałki w zasobniku nie ma (właściciel, 14.12) [U], a FSV 3031 = 1 (sekcja 9, pkt 11) |
| 13.12.2026 21:19 – 14.12 11:05 | – | Czujniki pokojowe w jednym pojemniku [U] | Offsety −0,23…+0,17 K ([`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md), sekcja 1.2) |
| 14.12.2026 | ocena tygodnia 1 (v3.1 + przesunięcie −2,5) | Bez zmian nastaw; analiza eksportu 07.12 23:30 – 14.12 11:05 ([`analizy/2026-12-14-tydzien-1.md`](analizy/2026-12-14-tydzien-1.md)) | `0x427F` = 33,04 − 0,400·T + przesunięcie (dokładnie wg planu, także przy −11 °C); `0x428C` = WL1 + przesunięcie ±0,2 K. Parter stały i niezależny od pogody (−0,03 K/K), poddasze spada o 1–1,5 K, gdy woda strefy 2 < 30 °C (próg Vido). Sprężarka: 55–59 startów na dobę, cykl ok. 21 min. COP CO 2,0–2,3, CWU 1,9–2,4; w stanie ustalonym CO 2,36, tłoczenie ≈ temperatura skraplania (sekcja 9, pkt 19). Budynek: H ≈ 60–85 W/K (raport cieplo.app 93). FSV 4044–4046: nieodczytane. **Decyzje do podjęcia:** FSV 3031 i 3041 (pilne, grzałki nie ma), serwis obiegu chłodniczego, FSV 2032 (poddasze), test FSV 4054, utrwalenie przesunięcia (raport, sekcja 8) [W] |
| 14.12.2026 | – | Informacja właściciela: **zasobnik nie ma grzałki** [U]. Bez zmian nastaw | Dezynfekcja bez grzałki nie działa (M s. 37), a przy FSV 3031 = 1 sterownik czeka na grzałkę i dolicza jej moc do liczników. Analiza COP w stanie ustalonym: 2,36; tłoczenie ≈ temperatura skraplania przez 99 % pracy [U], podejrzenie pracy na mokro [W]. Propozycje: FSV 3031 = 0, FSV 3041 = 0 albo ładowanie do 58 °C raz w tygodniu, serwis obiegu chłodniczego (raport, sekcja 5.4, 5.5, 8 pkt 1 i 7) |
| 14.12.2026 | – | Analiza eksportu 141 encji z 08.10–14.12 i protokołu z 28.09 [U]. Bez zmian nastaw | Przy tej samej pogodzie, wodzie i obrotach przed awarią (17.10–06.11) COP był o ok. 20–25 % wyższy, a tłoczenie 13–18 K nad zasilaniem; po listopadowej naprawie 1–3 K. Spadek sprawności pojawił się z naprawą, nie przed awarią (poprawka wcześniejszego wniosku). Propozycja: reklamacja i pomiar obiegu chłodniczego ([`analizy/2026-12-14-tydzien-1.md`](analizy/2026-12-14-tydzien-1.md), sekcja 5.7 i sekcja 8 pkt 7) [W]. Właściciel: historii sprzed 08.10 nie ma; FSV 4051–4054 zmieniał tylko według planu, który ich nie obejmuje [U]. Maksimum PWM pompy obiegowej spadło ze 100 % na 70 % między 24.11 a 03.12, najpewniej przy naprawie jednostki wewnętrznej [W] |
| 14.12.2026 | – | Sprawdzenie, czy nastawy z planu pogorszyły sprawność [W]. Bez zmian nastaw | **Nie pogorszyły.** Brak przegrzania i niski COP były już 04–05.12, przed v3.1 (COP 1,64 przy wodzie 39 °C), a v3.1 podniosło COP w stanie ustalonym do 2,38 [U]. Starty sprężarki bez zmian (64 → 55–68 na dobę). Koszty planu: cel CWU 50 °C daje ok. 9 % więcej prądu na CWU (ok. 0,4 kWh na dobę) [W]; dezynfekcja przy braku grzałki to błąd planu (E919, CWU zablokowane 8 h, fikcyjne ok. 24 kWh w licznikach), do wyłączenia. Dane katalogowe zestawu: COP 4,92 przy A7/W35 (Heat Pump Keymark). Raport, sekcja 5.8 |
| 14.12.2026 | – | Wszystkie FSV z rejestru komponentu dodane do `samsung_hvac.yaml` jako encje (krzywe 20xx, 3046, 3081–3083, 40xx, 5021/5023, szczyt mocy, PV, Smart Grid; lista: [`catalog/fsv.md`](catalog/fsv.md)). **Bez zmian nastaw** | Po wgraniu firmware: porównaj odczyty z sekcją 5, zapisz FSV 4044–4046 (sekcja 9, punkt 1) i FSV 3083 – moc nieistniejącej grzałki booster, którą sterownik dolicza do liczników. Nie zmieniaj FSV z HA, dopóki zapis nie zostanie sprawdzony na jednej wartości z odczytem zwrotnym |
| 14.12.2026 | – | Pierwszy zapis `EEV1 position` po wgraniu firmware z odpytywaniem (eksport 14:00–15:19) [U]. Bez zmian nastaw z planu; właściciel o 15:10–15:12 przełączył tryb Auto → Heat → Auto, a `Heating Curve Shift` skończył na **−2,0** (było −2,5) | Sterownik prowadzi zawór EEV1 przez pełny zakres (0–480 kroków, ta sama sekwencja rozruchu co 08.10.2026; to kroki zadane, nie zmierzone położenie [W]), tłoczenie dalej tylko 0,6–1,2 K nad `0x4206` przy celu 68–70 °C [L, W]. FSV 4051 = Output 70% (fabrycznie 100 %) potwierdzone [L]. E919 zgasł przy zmianie trybu, wróci w piątek przy FSV 3041 = 1. Do potwierdzenia przez właściciela: czy przesunięcie −2,0 jest zamierzone. Raport, sekcja 5.9 |
| 14.12.2026 | – | Ponowne sprawdzenie wniosków o sprawności na prośbę właściciela, który jeszcze im nie ufa [U]. Karta danych dla serwisu usunięta. Bez zmian nastaw | Najmocniejsze: brak przegrzania tłoczenia po naprawie (trzy termistory w dwóch jednostkach). Słabsze, niż pisaliśmy: spadek COP to 18–25 % z liczników pompy (ΔT wody 1,0–1,4 K, zero ΔT sprawdzone tylko w grudniu, płytki wymienione w obu jednostkach, odszranianie nieodrzucone, te same obroty i woda tylko w przedziale −3…0 °C); `0x8218` bliżej powietrza (średnie z odszranianiem); „problem przy niskiej wodzie” (przeczy temu 04–05.12); „EEV1 nie jest zablokowany” (`0x8229` to kroki zadane). Przyczyna nieustalona. Kroki sprawdzające bez serwisu i pytania: raport, sekcja 5.10 i pytania 14–19 [W] |

**Szablon kolejnych wpisów:** data · co zmieniono (rejestr, wartość stara → nowa) · powód (objaw, temperatura zewnętrzna) · obserwacja po 2–3 dobach · decyzja (zostaje / cofnięte).

## 11. Źródła

- **M** – Samsung, *Wired Remote-Control Kit* MIM-E03EN ([`MIM-E03EN.pdf`](MIM-E03EN.pdf)): tryb Auto (s. 6), krzywa tylko w trybie Auto (s. 8), limity FSV 10xx i histerezy 1061–1064 (s. 24–25), krzywa grzewcza i FSV 20xx (s. 26–27), minimalny przepływ w chłodzeniu (s. 29), FSV 30xx i progi CWU (s. 30–34), dezynfekcja (s. 35–37), FSV 40xx (s. 38–40), zawór mieszający (s. 40), tryb Economic CWU (s. 42), FSV 4013 (s. 39, 53), zasilanie w czasie postoju (s. 54).
- **V** – Purmo, *Instrukcja obsługi i montażu Vido S2*, 2021-11-01: dane techniczne (s. 7), próg wody 30/20 °C i DIP B (s. 25–26), tabela błędów (s. 29), panel (s. 35).
- **C** – raport cieplo.app właściciela (parametry budynku, 4,0 kW + 0,5 kW CWU, −20 °C).
- **U** – menu sterownika (05.12.2026); eksporty historii HA z 10.11 i 05.12.2026 oraz ich porównanie (plik właściciela); eksporty z 14.12.2026 (tydzień z czujnikami, statystyki godzinowe z 08.10–14.12) i protokoły napraw gwarancyjnych z 28.09, 17.11 i 25.11.2026.
- **K** – [`components/samsung_nasa/nasa/`](components/samsung_nasa/nasa): `fsv.py`, `numbers.py`, `selects.py`.

## 12. Weryfikacja planu (05.12.2026)

Plan v3 sprawdzono pod kątem trzech celów właściciela: **stała temperatura**, **minimalny koszt**, **brak szkody dla żywotności pompy**. Zakres: każde powołanie na instrukcję Samsunga przeczytane w [`MIM-E03EN.pdf`](MIM-E03EN.pdf), zakresy i komunikaty porównane z `components/samsung_nasa/nasa/`, obliczenia odtworzone skryptem z załącznika A. **Nie dało się sprawdzić:** danych właściciela (eksporty HA, menu sterownika, raport cieplo.app) ani instrukcji Purmo – nie ma ich w repozytorium, więc wnioski oparte na źródłach U, C i V przyjęto bez kontroli.

### 12.1 Co się potwierdziło

| Wniosek planu | Wynik | Podstawa |
|---|---|---|
| Wartości „fabryczne" w sekcji 3.1 | zgodne z kolumną MIM-E03EN | M s. 26, 30, 38 |
| Przy dwóch strefach FSV 2041 jest pomijane, zasilanie idzie po WL2, podłogówka przez zawór mieszający | potwierdzone | M s. 27, 40 |
| FSV 4041 = 2 oznacza regulację zaworu wg krzywej WL1 | potwierdzone | M s. 40 |
| FSV 4013 zatrzymuje grzanie w trybie Auto; 18 °C mieści się w zakresie 10…35 | potwierdzone | M s. 38–39, 53 |
| Cel CWU 50 °C daje okno 45–50 °C | potwierdzone: przy celu nie wyższym niż FSV 3021 pompa kończy przy celu i startuje przy celu − FSV 3023 | M s. 32, 34 |
| FSV 3032 ma być mniejsze niż FSV 3025 | potwierdzone | M s. 33 |
| Po zmianie FSV 3041 potrzebny reset zasilania | potwierdzone | M s. 24 |
| Wszystkie 17 wartości mieszczą się w zakresach instrukcji i komponentu | potwierdzone | M s. 24–38, K |
| Tabele sekcji 4 i 5.1, progi wentylatora (+7,5 °C i ok. +4 °C), liczby z diagnozy | odtworzone co do 0,1 | załącznik A |
| Sekcja 8: komunikaty, zakresy, brak różnic `components/` względem `origin/main` | potwierdzone | K |
| Podłogówki nie chłodzić poniżej 16 °C; chłodzenie trzeba wybrać ręcznie | potwierdzone | M s. 6, 27 |

### 12.2 Co poprawiono

| # | Było w v3 | Jest | Podstawa | Skutek dla nastaw |
|---|---|---|---|---|
| 1 | W trybie Cool temperaturę wody wyznacza krzywa chłodzenia; FSV 2072 = 12 da 15 °C przy 35 °C na zewnątrz | W trybie Cool obowiązuje stała nastawa wody (`0x42D7`) w granicach FSV 1012…1011; krzywa działa w trybie Auto | M s. 8 | FSV 2072 opcjonalne; dochodzi nastawa wody strefy 2 na lato (17–18 °C, sekcja 7) |
| 2 | FSV 1031 = 45 to „zabezpieczenie podłogówki" | Limit nastawy, nie zabezpieczenie; podłogówkę chroni zawór mieszający | M s. 24–25; log 08.10.2026 (cel wylotu 70 °C przy FSV 1031 = 37) | Wartość bez zmian |
| 3 | FSV 1051 = 55, bo „wyższe maksimum wydłuża pracę sprężarki" | Tylko limit nastawy CWU; przy celu 50 °C bez wpływu na pracę i koszt | M s. 24–25 | Zmiana opcjonalna |
| 4 | FSV 3021 = 55 to „wartość domyślna" | Domyślna zależy od jednostki (55/63/70); przy celu 50 °C liczy się tylko przy dezynfekcji | M s. 30, 34 | Wartość bez zmian (łagodniej dla sprężarki) |
| 5 | Krzywa płaska poniżej −10 °C, brak korygowany ręcznie | Te same proste przedłużone do −20 °C (FSV 2011 = −20, 2021 = 36, 2031 = 41) | cel „stała temperatura"; model z sekcji 4 [W] | 3 wartości zmienione; zaakceptowane i wdrożone 05.12.2026 |
| 6 | „Model niezależnie potwierdza dane" | Model jest spójny z danymi, ale moc klimakonwektorów jest założeniem; pomija też zyski wewnętrzne | sekcja 4 | Brak; uczciwsza ocena pewności |
| 7 | Katalog: pompa kończy grzanie CWU przy „cel + FSV 3022" | Przy celu nie wyższym niż FSV 3021: stop przy celu, start przy celu − FSV 3023; FSV 3022 działa tylko przy celu powyżej FSV 3021 | M s. 32, 34 | Poprawione w [`catalog/dhw.md`](catalog/dhw.md) i [`catalog/fsv.md`](catalog/fsv.md) |

### 12.3 Ocena względem celów

| Cel | Co w planie pomaga | Co zostaje ryzykiem | Jak to domknąć |
|---|---|---|---|
| **Stała temperatura** | Krzywa skalibrowana na danych zamiast fabrycznej; osobna krzywa podłogówki (FSV 4041 = 2); krzywa rosnąca do −20 °C (v3.1); FSV 4013 = 18 | Brak jakiegokolwiek pomiaru temperatury w pomieszczeniach, więc celu nie da się nawet sprawdzić; parter bez regulacji pokojowej; zakres poniżej 0 °C bez pomiarów; powyżej ok. +4…+7,5 °C wentylatory klimakonwektorów nie ruszają | Czujniki pokojowe w HA (6.1); powolna korekta przesunięcia (6.3); reguły z 6.2 |
| **Minimalny koszt** | Zasilanie niższe o ok. 7 K: rząd 13–19 % mniej energii na ogrzewanie [W]; grzałka booster dopiero po 60 min; grzanie wyłączone powyżej 18 °C | Cel CWU 50 zamiast 45 °C: rząd 10–15 % więcej na CWU [W] (cena wymagania 45–50 °C); dezynfekcja 70 °C: ok. 270–360 kWh rocznie [W]; niewyjaśnione 11,5 h pracy grzałki | Kontrola czasu pracy grzałki (6.1); tańszy wariant dezynfekcji 60 °C / 60 min (sekcja 5); COP dobowy przed i po |
| **Żywotność pompy** | Niższe zasilanie to mniejszy spręż i dłuższe cykle na niższej częstotliwości; krzywa pogodowa zamiast termostatu włącz/wyłącz; FSV 3021 = 55; brak częstych zapisów FSV; zasilanie zostaje włączone latem | Taktowanie w łagodną pogodę (potrzeba domu poniżej minimalnej mocy sprężarki, rząd 1,2 kW [W]); chłodzenie na samych klimakonwektorach (mała pojemność wodna, błąd E911); liczba startów nie jest dziś mierzona | Licznik startów (6.1); FSV 4013 = 16 i FSV 1061 przy taktowaniu (6.2); FSV 1062 lub bufor w chłodzeniu (7) |

### 12.4 Decyzje właściciela

1. **Krzywa na mróz:** v3.1 (FSV 2011 = −20, 2021 = 36, 2031 = 41) czy v3 (−10, 33, 37 i ręczne przesunięcie w mrozie). Zalecenie: v3.1. **Decyzja 05.12.2026: v3.1, wdrożone.**
2. **Dezynfekcja:** wyłączona (0 kWh, ryzyko legionelli przy 45–50 °C z cyrkulacją), 70 °C / 10 min (ok. 5–7 kWh na tydzień) albo 60 °C / 60 min (ok. 2–3,5 kWh na tydzień). Zalecenie: włączyć; wybór wariantu to kompromis kosztu i pewności. **Decyzja 05.12.2026: włączona, 70 °C / 10 min.** **Stan 14.12.2026:** zasobnik nie ma grzałki, więc żaden z tych wariantów nie działa na tej jednostce, chyba że to R290 (60 °C / 60 min samą pompą, M s. 35). Warianty bez grzałki: raport z 14.12, sekcja 8, pkt 1 [W].
3. **Czujniki pokojowe i korekta przesunięcia (6.3):** bez nich cel „stała temperatura" zależy wyłącznie od trafności krzywej. Zalecenie: najpierw same czujniki i obserwacja, automatyzacja po 2–3 tygodniach danych. **Decyzja 07.12.2026: czujniki dodane w v3.1 (tylko pomiar); na ich podstawie weryfikacja nastaw v3.1 i korekta w v3.2 lub v4. Automatyka z 6.3 jest opcją, niezatwierdzoną** ([`NASTAWY-CZUJNIKI.md`](NASTAWY-CZUJNIKI.md)).

## Załącznik A. Skrypt obliczeniowy

Odtwarza tabelę z sekcji 4 i krzywe z sekcji 5.1 (v3.1 i dla porównania v3). Po zmianie założeń (podział stref, posadzka, moc klimakonwektora) uruchom ponownie i zaktualizuj sekcje 4–5.

```python
#!/usr/bin/env python3
"""Szacunek potrzebnej temperatury zasilania i punkty krzywej (NASTAWY.md, sekcja 4)."""
Q_MAX, T_PROJ, T_WEWN_CIEPLO = 4000.0, -20.0, 23.0   # cieplo.app: moc ogrzewania [W] przy -20 °C i 23 °C w domu
T_WEWN = 22.0                                         # zadana temperatura w domu [°C]
H = Q_MAX / (T_WEWN_CIEPLO - T_PROJ)                  # współczynnik strat [W/K], ok. 93
UDZIAL_PODDASZA = 0.445                               # szacunek z udziałów strat (W)
A_PODLOGI, K_PLYTKI, K_DREWNO = 55.0, 5.5, 3.8        # czynna podłogówka [m2], oddawanie [W/(m2·K)]
Q_FCU, DT_FCU = 2400.0, 20.0                          # VS 13: ok. 2,4 kW (średni bieg) przy 45/35/20 – szacunek


def liniowo(t, t1, v1, t2, v2):
    """Krzywa grzewcza Samsunga: płaska poza punktami, liniowa między nimi."""
    return v1 if t <= t1 else v2 if t >= t2 else v1 + (v2 - v1) * (t - t1) / (t2 - t1)


print("T_zewn | Q_dom | podłogówka płytki/drewno | klimakonw. | WL1 | WL2 | WL1 v3 | WL2 v3")
for t in (-20, -15, -10, -5, 0, 5, 10, 15):
    q = H * (T_WEWN - t)
    q_poddasze = q * UDZIAL_PODDASZA
    q_parter = q - q_poddasze
    podl = [T_WEWN + q_parter / A_PODLOGI / k + 2 for k in (K_PLYTKI, K_DREWNO)]
    fcu = T_WEWN + DT_FCU * (q_poddasze / Q_FCU) ** (1 / 1.25) + 2.5
    wl1 = liniowo(t, -20, 36, 15, 25)    # v3.1: FSV 2011 = -20, 2021 = 36, 2022 = 25
    wl2 = liniowo(t, -20, 41, 15, 27)    # v3.1: FSV 2011 = -20, 2031 = 41, 2032 = 27
    wl1_v3 = liniowo(t, -10, 33, 15, 25)  # v3: FSV 2011 = -10, 2021 = 33 (płaska poniżej -10 °C)
    wl2_v3 = liniowo(t, -10, 37, 15, 27)  # v3: FSV 2011 = -10, 2031 = 37
    print(f"{t:6d} | {q:5.0f} | {podl[0]:5.1f} / {podl[1]:5.1f}          | {fcu:5.1f}      | {wl1:5.1f} | {wl2:5.1f} | {wl1_v3:5.1f}  | {wl2_v3:5.1f}")
```
