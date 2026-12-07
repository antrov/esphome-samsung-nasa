# Eksperyment: czujniki pokojowe – weryfikacja nastaw v3.1 i korekta w v3.2 / v4

> **Status (07.12.2026): w v3.1 czujniki tylko mierzą.** Właściciel dodaje sześć czujników temperatury w pomieszczeniach i korzysta z odczytu temperatury wewnętrznej z rekuperatora (sekcja 1). Nastawy z [`NASTAWY.md`](NASTAWY.md), sekcja 5, zostają bez zmian. **Cel:** na podstawie tych pomiarów sprawdzić, czy nastawy v3.1 trafiają (sekcja 3), i poprawić je w **kolejnej wersji, v3.2 lub v4** (sekcja 6). Wersja i zakres korekty nie są jeszcze wybrane. Wszystko oznaczone **[W]** jest wnioskiem lub propozycją do decyzji właściciela.

Legenda źródeł jak w [`NASTAWY.md`](NASTAWY.md): **U** – dane właściciela · **M** – instrukcja Samsunga · **V** – instrukcja Purmo Vido S2 · **W** – wniosek lub propozycja, do potwierdzenia. Zakładam, że czujniki są encjami Home Assistanta (tak zakłada sekcja 6.1 `NASTAWY.md`), a **nie** częścią `samsung_hvac.yaml`, więc nie mają wierszy w [`catalog/`](catalog/README.md). Jeśli trafią do YAML, obowiązuje reguła katalogu z [`AGENTS.md`](AGENTS.md).

## 1. Czujniki [U, 07.12.2026]

| ID (jak podał właściciel) | Pomieszczenie | Kondygnacja | Ogrzewanie | Powietrze | Strefa pompy | Nastawa |
|---|---|---|---|---|---|---|
| `climate_02` | Kitchen | parter | podłogówka | **wyciąg** | 1 (WL1, zawór mieszający) | brak danych |
| `climate_03` | Living Room | parter | podłogówka | **nawiew** | 1 (WL1) | brak danych |
| `Temperature/Humidity Sensor 7B1F` | Gabinet | parter | podłogówka | **nawiew** | 1 (WL1) | brak danych |
| `climate_04` | Pantry | parter | **brak podłogówki** | **wyciąg** | poza obiegiem | brak danych |
| `climate_05` | Bathroom | poddasze | klimakonwektor | brak danych | 2 (WL2) | 22 °C |
| `climate_06` | Children bedroom | poddasze | klimakonwektor | brak danych | 2 (WL2) | 22 °C |

- Strefę pompy przypisano z sekcji 2.2 [`NASTAWY.md`](NASTAWY.md): parter = strefa 1 (podłogówka), poddasze = strefa 2 (klimakonwektory Vido S2).
- „Nastawa 22 °C” na poddaszu rozumiem jako nastawę klimakonwektora (V s. 25), nie cel w HA.
- Nazwa „Temperature/Humidity Sensor 7B1F” wskazuje, że ten czujnik mierzy też wilgotność; u pozostałych nie wiadomo.

### 1.1 `sensor.comfoairq_inside_temperature` – rekuperator Zehnder ComfoAir Q [U, 07.12.2026]

Odczyt „Inside temperature” z centrali wentylacyjnej przez integrację z HA (pełne `entity_id` podał właściciel). To nie czujnik pokojowy, tylko odczyt z urządzenia.

**Co mierzy [W].** Przewodnik do integracji z HA opisuje, że Zehnder nazywa „extract” powietrze zasysane z pomieszczeń, a HA „inside” ([przewodnik](https://github.com/hbhrugubanda/zehnder-hrv-ha-guide)). Instrukcja serwisowa Zehnder umieszcza czujnik powietrza wywiewanego (ETA) w górnej części centrali ([instrukcja serwisowa](https://zehnderamerica.com/wp-content/uploads/2024/08/ComfoAir_Q_Service_Zehnder-America_EN_2022.05.18.pdf)). Wniosek: **temperatura powietrza wyciąganego, zmierzona w centrali**, czyli po przejściu kanałami z punktów wyciągu. Oba źródła znam tylko z opisów wyszukiwarki (07.12.2026): pobranie stron zablokowała sieć środowiska, więc nie zostały przeczytane w całości. Potwierdzi to porównanie z odczytem „extract” w aplikacji lub na panelu Zehnder.

**Jak go używać [W]:** jako odczyt pomocniczy, który uśrednia koniec ścieżki powietrza (sekcja 2). Ma stały offset względem pokoi (kanały, miejsce centrali), który wylicza się z danych (sekcja 4, test 3). Nie jest temperaturą salonu.

## 2. Przepływ powietrza i jak czytać czujniki

**Kierunek przepływu [W z danych U].** Nawiew jest w salonie i gabinecie, wyciąg w kuchni i spiżarni. Powietrze idzie więc z pomieszczeń z nawiewem przez parter (przejścia, szczeliny pod drzwiami) do pomieszczeń z wyciągiem. Układ pomieszczeń i drzwi nie jest znany. Dla poddasza brak danych o nawiewie i wyciągu.

Z tego wynika [W]:

- **Salon i gabinet są na początku ścieżki.** Świeże powietrze po rekuperatorze jest zimą chłodniejsze od pokoju, więc te czujniki pokazują dolną granicę parteru. Czujnik w samym strumieniu zaniża odczyt.
- **Kuchnia i spiżarnia są na końcu ścieżki.** Powietrze zebrało po drodze ciepło z pokoi i podłogi, więc te odczyty są wyższe, niż wynikałoby z bilansu ciepła tych pomieszczeń. Spodziewana kolejność zimą: nawiew ≤ środek ≤ wyciąg. To własność wentylacji, nie błąd krzywej: różnica salon − kuchnia nie uzasadnia sama w sobie zmiany FSV 2021 ani 2022.
- **Ciepło z kuchni wychodzi z wyciągiem** i nie ogrzewa salonu. Skoki od gotowania nie świadczą o przegrzaniu domu, a kuchnia nie mówi nic o zyskach w salonie.
- **Spiżarnia** nie ma własnego ogrzewania, tylko powietrze przepływające z domu. To pomiar końca ścieżki, nie niezależne „tło”.
- **`inside` z rekuperatora** uśrednia koniec ścieżki (kuchnia, spiżarnia, może łazienki). Nie obejmuje salonu ani gabinetu.

| Czujnik | Co go zakłóca | Rola |
|---|---|---|
| `climate_03` Living Room | Strumień nawiewu; słońce przez okna | Główny punkt oceny parteru, po sprawdzeniu montażu (sekcja 4, test 2) |
| `7B1F` Gabinet | Strumień nawiewu | Jak salon; drugi punkt początku ścieżki |
| `climate_02` Kitchen | Gotowanie i sprzęty (skoki), koniec ścieżki | Kontrola końca ścieżki, po wygładzeniu (średnia z 6 h) |
| `climate_04` Pantry | Koniec ścieżki, brak ogrzewania | Tylko diagnostyka; nie wchodzi do średniej strefy |
| `climate_05` Bathroom | Klimakonwektor; wilgoć i prysznic dają krótkie skoki | Poddasze, pomocniczo względem `climate_06` |
| `climate_06` Children bedroom | Klimakonwektor | Główne wejście poddasza |
| `inside` (rekuperator) | Kanały, miejsce centrali; mieszanina punktów wyciągu | Kontrola krzyżowa po wyliczeniu offsetu |

Poddasze ma własną nastawę na klimakonwektorach i reguluje się samo, o ile woda ma co najmniej 30 °C (sekcje 4 i 5.1 `NASTAWY.md`); parter nie ma regulacji pokojowej [W]. Dlatego krzywa WL1 (parter) jest dokładniejszym celem oceny niż WL2.

## 3. Weryfikacja nastaw v3.1: co mówią czujniki

Czujniki sprawdzają **tylko nastawy, które wpływają na temperaturę pomieszczeń**. Nastawy CWU i limity (FSV 1031, 1051, 3021, 3025, 3032, 3041, `Hot Water Target Temperature`) oceniają pomiary z sekcji 6.1 `NASTAWY.md`: energia, grzałka, starty sprężarki. Korekty w ostatniej kolumnie pochodzą z tabeli objawów w sekcji 6.2 `NASTAWY.md`; pozycje oznaczone [W] są dodatkiem tej notatki.

Ocena zawsze **w przedziałach temperatury zewnętrznej** (poniżej −5; −5…0; 0…+5; +5…+10; powyżej +10 °C), bo każda nastawa działa w innym zakresie. Wartość zadana: 22 °C, średnia strefy (sekcja 5).

| Nastawa v3.1 | Czujniki | Przedział zewn. | Wynik → możliwa korekta |
|---|---|---|---|
| FSV 2011 = −20, FSV 2021 = 36 (WL1, zimny koniec) | `climate_03`, `7B1F` (+ kuchnia) | poniżej −5 °C | Za zimno: FSV 2021 +1…+2. Za ciepło poniżej −10 °C: FSV 2021 −1…−2 (WL1 leży tam ok. 1,6 K nad modelem) |
| FSV 2022 = 25 (WL1, ciepły koniec), FSV 1032 = 25 | jak wyżej | +5…+12 °C | Za ciepło lub za zimno: FSV 2022 ±1 (minimum 25; niżej obniż też FSV 1032) |
| FSV 4041 = 2 i zawór mieszający | Parter + `Mixing valve temperature` (`0x428C`) | każdy | Parter zimny, a `0x428C` dochodzi do celu (29,7 − 0,31·T): winna krzywa (FSV 2021 / 2022). Parter zimny, a `0x428C` nie dochodzi: winien zawór (FSV 4044–4046, sekcja 9, pkt 1 `NASTAWY.md`) |
| FSV 2031 = 41 (WL2, zimny koniec) | `climate_05`, `climate_06` | poniżej −5 °C | Za zimno: najpierw wyższy bieg wentylatora klimakonwektora, potem FSV 2031 +2 |
| FSV 2032 = 27 (WL2, ciepły koniec) | `climate_05`, `climate_06` | +5…+10 °C | Za zimno, wentylator stoi, miga symbol grzania: FSV 2032 +3 (do 30). Za ciepło: najpierw panel i przełącznik DIP B (V s. 25), potem FSV 2031 / 2032 −1 [W] |
| Przesunięcie = 0 | Parter i poddasze razem | każdy | Błąd tego samego znaku w całym zakresie i na obu kondygnacjach: przesunięcie ±1, potem utrwal w FSV 2021, 2022, 2031, 2032. Dopiero test z sekcji 4.3 rozstrzyga, czy przesunięcie rusza obie krzywe (sekcja 9, pkt 12) |
| FSV 4013 = 18 | Parter, `Heating Status` | 14…18 °C | Parter spada poniżej 21,5 °C po wyłączeniu grzania: FSV 4013 w górę. Sprzeczne z taktowaniem sprężarki (6.2 `NASTAWY.md` zaleca 16), więc rozstrzyga właściciel [W] |
| Słońce, goście, gotowanie | Salon (słońce), kuchnia | pogodne dni | Nie sprawa krzywej (6.2 `NASTAWY.md`); do rozważenia opcjonalna automatyka (sekcja 6) |

**Chłodzenie (sezon 2027).** `climate_05` i `climate_06` w trybie Cool pokażą, czy nastawa wody strefy 2 (17–18 °C) wystarcza oraz czy ma sens FSV 1011 / 1012 / 2072 (sekcja 7 `NASTAWY.md`; sekcja 9, pkt 10). Zimą nie ma czego sprawdzać.

**Zasada zmian:** jedna rzecz naraz, 2–3 doby obserwacji przy podobnej temperaturze zewnętrznej, wynik do sekcji 10 `NASTAWY.md` (6.2 `NASTAWY.md`). Czujniki pozwalają ocenić skutek, ale nie skracają czasu reakcji podłogówki, która jest rzędu godzin.

## 4. Dane i kontrola czujników (faza v3.1)

**Zasada:** w v3.1 żadna automatyzacja nie korzysta z czujników. Nastawy zmienia się wyłącznie ręcznie według sekcji 6.2 `NASTAWY.md`, a czujniki służą do oceny skutku.

### 4.1 Co zbierać w HA (historia co najmniej 14 dób)

- Sześć czujników pokojowych i `sensor.comfoairq_inside_temperature`; sprawdź, że recorder ich nie wyklucza. Temperaturę nawiewu z rekuperatora dodaj, jeśli integracja ją wystawia.
- Z pompy (nazwy encji z `samsung_hvac.yaml`): `Outdoor temperature`, `Water law target flow temperature`, `Mixing valve temperature`, `Water Outlet Zone 1` i `Zone 2`, `Flow temperature`, `Heating Curve Shift`, `Heating Status`, `Compressor Running`, `Operation mode`.
- Datę i godzinę każdej ręcznej zmiany nastawy (sekcja 10 `NASTAWY.md`). Bez tego danych nie da się zinterpretować.

**Kiedy faza się kończy:** po co najmniej 14 dobach danych, najlepiej z co najmniej 3 dobami o średniej dobowej poniżej 0 °C i 3 dobami z zakresu +5…+12 °C [W: progi propozycją]. Jeśli pogoda nie da któregoś zakresu, wniosek dotyczy tylko zmierzonego zakresu.

### 4.2 Kontrola czujników przed zaufaniem im (pierwsze 2–3 doby) [W]

1. **Offsety względne.** Nocą (np. 02:00–05:00), gdy dom jest wyrównany, różnica między pokojami tej samej kondygnacji powyżej 0,5 K to offset czujnika albo gradient ścieżki powietrza (sekcja 2). Pokoje z nawiewem porównuj z pokojami z nawiewem, wyciąg z wyciągiem. Spiżarni nie korygujemy.
2. **Strumień nawiewu (`climate_03`, `7B1F`).** Jeśli czujnik pokazuje wyraźnie mniej niż reszta pokoju albo jego odczyt szybko faluje razem z pracą wentylacji, leży w strumieniu. Najpewniejszy test: przesuń go na dobę 1–2 m od kratki i porównaj. Salon i gabinet testuj osobno.
3. **Odczyt `inside`.** Nocą porównaj go z kuchnią i spiżarnią. Różnica stała w czasie to offset kanałów (zapisz go tutaj); różnica zależna od temperatury zewnętrznej oznacza straty w kanałach lub centralę w nieogrzewanej przestrzeni.
4. **Klimakonwektory (`climate_05`, `climate_06`).** Jeśli odczyt skacze razem z włączaniem wentylatora (cykl 4 min pracy / 10 min przerwy, V s. 25), czujnik leży w strumieniu klimakonwektora.

### 4.3 Opcjonalny test przesunięcia

Po 2–3 dobach obserwacji planu v3.1 (czyli po 08.12.2026): jednorazowa zmiana `Heating Curve Shift` o 1 K z zapisem czasu. Odpowiada na sekcję 9, pkt 12 (czy przesunięcie rusza `0x427F` i `0x428C`) oraz pokazuje, jak szybko reagują pokoje.

## 5. Ocena po fazie 1

**Metryki** [W]: dla każdego pokoju i dla średnich stref (parter: salon, gabinet, kuchnia; poddasze: `climate_05`, `climate_06`) w każdym przedziale temperatury zewnętrznej: mediana, 10. i 90. percentyl, odsetek czasu w 21,5–22,5 °C. Dodatkowo różnica parter − poddasze w funkcji temperatury zewnętrznej (sekcja 9, pkt 2 `NASTAWY.md`: **gdzie** jest za ciepło) oraz koszt i żywotność z sekcji 6.1 `NASTAWY.md` (starty sprężarki, COP dobowy, czas pracy grzałki), które nie mogą się pogorszyć po korekcie.

**Kryteria trafienia nastaw** [W: progi do ustalenia przez właściciela]:

- Średnia strefy 22 °C ± 0,5 K w co najmniej 90 % czasu, osobno dla parteru i poddasza. Rozrzut między pokojami jest informacją, nie kryterium (sekcja 2).
- Brak widocznego trendu średniej strefy względem temperatury zewnętrznej.
- Przesunięcie zostaje 0 i nie trzeba go utrwalać w FSV.

**Wynik:** wpis w sekcji 10 `NASTAWY.md` (data, co zmierzono, decyzja) i lista korekt do v3.2 lub v4.

## 6. Korekta w v3.2 / v4

**Rdzeń (każda wersja):** nowe wartości FSV z tabeli w sekcji 3, wpisane ręcznie na sterowniku, jak przy wdrożeniu v3.1. Aktualizacja sekcji 5 i 10 `NASTAWY.md`.

**Propozycja podziału wersji** [W]: **v3.2** = korekta wartości FSV lub przesunięcia (bez zmian w firmware); **v4** = coś większego: automatyka albo zapis FSV przez NASA (nowe encje w `samsung_hvac.yaml`, zmiana katalogu i `MIGRATION.md`).

**Opcjonalnie, tylko jeśli właściciel zechce** (nie zatwierdzone):

- **Automatyka przesunięcia** (propozycja w sekcji 6.3 `NASTAWY.md`): wejście z średniej salonu i gabinetu, ewentualnie z kuchnią po wygładzeniu; `inside` zapasowo, z offsetem, tylko za zgodą właściciela. Wyjście `Heating Curve Shift` (`0x4248`, `number` już w YAML).
- **Dwa kanały** (parter koryguje WL1, poddasze WL2 przez zapis FSV): ma sens tylko, jeśli dane pokażą, że parter i poddasze błądzą w różne strony; wymaga encji FSV z sekcji 8 `NASTAWY.md`, a zapis przez NASA nie był testowany na tej jednostce.
- **Chłodzenie** (`Operation mode` Cool / Auto wg temperatury poddasza, sekcja 7 `NASTAWY.md`): sezon 2027.

Zasady bezpieczeństwa każdej automatyzacji [W]: brak danych z czujnika dłużej niż 1 h albo mniej niż dwa czujniki dostępne – nic nie zmieniaj; wejście zawsze z co najmniej dwóch czujników; przesunięcie w granicach −2…+2 K; ręczna zmiana przez właściciela wstrzymuje automatykę na 24 h; **FSV nie zapisujemy w pętli** (trwałe w pamięci jednostki).

## 7. Do potwierdzenia (nie blokuje zbierania danych)

1. Czy „nastaw 22 stopnie” to nastawa na panelu klimakonwektora (V s. 25), czy cel w HA.
2. Czy parter ma jakąkolwiek regulację pokojową (siłowniki pętli podłogówki, termostaty). `NASTAWY.md` zakłada, że nie [W]; od tego zależy sens sekcji 2 i 6.
3. Czy `inside` w HA równa się temperaturze „extract” w aplikacji lub na panelu Zehnder (sekcja 1.1).
4. Miejsce czujników względem kratek (gdy będzie okazja; test z sekcji 4.2 i tak to sprawdzi).

## 8. Historia notatki

| Data | Zmiana |
|---|---|
| 07.12.2026 | Notatka założona. Czujniki `climate_02…06` w v3.1 (tylko pomiar) |
| 07.12.2026 (później) | Dodano gabinet (`Temperature/Humidity Sensor 7B1F`, nawiew) i odczyt `sensor.comfoairq_inside_temperature` z rekuperatora (wg opisów źródeł temperatura powietrza wyciąganego w centrali [W]; strony źródłowe nie zostały pobrane) |
| 07.12.2026 (później) | Przebudowa wg wskazówki właściciela: punkty nawiewu i wyciągu służą do określenia **kierunku przepływu powietrza** (sekcja 2), cel to **weryfikacja nastaw v3.1 i ich korekta** (sekcje 3 i 6), automatyka tylko jako opcja. Usunięto analizę wsteczną i pytania o rekuperator, które nie były potrzebne |
