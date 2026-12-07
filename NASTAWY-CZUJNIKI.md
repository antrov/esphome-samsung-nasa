# Eksperyment: czujniki pokojowe i regulacja nastaw (v3.1 → v3.2 / v4)

> **Status (07.12.2026): w v3.1 czujniki tylko mierzą.** Właściciel dodaje do instalacji sześć czujników temperatury w pomieszczeniach i korzysta z odczytu temperatury wewnętrznej z rekuperatora (sekcja 1). Nastawy z [`NASTAWY.md`](NASTAWY.md), sekcja 5, zostają bez zmian. Czujniki posłużą do regulacji nastaw w **kolejnej wersji, v3.2 lub v4**. Wybór wersji i reguły **nie są jeszcze zatwierdzone**: ta notatka zbiera, co wiadomo, i proponuje plan. Wszystko oznaczone **[W]** jest propozycją lub wnioskiem do decyzji właściciela.

Legenda źródeł jak w [`NASTAWY.md`](NASTAWY.md): **U** – dane właściciela · **M** – instrukcja Samsunga · **V** – instrukcja Purmo Vido S2 · **K** – kod komponentu · **W** – wniosek lub propozycja, do potwierdzenia. Zakładam, że czujniki są encjami Home Assistanta (tak zakłada sekcja 6.1 `NASTAWY.md`), a **nie** częścią `samsung_hvac.yaml`, więc nie mają wierszy w [`catalog/`](catalog/README.md). Jeśli trafią do YAML, obowiązuje reguła katalogu z [`AGENTS.md`](AGENTS.md).

## 1. Czujniki [U, 07.12.2026]

| ID (jak podał właściciel) | Pomieszczenie | Kondygnacja | Ogrzewanie | Wentylacja | Strefa pompy | Nastawa |
|---|---|---|---|---|---|---|
| `climate_02` | Kitchen | parter | podłogówka | wyciąg | 1 (WL1, zawór mieszający) | brak danych |
| `climate_03` | Living Room | parter | podłogówka | **nawiew** | 1 (WL1) | brak danych |
| `climate_04` | Pantry | parter | **brak podłogówki** | wyciąg | poza obiegiem | brak danych |
| `Temperature/Humidity Sensor 7B1F` | Gabinet | parter | podłogówka | **nawiew** | 1 (WL1) | brak danych |
| `climate_05` | Bathroom | poddasze | klimakonwektor | brak danych | 2 (WL2) | 22 °C |
| `climate_06` | Children bedroom | poddasze | klimakonwektor | brak danych | 2 (WL2) | 22 °C |

- Strefę pompy przypisano z sekcji 2.2 [`NASTAWY.md`](NASTAWY.md): parter = strefa 1 (podłogówka), poddasze = strefa 2 (klimakonwektory Vido S2).
- „Nastawa 22 °C” na poddaszu rozumiem jako nastawę klimakonwektora (V s. 25), nie cel w HA; do potwierdzenia (sekcja 7).
- `climate_01` nie ma na liście; czym jest i czy to ten sam czujnik co `7B1F`, nie wiadomo (sekcja 7).
- Nieznane: dokładne `entity_id` temperatur, typ urządzeń (czujnik czy termostat), dokładność, miejsce montażu. Nazwa „Temperature/Humidity Sensor 7B1F” wskazuje, że ten czujnik mierzy też wilgotność; u pozostałych nie wiadomo.

### 1.1 `sensor.comfoairq_inside_temperature` – rekuperator Zehnder ComfoAir Q [U, 07.12.2026]

Odczyt „Inside temperature” z centrali wentylacyjnej Zehnder ComfoAir Q przez integrację z Home Assistantem (pełne `entity_id` podał właściciel). To nie czujnik pokojowy, tylko odczyt z urządzenia, który **ma już historię w HA**, także sprzed 05.12.2026.

**Co mierzy [W].** Przewodnik do integracji z HA opisuje, że Zehnder nazywa „extract” powietrze zasysane z pomieszczeń, a HA „inside” ([przewodnik](https://github.com/hbhrugubanda/zehnder-hrv-ha-guide)). Instrukcja serwisowa Zehnder umieszcza czujnik powietrza wywiewanego (ETA) w górnej części centrali, dostępnej po wyjęciu wymiennika i filtrów ([instrukcja serwisowa](https://zehnderamerica.com/wp-content/uploads/2024/08/ComfoAir_Q_Service_Zehnder-America_EN_2022.05.18.pdf)). Wniosek: **temperatura powietrza wyciąganego, zmierzona w centrali**, czyli po przejściu kanałami z punktów wyciągu, a nie temperatura pokoju. Oba źródła znam tylko z opisów wyszukiwarki z 07.12.2026: pobranie stron zablokowała sieć środowiska, więc nie zostały przeczytane w całości. Do potwierdzenia: porównanie z odczytem „extract” w aplikacji lub na panelu Zehnder i z pomieszczeniami wyciągowymi (sekcja 4.2, test 4).

**Co z tego wynika [W]:**

- To średnia z punktów wyciągu, ważona przepływem. Kuchnia i spiżarnia są na wyciągu (U); inne zawory wyciągowe (łazienki, WC) nieznane. **Nie obejmuje** salonu ani gabinetu (nawiew).
- Kuchnia daje skoki od gotowania, łazienki od wilgoci i prysznica.
- Kanały i miejsce centrali (np. nieogrzewane poddasze lub pomieszczenie techniczne) mogą zaniżać odczyt, więc względem pokoi ma on stały **offset**, który trzeba wyliczyć z danych (sekcja 4.2, test 4).
- Zalety: bez nowego sprzętu, bez baterii i z historią z okresu przed zmianą krzywej (sekcja 6, pkt 8).

## 2. Po co

Pompa nie ma realnego pomiaru temperatury w domu. Odniesienie „Water Out” działa tylko krzywą, a `Zone 1 room temperature` (`0x4203`) to stałe 20,0 °C, `Zone 2 room temperature` (`0x42D4`) to temperatura wody ([`catalog/zones.md`](catalog/zones.md)). Odniesienie „Indoor” odpada, bo wyłącza tryb Auto z krzywą pogodową ([`NASTAWY.md`](NASTAWY.md), sekcja 2.2). **Czujniki i odczyt z rekuperatora w HA są więc jedyną drogą do sprzężenia zwrotnego bez rezygnacji z krzywej.** Zamykają te luki:

| Luka w `NASTAWY.md` | Co dają czujniki |
|---|---|
| Sekcja 6.1: cel „stała temperatura” (22 °C ± 0,5 K) jest niemierzalny | Pomiar parteru i poddasza |
| Sekcja 9, pkt 2: **gdzie** jest za ciepło lub za zimno | Odpowiedź parter / poddasze, osobno dla zakresów temperatury zewnętrznej |
| Sekcja 6.3: korekta przesunięcia temperaturą pokojową (propozycja) | Wejście regulacji |
| Sekcja 7: chłodzenie wymaga czujnika poddasza (próg 25,5 °C) | `climate_05`, `climate_06` |
| Sekcja 9, pkt 9: zakres poniżej 0 °C bez pomiarów | Pomiar w pierwszych mrozach |
| Sekcja 9, pkt 12: czy przesunięcie rusza obie krzywe | Odpowiedź parteru i poddasza na jednorazowy test przesunięcia (sekcja 4.3) |
| Brak jakiegokolwiek punktu odniesienia sprzed v3.1: czujniki pokojowe mają dane dopiero od 07.12.2026 | `sensor.comfoairq_inside_temperature` ma historię z okresu, gdy krzywa była dobra (do 10.11), fabryczna i za ciepła (03–05.12) oraz v3.1; daje analizę wsteczną (sekcja 6, pkt 8), o ile integracja zbierała dane [W] |

## 3. Jak czytać poszczególne czujniki [W]

Podział ma sens także z powodów hydraulicznych: parter odpowiada krzywej WL1 (FSV 2021/2022), poddasze krzywej WL2 (FSV 2031/2032). Poddasze ma własną nastawę na klimakonwektorach i reguluje się samo, o ile woda ma co najmniej 30 °C (sekcje 4 i 5.1 `NASTAWY.md`); parter nie ma regulacji pokojowej, więc to on najbardziej potrzebuje korekty z zewnątrz.

| Czujnik | Co mierzy i co go zakłóca | Rola |
|---|---|---|
| `climate_02` Kitchen | Powietrze przy wyciągu. Gotowanie i sprzęty dają krótkie skoki zysków | Wejście regulacji parteru, po wygładzeniu (średnia z 6 h) |
| `climate_03` Living Room | **Nawiew:** czujnik w strumieniu powietrza po rekuperatorze pokazuje zimą mniej niż temperatura pokoju. Słońce przez okna | Wejście regulacji parteru, **dopiero po teście nawiewu** (sekcja 4.2) |
| `7B1F` Gabinet | **Nawiew**, jak w salonie: ryzyko odczytu strumienia po rekuperatorze. Ma też wilgotność | Wejście regulacji parteru, **dopiero po teście nawiewu** (sekcja 4.2) |
| `climate_04` Pantry | Brak podłogówki i własnego źródła ciepła; temperatura wynika z przepływu powietrza i ścian | **Tylko diagnostyka** (tło domu). Nie wchodzi do średniej regulacji: zimna spiżarnia zawyżałaby przesunięcie w mrozie |
| `climate_05` Bathroom | Klimakonwektor; wilgoć i prysznic dają krótkie skoki | Wejście poddasza po wygładzeniu; pomocniczo względem `climate_06` |
| `climate_06` Children bedroom | Klimakonwektor | Główne wejście poddasza |
| `sensor.comfoairq_inside_temperature` | Temperatura powietrza **wyciąganego** w centrali (sekcja 1.1): średnia z punktów wyciągu plus offset od kanałów i miejsca centrali | Kontrola krzyżowa czujników; **wejście zapasowe** dopiero po wyliczeniu offsetu; podstawa analizy wstecznej |

## 4. Faza 1 (v3.1): tylko pomiar [W]

**Zasada:** w v3.1 żadna automatyzacja nie korzysta z czujników. Nastawy zmienia się wyłącznie ręcznie według sekcji 6.2 `NASTAWY.md` (jedna rzecz naraz, 2–3 doby obserwacji), a czujniki służą do oceny skutku.

### 4.1 Co zbierać w HA (historia co najmniej 14 dób)

- Sześć czujników pokojowych i `sensor.comfoairq_inside_temperature` (sekcja 1); sprawdź, że recorder ich nie wyklucza.
- Z rekuperatora dodatkowo temperaturę nawiewu (integracja zwykle wystawia też temperatury zewnętrzną, nawiewu i wywiewu; dokładne nazwy encji do sprawdzenia w HA): potrzebna do testu nawiewu w sekcji 4.2 [W].
- Z pompy (nazwy encji z `samsung_hvac.yaml`): `Outdoor temperature`, `Water law target flow temperature`, `Mixing valve temperature`, `Water Outlet Zone 1` i `Zone 2`, `Flow temperature`, `Heating Curve Shift`, `Heating Status`, `Compressor Running`, `Operation mode`.
- Zapisuj datę i godzinę każdej ręcznej zmiany nastawy (z sekcji 10 `NASTAWY.md`), bo bez tego danych nie da się zinterpretować.

### 4.2 Kontrola czujników przed zaufaniem im (pierwsze 2–3 doby)

1. **Offsety względne.** Nocą (np. 02:00–05:00), gdy dom jest wyrównany, różnica między pokojami tej samej kondygnacji powyżej 0,5 K to offset czujnika. Zapisz go w tabeli w sekcji 1. Spiżarni nie korygujemy: ma być chłodniejsza.
2. **Test nawiewu (`climate_03` i `7B1F`).** Jeśli różnica „czujnik w nawiewie − kuchnia” zależy od temperatury zewnętrznej (większa w mrozie) albo odczyt podąża za temperaturą nawiewu z rekuperatora, czujnik łapie strumień nawiewu. Przesuń go poza strumień albo wyłącz z regulacji. Salon i gabinet testuj osobno: jeden może być dobrze zamontowany, drugi nie.
3. **Test klimakonwektorów (`climate_05`, `climate_06`).** Jeśli odczyt skacze razem z włączaniem wentylatora (cykl 4 min pracy / 10 min przerwy, V s. 25), czujnik leży w strumieniu klimakonwektora i będzie zaniżał lub zawyżał wynik.
4. **Rekuperator jako odniesienie (`inside`).** Nocą porównaj `sensor.comfoairq_inside_temperature` z pomieszczeniami wyciągowymi (kuchnia, spiżarnia, a jeśli łazienka ma wyciąg, to `climate_05`). Różnica stała w czasie to offset kanałów: zapisz go w sekcji 1.1. Różnica zależna od temperatury zewnętrznej oznacza straty w kanałach lub centralę w nieogrzewanej przestrzeni. Zgodność z odczytem „extract” w aplikacji Zehnder potwierdza, co mierzy ta encja (sekcja 1.1).

### 4.3 Kiedy kończy się faza 1

Po co najmniej 14 dobach danych, w tym najlepiej co najmniej 3 dobach ze średnią dobową poniżej 0 °C i 3 dobach z zakresu +5…+12 °C [W: progi propozycją]. Jeśli pogoda nie da któregoś zakresu, decyzja dotyczy tylko zmierzonego zakresu.

Opcjonalnie, po 2–3 dobach obserwacji planu v3.1 (czyli po 08.12.2026): jednorazowy test zmiany `Heating Curve Shift` o 1 K z zapisem czasu. Odpowiada na pytania z sekcji 9, pkt 12 (czy przesunięcie rusza `0x427F` i `0x428C`) oraz na to, jak szybko reagują pokoje (sekcja 6, pkt 3).

## 5. Kandydaci na reguły dla v3.2 / v4 [W]

Propozycja podziału wersji: **v3.x** = zmiany nastaw lub automatyzacje w HA na encjach, które już są w `samsung_hvac.yaml` (bez nowego firmware); **v4** = nowe encje sterujące w `samsung_hvac.yaml` (zapis FSV przez NASA), czyli zmiana firmware, katalogu i `MIGRATION.md`.

| Wariant | Co robi | Wejście → wyjście | Zmiana w YAML | Wersja |
|---|---|---|---|---|
| **0. Analiza offline** | Z danych fazy 1 wylicza, gdzie krzywa jest za ciepła lub za zimna, i daje nowe wartości FSV do ręcznego wpisania (sekcja 6.2 `NASTAWY.md`) | pokoje, temp. zewn. → ręczna zmiana FSV 2021/2022/2031/2032 | nie | zawsze, bez ryzyka |
| **A. Automatyka przesunięcia** | Rozwija sekcję 6.3 `NASTAWY.md`: co 6 h ±0,5 K, zakres −2…+2, utrwalanie po tygodniu po jednej stronie | średnia z `climate_02`, `climate_03` i `7B1F` (6 h; spiżarnia nie liczy się; czujniki w nawiewie po teście z sekcji 4.2); zapasowo `inside` z offsetem → `Heating Curve Shift` (`0x4248`, `number` już w YAML) | nie | **v3.2** |
| **B. Dwa kanały** | Parter koryguje krzywą WL1 (FSV 2021/2022), poddasze krzywą WL2 (FSV 2031/2032) osobno. Ma sens, jeśli dane pokażą, że wspólne przesunięcie nie wystarcza (parter i poddasze błądzą w różne strony) | `climate_02/03` → WL1, `climate_05/06` → WL2 | **tak**: FSV z sekcji 8 `NASTAWY.md`; zapis przez NASA nie był testowany na tej jednostce | **v4** |
| **C. Chłodzenie** | `Operation mode` Cool / Auto wg temperatury poddasza (sekcja 7 `NASTAWY.md`: powyżej 25,5 °C przez 30 min i temp. zewn. powyżej 18 °C) | średnia z `climate_05`, `climate_06` → `Operation mode` (`0x4001`) | nie | sezon 2027, osobno |

Odrzucone: odniesienie „Indoor” pompy (sekcja 2.2 `NASTAWY.md`).

**Zasady bezpieczeństwa każdej automatyzacji** [W]:

- Brak danych z czujnika dłużej niż 1 h, lub mniej niż dwa czujniki dostępne: **nic nie zmieniaj** (stan awaryjny to ostatnia nastawa, nie skok). Wejście zapasowe `inside` z rekuperatora tylko za zgodą właściciela.
- Wejście zawsze z co najmniej dwóch czujników (średnia lub mediana), nigdy z jednego.
- Twarde granice: przesunięcie −2…+2 K, krok ±0,5 K, nie częściej niż co okres wynikający z danych (6 h to zgadnięta wartość z sekcji 6.3; sekcja 6, pkt 3 ją zweryfikuje).
- Ręczna zmiana przesunięcia lub FSV przez właściciela wstrzymuje automatykę na 24 h.
- Każda zmiana zapisana z wartościami czujników (dziennik HA), żeby dało się ją wpisać do sekcji 10 `NASTAWY.md`.
- **FSV nie zapisujemy w pętli** (trwałe w pamięci jednostki, sekcja 8 `NASTAWY.md`); wariant B zmienia FSV rzadko, za zgodą właściciela, a bieżącą korektę zostawia przesunięciu.

## 6. Analiza danych po fazie 1 (protokół) [W]

1. **Rozkład temperatury każdego pokoju:** mediana, 10. i 90. percentyl, odsetek czasu w 21,5–22,5 °C, łącznie i w przedziałach temp. zewn. (poniżej −5; −5…0; 0…+5; +5…+10; powyżej +10 °C). Mapuje się to wprost na tabelę objawów w sekcji 6.2 `NASTAWY.md`.
2. **Różnica parter − poddasze** w funkcji temp. zewn.: który obieg i który koniec krzywej poprawiać (sekcja 9, pkt 2).
3. **Odpowiedź na zmianę przesunięcia** (jeśli był test z sekcji 4.3): opóźnienie i stała czasowa parteru wyznaczają minimalny okres pętli; porównanie `0x427F` i `0x428C` rozstrzyga, czy przesunięcie rusza obie krzywe.
4. **Poddasze przy łagodnej pogodzie:** temperatura `climate_05/06` wobec `Water Outlet Zone 2` przy +4…+8 °C. Jeśli poddasze marznie przy wodzie poniżej 30 °C (wentylator stoi), poprawia się FSV 2032, nie przesunięcie.
5. **Zyski:** wzrost temperatury salonu i kuchni w dzień przy niezmienionej wodzie: próg i opóźnienie reakcji na słońce, gości, gotowanie.
6. **Spiżarnia jako tło:** różnica „salon − spiżarnia” wobec temp. zewn.
7. **Koszt i żywotność** nie mogą się pogorszyć: starty sprężarki na dobę, COP dobowy, czas pracy grzałki (sekcja 6.1 `NASTAWY.md`).
8. **Analiza wsteczna z rekuperatora** (nie czeka na 14 dób z pokoi): eksport `sensor.comfoairq_inside_temperature` razem z `Outdoor temperature`, `Water law target flow temperature` i `Heating Curve Shift` za okres od października. Pokazuje, jakiej wartości `inside` odpowiadała dobra dawna krzywa (do 10.11), a jakiej fabryczna, za ciepła (03–05.12) i v3.1. To jedyny punkt odniesienia sprzed czujników pokojowych. Warunek: integracja zbierała dane w tym okresie, a `inside` ma stały offset względem pokoi (sekcja 4.2, test 4) [W].

**Kryteria sukcesu automatyki** [W: progi do ustalenia przez właściciela]:

- Średnia temperatura parteru (`climate_02`, `climate_03`, `7B1F`) 22 °C ± 0,5 K w co najmniej 90 % czasu; poddasza (`climate_05`, `climate_06`) tak samo.
- Brak widocznego trendu temperatury w pokojach względem temperatury zewnętrznej.
- Przesunięcie zostaje w granicach ±2 K i nie wymaga co tydzień utrwalania w FSV (krzywa jest trafiona).
- Starty sprężarki i COP nie gorsze niż w v3.1 bez automatyki.

Wynik: wpis w sekcji 10 `NASTAWY.md` (data, wariant, powód) i decyzja, który wariant z sekcji 5 wdrożyć.

## 7. Do uzupełnienia przez właściciela

1. Dokładne `entity_id` temperatury (i wilgotności, jeśli jest) dla `climate_02…06` i `Temperature/Humidity Sensor 7B1F`; typ urządzenia (czujnik czy termostat) i interwał raportowania.
2. Montaż: wysokość, ściana zewnętrzna czy wewnętrzna, nasłonecznienie, **odległość od kratki nawiewu (salon, gabinet)**, od kratki wyciągu (kuchnia, spiżarnia) i od klimakonwektora (łazienka, pokój dziecięcy).
3. Czy „nastaw 22 stopnie” to nastawa na panelu klimakonwektora (V s. 25), czy cel w HA. Czy parter ma jakąkolwiek regulację pokojową (siłowniki pętli podłogówki, termostaty)? `NASTAWY.md` zakłada, że nie [W].
4. Czym jest `climate_01` (nie ma na liście) i czy to ten sam czujnik co `7B1F`.
5. Liczba klimakonwektorów w łazience i w pokoju dziecięcym (sekcja 9, pkt 5 `NASTAWY.md`).
6. Docelowa temperatura parteru, jeśli inna niż 22 °C (`NASTAWY.md`, sekcja 1).
7. Skąd brać dane do analizy (eksport historii z HA w CSV, jak przy eksportach z 10.11 i 05.12.2026).
8. Rekuperator: model i orientacja ComfoAir Q (350 / 450 / 600), gdzie stoi centrala (ogrzewane wnętrze czy poddasze lub pomieszczenie techniczne), które pomieszczenia mają zawory wyciągowe (kuchnia i spiżarnia są; łazienki, WC?), od kiedy integracja zapisuje dane w HA i jakie `entity_id` mają temperatury nawiewu, zewnętrzna i wywiewu. Czy aplikacja lub panel Zehnder pokazują temperaturę „extract” równą `inside` (sekcja 1.1).

## 8. Historia notatki

| Data | Zmiana |
|---|---|
| 07.12.2026 | Notatka założona. Właściciel dodaje czujniki `climate_02…06` w v3.1 (tylko pomiar); regulacja w v3.2 lub v4. Wariant i wersja jeszcze nie wybrane |
| 07.12.2026 (później) | Dodano szósty czujnik pokojowy (`Temperature/Humidity Sensor 7B1F`, gabinet, nawiew) i odczyt `sensor.comfoairq_inside_temperature` z rekuperatora (sekcja 1.1: wg opisów źródeł to temperatura powietrza wyciąganego w centrali [W]; strony źródłowe nie zostały pobrane). Nowe: test nawiewu dla dwóch czujników, test offsetu `inside`, analiza wsteczna (sekcja 6, pkt 8) |
