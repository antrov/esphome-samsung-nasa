# Nastawy krzywej grzewczej, CWU i chłodzenia – plan i historia

> **Status (05.12.2026): plan uzgodniony, jeszcze niewdrożony.** Po wdrożeniu uzupełnij kolumnę „Wdrożone" w sekcji 5 i dopisz wiersz w sekcji 10.
>
> Dokument pełni dwie role: (1) **wpis do historii** nastaw instalacji (co było, co i dlaczego zmieniono, jakie wersje planu odrzucono), (2) **punkt wyjścia do kolejnych zmian** – sekcja 5 to jedyna aktualna tabela nastaw, sekcja 6 mówi, jak je dostrajać, sekcja 9 wylicza, czego nie wiemy, a sekcja 10 jest dziennikiem zmian.

Opisy rejestrów, encji i FSV są w [`catalog/`](catalog/README.md); ten dokument jest o **doborze wartości**. Dokumentacja dla właściciela jest po polsku.

**Legenda źródeł:** **M** – instrukcja Samsunga [`MIM-E03EN.pdf`](MIM-E03EN.pdf) (numery stron PDF) · **V** – Purmo Vido S2, *Instrukcja obsługi i montażu*, wydanie 2021-11-01 (plik właściciela, nie ma go w repozytorium) · **C** – raport z kalkulatora cieplo.app (plik właściciela, nie ma go w repozytorium) · **U** – dane właściciela: menu sterownika, eksporty historii z HA z 10.11 i 05.12.2026 · **K** – kod komponentu · **W** – wniosek lub szacunek, do potwierdzenia.

## 1. Podsumowanie

- **Cel:** 22 °C w domu przez cały rok, CWU 45–50 °C, chłodzenie poddasza latem, jak najmniej ręcznych poprawek krzywej.
- **Dlaczego trzeba było poprawiać:** po częściowym resecie wszystkie punkty krzywej są fabryczne. Zasilanie pompy idzie według fabrycznej krzywej klimakonwektorów WL2 (50 °C przy −10 °C, 35 °C przy +15 °C), czyli ok. 40 °C przy 0 °C. To o ok. 7 K za dużo dla tego domu i nawet przesunięcie −4 nie usuwa przegrzewania (sekcja 3.3).
- **Co proponujemy:** niższe i bardziej strome zasilanie klimakonwektorów (**37 °C przy −10 °C → 27 °C przy +15 °C**), podłogówka przez zawór mieszający (**33 °C → 25 °C**), przesunięcie krzywej z powrotem na 0, samoczynne wyłączanie grzania powyżej 18 °C na zewnątrz, zasobnik CWU 45–50 °C, łagodniejsze chłodzenie. Razem 16 wartości (sekcja 5).
- **Czego nie wiemy:** wartości FSV 4041, tego, **gdzie** (parter czy poddasze) jest za ciepło, oraz mocy klimakonwektorów przy niskich temperaturach (sekcja 9).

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

- **Strefa 1 – parter:** podłogówka wodna, **z zaworem mieszającym** (potwierdzone przez właściciela 05.12.2026).
- **Strefa 2 – poddasze:** klimakonwektory Purmo Vido S2, model VS 13 (2-rurowy).
- **CWU:** zasobnik ok. 300 l, pompka cyrkulacyjna raz na godzinę. Oczekiwana temperatura 45–50 °C.
- **Latem:** pompa chłodzi poddasze klimakonwektorami. Oczekiwana temperatura w domu: 22 °C przez cały rok.
- **Sterowanie:** tryb Auto, odniesienie temperatury „Water Out", dwie strefy (FSV 4061 = 1), termostaty zewnętrzne nieużywane (FSV 2091 = 2092 = 0). Brak realnego czujnika pokojowego w pompie, więc regulacja idzie tylko krzywą i ręcznym przesunięciem.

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

## 3. Stan wyjściowy – 05.12.2026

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
| 4041 | zawór mieszający | **nieznane** | – |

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

1. **Zasilanie idzie po krzywej klimakonwektorów (WL2), nie podłogówki.** Zadana woda `0x427F` po odjęciu przesunięcia to 44,0 − 0,57·T (dopasowanie z danych). Fabryczna WL2 (50 °C przy −10 °C, 35 °C przy +15 °C) daje 44,0 − 0,6·T, czyli 44,60 °C przy −1 °C wobec 44,57 °C z dopasowania. Fabryczna WL1 dałaby 34,6 °C. Przy dwóch strefach FSV 2041 jest pomijane (M s. 27), a krzywa WL2 jest wszędzie wyższa od WL1, więc zasilanie wyznacza WL2.
2. **Krzywa efektywna z przesunięciem −4 jest nadal za ciepła:** 46 / 43 / 40 / 37 / 34 / 31 °C przy −10 / −5 / 0 / +5 / +10 / +15 °C. Właściciel zgłasza, że mimo −4 jest za ciepło.
3. **Dawna krzywa** (do 10.11): zadana ok. 32,9 − 0,10·T plus przesunięcie +0,5 K, czyli ok. 33 °C płasko. Działała dobrze w zakresie ok. 0…+12 °C (dane z października i listopada), poza słońcem przy ok. +5 °C. **W mrozie nie była sprawdzona.**
4. **Temperatury wody w strefach** (mediana w czasie grzania): strefa 1 27,5 → 29,1 °C, strefa 2 30,4 → 38,7 °C. Zmiana zasilania o ok. +7 K przełożyła się głównie na strefę 2 (klimakonwektory).
5. **Wniosek:** krzywa musi przechodzić przez ok. 33 °C przy 0 °C (tyle działało), przy +5 °C być niższa (ok. 31 °C), rosnąć w mrozie i dla podłogówki być osobną, niższą krzywą przez zawór mieszający.

## 4. Model obliczeniowy [W]

Cel modelu: sprawdzić, czy krzywa oparta na danych z listopada ma sens fizyczny w mrozie, gdzie brak pomiarów.

- **Strata budynku:** H = 4000 W / (23 − (−20)) K ≈ **93 W/K**. Q(T) = H · (22 − T). Przy −20 °C 3,9 kW, przy 0 °C 2,0 kW, przy +10 °C 1,1 kW. Zgadza się z raportem C: 2,0 kW przy +1,8 °C.
- **Podział na strefy (szacunek z udziałów strat):** poddasze 44,5 %, parter 55,5 %. Przy −20 °C parter ok. 2,2 kW, poddasze ok. 1,7 kW.
- **Podłogówka:** czynne ok. 55 m²; oddawanie 5,5 (płytki) lub 3,8 (drewno) W/(m²·K); zasilanie ≈ 22 + Q/(A·K) + 2 K.
- **Klimakonwektor VS 13:** ok. 2,4 kW na średnim biegu przy 45/35/20 °C (szacunek, nie z katalogu); moc ∝ (ΔT średnie)^1,25; zasilanie = 22 + 20·(Q/2400)^(1/1,25) + 2,5 K.

| Temp. zewn. [°C] | Q domu [W] | Parter [W] | Poddasze [W] | Podłogówka: potrzebne zasilanie, płytki / drewno [°C] | Klimakonwektory: potrzebne zasilanie [°C] |
|---|---|---|---|---|---|
| −20 | 3907 | 2168 | 1739 | 31,2 / 34,4 | 40,0 |
| −10 | 2977 | 1652 | 1325 | 29,5 / 31,9 | 36,9 |
| −5 | 2512 | 1394 | 1118 | 28,6 / 30,7 | 35,4 |
| 0 | 2047 | 1136 | 911 | 27,8 / 29,4 | 33,7 |
| +5 | 1581 | 878 | 704 | 26,9 / 28,2 | 32,0 |
| +10 | 1116 | 620 | 497 | 26,0 / 27,0 | 30,2 |
| +15 | 651 | 361 | 290 | 25,2 / 25,7 | 28,2 |

Model niezależnie potwierdza dane: dla klimakonwektorów daje ok. 33,7 °C przy 0 °C, a właśnie ok. 33 °C działało. **Ograniczenia:** podział stref, rodzaj posadzki i moc VS 13 to założenia; kalibracja opiera się na dwóch punktach (dawna krzywa dobra, obecna za ciepła). Skrypt do odtworzenia: załącznik A.

## 5. Plan nastaw (jedyna aktualna tabela)

Kolumna „Teraz" jest też **instrukcją cofnięcia**. Rejestry bez encji w YAML (20xx, 4013, 4041) ustawia się na razie tylko na sterowniku (sekcja 8).

| Wdrożone | Sekcja | Rejestr | Komunikat NASA | Teraz | Ustaw | Po co |
|---|---|---|---|---|---|---|
| [ ] | Krzywa | FSV 2021 – WL1 podłogówka, woda przy −10 °C i poniżej | `0x4256` | 40 | **33** | Podłogówka potrzebuje ok. 29–30 °C przy 0 °C; fabryczne 40 °C jest za ciepłe |
| [ ] | Krzywa | FSV 2031 – WL2 klimakonwektory, woda przy −10 °C i poniżej | `0x4258` | 50 | **37** | Zasilanie pompy; model i dane dają ok. 33 °C przy 0 °C i ok. 37 °C przy −10 °C |
| [ ] | Krzywa | FSV 2032 – WL2 klimakonwektory, woda przy +15 °C | `0x4259` | 35 | **27** | Krzywa ma przy +5 °C dać ok. 31 °C (słońce przy +5 °C było za ciepłe przy 33 °C) |
| [ ] | Krzywa | FSV 4041 – zawór mieszający | `0x40C0` | ? | **2** | Podłogówka ma iść wg krzywej WL1, nie wg stałej różnicy od zasilania. Najpierw odczytaj bieżącą wartość i zapisz w sekcji 10 |
| [ ] | Krzywa | Heating Curve Shift | `0x4248` | −4 | **0** | −4 było łatą na fabryczną krzywą; nowa krzywa jest już wycelowana |
| [ ] | Krzywa | FSV 4013 – temp. zewn. wyłączająca grzanie | `0x426E` | 35 | **18** | W trybie Auto grzanie samo się zatrzymuje powyżej 18 °C (M s. 53) |
| [ ] | Limity | FSV 1031 – woda grzewcza maks. | `0x424E` | 65 | **45** | Zabezpieczenie podłogówki; nie przycina krzywej (szczyt 37) |
| [ ] | CWU | Hot Water Target Temperature | `0x4235` | 45 | **50** | Z progami start/stop daje okno 45–50 °C |
| [ ] | CWU | FSV 1051 – CWU maks. nastawa | `0x4252` | 58 | **55** | Przy celu 50 °C wyższe maksimum tylko wydłuża pracę sprężarki |
| [ ] | CWU | FSV 3021 – CWU maks. samą pompą | `0x4260` | 58 | **55** | Powyżej dogrzewa tylko grzałka; wartość domyślna |
| [ ] | CWU | FSV 3025 – maks. czas CWU przy jednoczesnym ogrzewaniu | `0x4264` | 60 | **90** | Ma być większe niż FSV 3032 (instrukcja) |
| [ ] | CWU | FSV 3032 – opóźnienie grzałki booster | `0x4266` | 20 | **60** | Pompa ma godzinę, zanim dołączy grzałka (COP 1) |
| [ ] | CWU | FSV 3041 – dezynfekcja | `0x4099` | 0 | **1** (zalecenie) | Cyrkulacja i 45–50 °C sprzyjają legionelli; piątek 23:00, 70 °C, 10 min zostają. Po zmianie **reset zasilania** jednostki. Wymaga zaworu mieszającego na wyjściu CWU (oparzenia) |
| [ ] | Chłodzenie | FSV 1011 – woda chłodząca maks. | `0x424A` | 25 | **18** | Wentylator Vido w chłodzeniu rusza tylko poniżej 20 °C (V) |
| [ ] | Chłodzenie | FSV 1012 – woda chłodząca min. | `0x424B` | 16 | **12** | Więcej mocy chłodniczej. Bez paroszczelnej izolacji rur zostaw 16 |
| [ ] | Chłodzenie | FSV 2072 – WL2 chłodzenie, woda przy 40 °C | `0x425F` | 5 | **12** | Fabryczne 5 °C grozi skraplaniem; spójne z FSV 1012 |

**Świadomie bez zmian:** FSV 2011 = −10, 2012 = 15, 2022 = 25 (to zarazem minimum z FSV 1032), 1032 = 25 (niżej nie schodzić, bo tyle wynosi koniec krzywej podłogówki), 2041 i 2081 (ignorowane przy dwóch strefach), 2051–2062 i 2071 (fabryczne wystarczają), 3022 = 0, 3023 = 5, 3026 = 3 h, tryb CWU Standard, FSV 4042–4046 (parametry zaworu mieszającego muszą pasować do siłownika), 4061 = 1, 4062/4063.

**Kolejność wdrożenia:**

1. Odczytaj i zapisz FSV 4041–4046 (sekcja 10, kolumna „Obserwacje").
2. Krzywa: FSV 2021, 2031, 2032, 4041, przesunięcie 0, 4013, 1031.
3. CWU i chłodzenie; FSV 3041 na końcu (wymaga resetu zasilania).
4. Przez 2–3 doby nic więcej nie zmieniaj (sekcja 6).

### 5.1 Krzywe wynikowe [°C]

| Temp. zewn. | −10 i poniżej | −5 | 0 | +5 | +10 | +15 i powyżej |
|---|---|---|---|---|---|---|
| **Zasilanie, WL2 (nowa)** – `0x427F` | **37** | **35** | **33** | **31** | **29** | **27** |
| **Podłogówka, WL1 (nowa)** – `0x428C` | **33** | **31,4** | **29,8** | **28,2** | **26,6** | **25** |
| Obecnie: fabryczna WL2 z przesunięciem −4 | 46 | 43 | 40 | 37 | 34 | 31 |
| Dawna krzywa (do 10.11) | ok. 33 | 33 | 33 | 33 | 33 | 33 |
| Potrzeba wg modelu: klimakonwektory | 36,9 (−20 °C: 40,0) | 35,4 | 33,7 | 32,0 | 30,2 | 28,2 |
| Potrzeba wg modelu: podłogówka (drewno) | 31,9 (−20 °C: 34,4) | 30,7 | 29,4 | 28,2 | 27,0 | 25,7 |

Poniżej −10 °C krzywa jest **płaska** (punkt #2011 = −10): przy −20 °C leży 1–3 K poniżej szacunku modelu. To świadoma decyzja: takie temperatury zdarzają się kilka nocy w roku, a zakres bez pomiarów lepiej korygować przesunięciem +1…+2 niż zawyżać krzywą.

**Próg wentylatora Vido.** Zasilanie 27–37 °C zbliża się do progu 30 °C. Zasilanie osiąga 30 °C przy temp. zewn. ok. +7,5 °C, a 31,5 °C (30 °C plus ok. 1,5 K strat na rurach) przy ok. +4 °C. Powyżej tych temperatur klimakonwektory mogą nie ruszać, a poddasze ogrzeje się od parteru. Dawna krzywa (33 °C) miała ten sam efekt i działała dobrze, więc plan zakłada, że to akceptowalne (sekcja 6: jak to skorygować).

## 6. Weryfikacja i dostrajanie

### 6.1 Co sprawdzić po wdrożeniu (encje w HA)

| Encja | Oczekiwana wartość |
|---|---|
| `Water law target flow temperature` (`0x427F`) | 37 °C przy −10 °C, 33 °C przy 0 °C, 31 °C przy +5 °C, 27 °C przy +15 °C |
| `Mixing valve temperature` (`0x428C`) | ok. 30 °C przy 0 °C (podłogówka); jeśli podłogówka zimna, a wartość niższa, FSV 4041 nie jest na 2 albo siłownik ma inne parametry |
| `Flow temperature` (`0x4238`) | w trakcie grzania zbliża się do `0x427F` |
| `Water Outlet Zone 1` / `Zone 2` (`0x42D8`, `0x42D9`) | strefa 1 niższa od strefy 2 |
| `Heating Curve Shift` (`0x4248`) | 0 |

### 6.2 Objaw → działanie

Zmieniaj **jedną rzecz naraz**, obserwuj co najmniej 2 doby przy podobnej temperaturze zewnętrznej i wpisz wynik do sekcji 10. Przesunięcie (`0x4248`) służy do szybkiej korekty ±1 K; gdy się sprawdzi, utrwal je w punktach krzywej.

| Objaw | Działanie |
|---|---|
| Parter za zimny w mrozie (poniżej −5 °C), w łagodną pogodę dobrze | FSV 2021 +1…+2 |
| Parter za ciepły lub za zimny przy +5…+12 °C | FSV 2022 ±1 (minimum 25; niżej obniż też FSV 1032) |
| Za ciepło wszędzie | przesunięcie −1, potem utrwal: FSV 2021, 2022, 2031, 2032 po −1 |
| Poddasze za zimne w mrozie (poniżej −5 °C) | FSV 2031 +2 |
| Poddasze za zimne przy +5…+10 °C, wentylator stoi, na panelu miga symbol grzania | FSV 2032 +3 (do 30) |
| Poddasze za ciepłe | najpierw sprawdź panel klimakonwektora i przełącznik DIP B (minimalny bieg po osiągnięciu zadanej, V s. 25); dopiero potem FSV 2031/2032 −1 [W] |
| Słońce przy +5 °C | nie jest to sprawa krzywej; automatyzacja w HA obniżająca przesunięcie o 1–2 K, gdy temperatura w domu przekroczy 23 °C (propozycja, niewdrożona) |
| Mróz poniżej −10 °C, poddasze chłodne | doraźnie przesunięcie +2 |

## 7. Chłodzenie i przełączanie lato/zima

**Grzanie wyłącza się samo.** W trybie Auto ogrzewanie zatrzymuje się, gdy temperatura zewnętrzna przekroczy FSV 4013 ([M s. 53]). Plan: 18 °C zamiast fabrycznych 35 °C.

**Chłodzenie nie włącza się samo.** Tryb Auto dotyczy ogrzewania, a Cool trzeba wybrać (M s. 6). Do tego służy encja `Operation mode` (`0x4001`, już w YAML). Propozycja automatyzacji w HA (progi do oceny właściciela, niewdrożona) [W]:

- **Do Cool:** temperatura poddasza powyżej 25,5 °C przez 30 min i `Outdoor temperature` powyżej 18 °C. Jednocześnie wyłącz `Zone 1 heating On/Off control` (podłogówki nie wolno chłodzić poniżej 16 °C, M s. 27).
- **Z powrotem do Auto:** średnia dobowa temperatura zewnętrzna poniżej 15 °C przez dwa dni z rzędu. Włącz strefę 1.
- **Histereza:** nie zmieniaj trybu częściej niż raz na dobę.
- **Czujnik:** potrzebny czujnik temperatury poddasza w HA. `Zone 2 room temperature` (`0x42D4`) pokazuje w tej instalacji temperaturę wody, nie pokoju ([`catalog/zones.md`](catalog/zones.md)).

**Nastawy chłodzenia z sekcji 5.** Fabryczna WL2 chłodzenia daje 18 °C do 30 °C na zewnątrz (poniżej progu 20 °C klimakonwektora). Zmieniamy tylko dolny koniec: FSV 2072 = 12 °C i FSV 1012 = 12 °C, co przy 35 °C na zewnątrz daje 15 °C, a przy 40 °C 12 °C wody. Karta produktu podaje moc chłodniczą klimakonwektorów do ok. 1,4 kW przy wodzie 17/19 °C; 22 °C w upały może się więc nie udać, realne jest 24–25 °C [W]. **Brak danych z lata**, wynik wymaga potwierdzenia.

## 8. Sterowanie FSV przez NASA

Komponent ma definicje tych FSV i są one już w rejestrze na `main` (sprawdzone 05.12.2026: brak różnicy w `components/` między gałęzią a `origin/main`), więc wystarczą wpisy w `samsung_hvac.yaml`. Opis: [`catalog/unused.md`](catalog/unused.md), sekcja B. **Stan: niedodane do YAML.**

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
| 4044, 4045, 4046 | `0x40C1`, `0x4288`, `0x4289` | number | wg M: 1…5, 1…30, 6…24 | współczynnik, interwał, czas przebiegu zaworu |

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
- **Czego nie da się przez NASA:** FSV 4062/4063 i 4054 nie mają znanych komunikatów.
- **Zapis nie był testowany na tej jednostce.** Odczyt FSV działa (są w eksporcie). Zapis sprawdź na jednej wartości z odczytem zwrotnym.
- **Wymóg repozytorium** ([`AGENTS.md`](AGENTS.md)): dodanie encji = przeniesienie wierszy z `unused.md` do plików tematycznych, `python3 tools/check_catalog.py` i wpis w commicie.

## 9. Niepewności i rzeczy do potwierdzenia

| # | Co | Dlaczego ważne | Jak potwierdzić |
|---|---|---|---|
| 1 | Wartość FSV 4041 (i 4042–4046) | Od niej zależy, czy WL1 w ogóle działa | Odczyt na sterowniku lub encja po dodaniu do YAML |
| 2 | **Gdzie** jest za ciepło (parter / poddasze) i przy jakiej temp. zewn. | Rozstrzyga, który koniec krzywej poprawiać | Obserwacja po wdrożeniu, sekcja 6.2 |
| 3 | Podział mocy 55,5 % / 44,5 % | Wpływa na wymagania poddasza | Rozstaw rur i powierzchnie z projektu |
| 4 | Rodzaj posadzki i rozstaw rur podłogówki | Zmienia potrzebną temperaturę parteru o 2–3 K | Projekt instalacji |
| 5 | Moc VS 13 przy niskich temperaturach | Margines w mrozie | Katalog techniczny Purmo 07/2022 (nie był dostępny) |
| 6 | Czy FSV 1031/1032 przycinają także wynik krzywej | Instrukcja nie mówi | Porównanie `0x427F` z krzywą po zmianie |
| 7 | Mapowanie WL1/WL2 przy 2 strefach | Wniosek z danych, nie z instrukcji | Porównanie `0x427F` i `0x428C` po wdrożeniu |
| 8 | Czy zapis FSV przez NASA działa na tej jednostce | Warunek sekcji 8 | Zapis jednej wartości z odczytem zwrotnym |
| 9 | Zakres poniżej 0 °C | Dawna krzywa nie była sprawdzona w mrozie | Pierwsze dni mrozu po wdrożeniu |
| 10 | Chłodzenie | Brak danych z lata | Lato 2027 |
| 11 | Grzałka zasobnika pracowała ok. 11,5 h (03–04.12) | Możliwy zbędny pobór | Licznik energii (zob. porównanie nastaw 10.11 / 05.12) |

## 10. Historia zmian

| Data | Wersja | Zmiana | Powód / wynik |
|---|---|---|---|
| do 10.11.2026 | stan „przed" | Własna, prawie płaska krzywa ok. 33 °C (przesunięcie +0,5), FSV 1031 = 37, 1032 = 19, CWU wył. | Dawała dobry wynik w 0…+12 °C; za ciepło przy ok. +5 °C ze słońcem. Okno awarii |
| 03–05.12.2026 | stan „teraz" | Wszystkie punkty #20xx fabryczne (częściowy reset), FSV 1031 = 65, przesunięcie 0 → … → −4 | Zasilanie po fabrycznej WL2 (ok. 40 °C przy 0 °C), za ciepło mimo −4 |
| 05.12.2026 | plan v1 – **odrzucony** | #2011 = −20, WL1 35 → 25, WL2 42 → 35 | Oparty tylko na obliczeniach, bez kalibracji na danych |
| 05.12.2026 | plan v2 – **odrzucony** | #2011 = −10, #2021 = 34, #2031 = 42 | Dawał 39,2 °C przy 0 °C, a w ciepłe dni więcej niż obecna krzywa z −4 (np. 36,4 wobec 34 °C przy +10 °C), więc nie usunąłby przegrzewania |
| 05.12.2026 | plan v3 – **obecny** | Sekcja 5 | Kalibracja na dwóch punktach: dawna ok. 33 °C działała, obecna ok. 40 °C przy −1 °C jest za ciepła. Model fizyczny zgadza się z kalibracją (33,7 °C przy 0 °C) |
| _wypełnij_ | wdrożenie v3 | Co dokładnie ustawiono | Obserwacje: FSV 4041 = ?, `0x427F` przy 0 °C = ?, gdzie za ciepło / za zimno |

**Szablon kolejnych wpisów:** data · co zmieniono (rejestr, wartość stara → nowa) · powód (objaw, temperatura zewnętrzna) · obserwacja po 2–3 dobach · decyzja (zostaje / cofnięte).

## 11. Źródła

- **M** – Samsung, *Wired Remote-Control Kit* MIM-E03EN ([`MIM-E03EN.pdf`](MIM-E03EN.pdf)): tryb Auto (s. 6), krzywa grzewcza i FSV 20xx (s. 26–27), FSV 40xx (s. 38–40), zawór mieszający (s. 40), FSV 4013 (s. 53).
- **V** – Purmo, *Instrukcja obsługi i montażu Vido S2*, 2021-11-01: dane techniczne (s. 7), próg wody 30/20 °C i DIP B (s. 25–26), tabela błędów (s. 29), panel (s. 35).
- **C** – raport cieplo.app właściciela (parametry budynku, 4,0 kW + 0,5 kW CWU, −20 °C).
- **U** – menu sterownika (05.12.2026); eksporty historii HA z 10.11 i 05.12.2026 oraz ich porównanie (plik właściciela).
- **K** – [`components/samsung_nasa/nasa/`](components/samsung_nasa/nasa): `fsv.py`, `numbers.py`, `selects.py`.

## Załącznik A. Skrypt obliczeniowy

Odtwarza tabelę z sekcji 4 i krzywe z sekcji 5.1. Po zmianie założeń (podział stref, posadzka, moc klimakonwektora) uruchom ponownie i zaktualizuj sekcje 4–5.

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


print("T_zewn | Q_dom | podłogówka płytki/drewno | klimakonw. | WL1 | WL2")
for t in (-20, -10, -5, 0, 5, 10, 15):
    q = H * (T_WEWN - t)
    q_poddasze = q * UDZIAL_PODDASZA
    q_parter = q - q_poddasze
    podl = [T_WEWN + q_parter / A_PODLOGI / k + 2 for k in (K_PLYTKI, K_DREWNO)]
    fcu = T_WEWN + DT_FCU * (q_poddasze / Q_FCU) ** (1 / 1.25) + 2.5
    wl1 = liniowo(t, -10, 33, 15, 25)    # FSV 2021 = 33, 2022 = 25
    wl2 = liniowo(t, -10, 37, 15, 27)    # FSV 2031 = 37, 2032 = 27
    print(f"{t:6d} | {q:5.0f} | {podl[0]:5.1f} / {podl[1]:5.1f}          | {fcu:5.1f}      | {wl1:5.1f} | {wl2:5.1f}")
```
