# Pompa ciepła Samsung EHS: dane dla serwisu (stan 14.12.2026)

**Zgłoszenie:** od naprawy gwarancyjnej w listopadzie 2026 sprawność ogrzewania jest o ok. 20–25 % niższa niż przed awarią, przy tej samej pogodzie, temperaturze wody i obrotach sprężarki. Gaz tłoczony ze sprężarki ma temperaturę skraplania, czyli prawie nie ma przegrzania tłoczenia. Podejrzewamy pracę sprężarki na mokro: za dużo czynnika albo zawór rozprężny EEV lub jego sterowanie. To hipoteza; prosimy o pomiar.

Dane pochodzą z magistrali NASA jednostek, odczytywanej przez moduł ESPHome i zapisywanej w Home Assistant. Kody w nawiasach (np. `0x820A`) to numery komunikatów NASA. Tagi źródeł i pełna analiza: [`2026-12-14-tydzien-1.md`](2026-12-14-tydzien-1.md), sekcje 5.5–5.9.

## 1. Urządzenie

| | |
|---|---|
| Jednostka zewnętrzna | **AE060RXEDEG** (split, R32; ładunek fabryczny według ulotki ok. 1,2 kg, przeliczony z 0,81 t CO₂e, do sprawdzenia na tabliczce) |
| Jednostka wewnętrzna (hydro) | **AE090RNYDEG**, wymiennik płytowy (skraplacz w grzaniu) w jednostce hydro |
| Zasobnik CWU | **bez grzałki elektrycznej** |
| Zakup | 28.02.2022 |
| Odbiorniki | podłogówka (strefa 1, przez zawór mieszający) i klimakonwektory (strefa 2); krzywa grzewcza, zasilanie ok. 31 °C przy 0 °C |

## 2. Historia napraw

| Kiedy | Co |
|---|---|
| 21–28.09.2026 | Zacinał się zawór 4-drożny: **wymiana zaworu 4-drożnego** (DB96-24719A). Pierwsze otwarcie i napełnienie obiegu |
| 07–10.11.2026 | Awaria: brak ciśnienia na tłoczeniu, błędy 416, 462, 464; sprężarka stanęła 10.11 |
| ok. 24.11.2026 (protokół z 17.11) | **Wymiana sprężarki** (UB4TN8200FE4) i **ponownie zaworu 4-drożnego** (DB96-24719A), do tego części DB81, DB92 (dwie) i DB93 z drugiej strony protokołu. Drugie otwarcie i napełnienie obiegu w ciągu dwóch miesięcy |
| 25.11.2026 | Jednostka hydro: błędy E101 i E604, wymieniona część DB92 (najpewniej płytka) |
| od 03.12.2026 | Praca po naprawach. Od tego czasu jedyny błąd to E919: dezynfekcja zasobnika bez grzałki, sprawa nastaw, nie obiegu |

Ilości czynnika po napełnieniu nie podaje żaden protokół.

## 3. Objaw w liczbach: przed awarią i po naprawie, w tych samych warunkach

Średnie godzinowe z godzin samego ogrzewania (bez CWU i odszraniania), przed awarią 17.10–06.11.2026 i po naprawie 04–14.12.2026. „Tłoczenie − zasilanie” to temperatura gazu tłoczonego `0x820A` minus temperatura wody zasilającej `0x4238`. `0x4206` to czujnik czynnika na wymienniku płytowym w jednostce hydro.

| T zewn. | Okres | Zasilanie [°C] | Sprężarka [Hz] | COP | Ciepło na 1 Hz [W] | Tłoczenie − zasilanie [K] | Tłoczenie − `0x4206` [K] |
|---|---|---|---|---|---|---|---|
| −3…0 °C | przed awarią | 33,4 | 33 | **2,44** | 69 | **13,0** | 8,1 |
| −3…0 °C | po naprawie | 32,9 | 33 | **2,01** | 53 | **2,8** | 1,4 |
| 0…+3 °C | przed awarią | 33,9 | 26 | **2,73** | 84 | **17,5** | 10,6 |
| 0…+3 °C | po naprawie | 33,2 | 32 | **2,22** | 59 | **3,2** | 1,4 |
| +3…+6 °C | przed awarią | 34,3 | 23 | **2,86** | 91 | **17,4** | 10,1 |
| +3…+6 °C | po naprawie | 28,9 | 18 | **2,13** | 53 | **0,6** | −0,2 |

- To samo widać w każdym zakresie obrotów 15–50 Hz.
- Wylot wymiennika zewnętrznego `0x8218` był przed awarią 1–2 K poniżej temperatury powietrza, teraz ok. 0,5 K poniżej (przy +3…+6 °C nawet 1,4 K powyżej).
- **Ładowanie CWU (woda 39–42 °C) prawie bez zmian:** tłoczenie 11,2 K nad zasilaniem przed awarią i 11,7 K po naprawie. Problem widać głównie przy niskiej temperaturze wody.
- **Cel tłoczenia** `0x8223` (62–80 °C) nie był osiągany także przed awarią (16–25 K poniżej), więc sama luka do celu nie jest objawem. Objawem jest brak przegrzania i niższy COP.
- Odniesienie katalogowe zestawu (Heat Pump Keymark): **COP 4,92 przy A7/W35**.
- W stabilnej pracy w grudniu (minuty z co najmniej 8 min pracy sprężarki): tłoczenie mediana 32,4 °C przy celu ok. 66 °C i tylko 0,2–0,5 K nad `0x4206`.

## 4. Co już wykluczyliśmy

| Możliwa przyczyna | Dlaczego nie |
|---|---|
| Nastawy użytkownika (nowa krzywa 05.12) | Przed zmianą nastaw, 04–05.12, przy wodzie 39 °C: COP 1,64, tłoczenie 2,5 K nad zasilaniem. Po zmianie, przy wodzie 31 °C: COP 2,38, 3,1 K. Brak przegrzania był wcześniej, a niższa woda poprawiła COP. Żadna nastawa FSV nie steruje zaworem EEV ani celem tłoczenia |
| Czujnik tłoczenia na nowej sprężarce | Niezależny czujnik `0x4206` w jednostce hydro (innej niż naprawiana) pokazuje gaz tak samo chłodny |
| Zablokowany zawór EEV | Zapis z 14.12 (pkt 5): zawór przechodzi cały zakres 0–480 kroków |
| Częste starty sprężarki | 64 starty na dobę przed zmianą nastaw (05.12) i 55–68 po; w stanie ustalonym, bez startów, COP jest tak samo niski |
| Pompa obiegowa | FSV 4051 = 2 (maksimum 70 % zamiast fabrycznych 100 %; do 24.11 PWM dochodziło do 100 %, użytkownik tego nie zmieniał). Przepływ 19,7 L/min to nadal więcej niż ok. 17 L/min przy 6 kW i ΔT 5 K. Wpływ na COP oceniamy na kilka procent |
| Zasilanie elektryczne | 207–213 V w pracy, jednorazowo 195 V przy rozruchu (14.12) |

## 5. Zawór EEV1 (`0x8229`): pierwszy zapis, 14.12.2026

Odpytywany co minutę od 14.12 ok. 14:55. Temperatura zewnętrzna −2 °C, zasilanie 30–32 °C.

| Bieg | Minut | Sprężarka [Hz] | EEV1 [kroki] | Tłoczenie / cel [°C] | Tłoczenie − zasilanie [K] | Tłoczenie − `0x4206` [K] |
|---|---|---|---|---|---|---|
| 14:39–15:00, grzanie | 22 | 31 | 135 → 90 w ostatnich 5 min | 32,5 / 68,1 | 1,9 | 0,9 |
| 15:05–15:11, grzanie | 7 | 47 | 159 → 176 → 204 → 210 | 32,2 / 69,5 | 1,8 | 0,6 |
| 15:16–15:19, CWU | 4 | 45 | 159 → 176 → 189 → 206 | 40,2 / 80,0 | woda rośnie szybciej | 0,3 |

- **Sekwencja postoju i rozruchu:** przy postoju 480, przed rozruchem 0, rozruch od 150–159 kroków. To ta sama sekwencja co 08.10.2026, przed awarią (480 → 376 → 0 → 159 → 176 → 189 → 206).
- **Wylot wymiennika zewnętrznego `0x8218`** w czasie pracy waha się od −9,6 do +1,2 °C przy powietrzu −2 °C. Chwilami, do ok. 4 min, jest cieplejszy od powietrza.
- **Zawór jednostki hydro `0x4217`** ma cały czas 0; „EEV Step” na sterowniku też pokazuje 0.
- **Ograniczenie:** 24 minuty zapisu nie wystarczą, żeby ocenić zawór w długiej pracy. Do wizyty zbieramy dłuższy zapis i możemy go przekazać.

## 6. Prośba o pomiary i czynności

1. **Pomiar w stabilnym grzaniu:** co najmniej 30 min przy stałych obrotach; zanotować temperaturę zewnętrzną, zasilanie i Hz.
   - Ciśnienia ssania i tłoczenia.
   - Przegrzanie na ssaniu.
   - Dochłodzenie za wymiennikiem płytowym.
   - Temperatura tłoczenia.
2. **Ilość czynnika:** odzysk i zważenie, porównanie z tabliczką i z doładunkiem według długości instalacji; ponowne napełnienie na wagę.
3. **Zawór EEV:** cewka (rezystancja), pełne zamknięcie i otwarcie, czy przepływ odpowiada krokom.
4. **Czujniki jednostki zewnętrznej:** rezystancja i mocowanie czujnika tłoczenia, wylotu wymiennika (`0x8218`) i ssania.
5. **Płytki po wymianie (DB92):** czy przeniesiono EEPROM albo wpisano kod opcji dla AE060RXEDEG.
6. **Pompa obiegowa:** czy FSV 4051 = 2 ustawiono celowo przy naprawie jednostki hydro.

## 7. Pytania o naprawy

1. Ile czynnika napełniono 28.09 i ok. 24.11? Czy na wagę? Ile odzyskano przed każdą naprawą?
2. Jaka jest długość instalacji rurowej i ile doładowano ponad ładunek fabryczny?
3. Czy przy obu naprawach wymieniono filtr-osuszacz, lutowano w azocie i do jakiej próżni odpompowano?
4. Czy kod nowej sprężarki (UB4TN8200FE4) i nowe płytki zgadzają się z modelem AE060RXEDEG?
5. Co było pierwotną przyczyną awarii sprężarki 6 tygodni po wymianie zaworu 4-drożnego?

## 8. Po naprawie: jak sprawdzimy wynik

Z eksportu Home Assistant skryptami z tego repozytorium:

- [`tools/hp_period_compare.py`](../tools/hp_period_compare.py) liczy tabelę z punktu 3 dla nowego okresu.
- [`tools/room_sensor_report.py`](../tools/room_sensor_report.py) liczy COP w stanie ustalonym.

Oczekujemy:
- tłoczenia znów ok. 10–18 K nad zasilaniem przy ogrzewaniu;
- COP i ciepła na 1 Hz jak przed awarią przy tej samej temperaturze zewnętrznej.
