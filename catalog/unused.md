# Czego nie ma w YAML (kandydaci i ślepe zaułki)

Ten plik **nie opisuje używanych encji** – służy do decyzji, co jeszcze warto wystawić. Gdy dodasz któryś z poniższych komunikatów do `samsung_hvac.yaml`, **przenieś jego wiersz** do właściwego pliku tematycznego (zob. [`README.md`](README.md)) i uzupełnij pełny opis. Skrypt `tools/check_catalog.py` pilnuje, żeby ID nie występowało jednocześnie tutaj i w YAML.

Stan na 14.12.2026: wszystko, co ma tu znany sens, jest już w YAML. Do plików tematycznych przeniesiono wtedy wiersze `0x420C`, `0x4229`, `0x42CE` (FSV 3046), `0x82DB` i `0x800D` oraz całą dawną sekcję B (FSV z rejestru komponentu). Zostały komunikaty, których znaczenia nie udało się ustalić, martwe czujniki, kandydaci na pozycje zaworów rozprężnych, których jednostka może w ogóle nie wysyłać (B2), i ustawienia bez komunikatu NASA.

## A. Widziane na magistrali w logu 08.10.2026, bez encji

Kolumna „Nazwa NASA" to nazwa z listy kodów ([`samsung_nasa_protocol.md`](../samsung_nasa_protocol.md)); `??` znaczy, że nazwa nie jest znana. Interpretacje to hipotezy (**W**). Wiersze z adnotacją „usunięta z YAML" to encje świadomie wycofane, bo ten model nie dostarcza danych.

Ponowne sprawdzenie 14.12.2026 objęło, poza listą kodów i `NASA.pdf`, dwie inne listy od społeczności: pysamsungnasa 2.0.0a4 (PyPI; nazwy z NASA.ptc w `protocol/enum.py` i `protocol/factory/messages/*.py`) oraz EHS-Sentinel (`data/NasaRepository.yml` na GitHubie). Instrukcja MIM-E03EN tych komunikatów nie opisuje. Komunikat trafia do YAML, gdy wiadomo, co znaczy jego wartość; dla każdego niżej podano, czego brakuje i jak to ustalić. Log ESPHome pokazuje je przy `debug_log_undefined_messages: true` (ustawione w YAML).

| ID | Nazwa NASA | Wartości w logu | Uwagi i hipoteza |
|---|---|---|---|
| `0x4059`<br>IN | `ENUM_IN_??` (NASA.ptc wg pysamsungnasa: `ENUM_IN_LOUVER_HL_NOW_POS`) | 1 → 0 o 21:49:55 | Zmieniło się w tej samej sekundzie, gdy wyłączono strefę 1 (`0x4000`) i zawór 3-drożny poszedł na zbiornik. W NASA.ptc to bieżące położenie żaluzji klimatyzatora (0 dół, 1 góra) – funkcja jednostek powietrze-powietrze, która w pompie hydraulicznej nic nie znaczy, więc EHS używa tego numeru najpewniej do czegoś innego. Hipoteza: żądanie lub stan ogrzewania strefy 1. Do potwierdzenia testem: włączać i wyłączać strefę 1 przy strefie 2 w tle i patrzeć w log ESPHome. |
| `0x4211`<br>IN | `VAR_IN_CAPACITY_REQUEST` | 51 (bez zmian przez cały zapis) | Lista kodów: „kW, dzielenie przez 8,6" → 5,9 kW; EHS-Sentinel dzieli przez 8,5 → 6,0 kW. Wartość nie zmieniła się ani przy grzaniu stref, ani przy ładowaniu CWU, ani przy starcie sprężarki, więc to raczej znamionowa wydajność jednostki niż bieżące zapotrzebowanie (wcześniejsza hipoteza „zapotrzebowanie na moc" jest mało prawdopodobna). Do ustalenia: porównać z mocą z tabliczki znamionowej i sprawdzić w logu przy innym obciążeniu (mróz, odszranianie), czy wartość się zmienia. |
| `0x4212`<br>IN | `VAR_IN_CAPACITY_ABSOLUTE` | 51 (bez zmian) | Jak `0x4211`, ta sama skala w obu listach; czym „absolute" różni się od „request", żadne źródło nie mówi. |
| `0x8248`<br>OUT | `NASA_OUTDOOR_SAFETY_START` | 6 → 3 → 0 → 1 → 2 | Krok sekwencji bezpiecznego rozruchu (zbiega się z `0x8001` = 1 Safety). Znaczenia wartości nie podaje żadne źródło (pysamsungnasa: „Outdoor Safety Start", sama liczba; EHS-Sentinel: bez opisu), a 0 wypadło w środku sekwencji, więc nie wiadomo nawet, która wartość znaczy „brak rozruchu". Przydałby się do diagnozy nieudanych rozruchów (błąd 464, [`energy-diagnostics.md`](energy-diagnostics.md)) – do ustalenia z logu ESPHome z kilku startów sprężarki. |
| `0x8247`<br>OUT | `NASA_OUTDOOR_DEFROST_STEP` | 0 | Krok odszraniania po stronie jednostki zewnętrznej. EHS-Sentinel podaje 1–10 etapy, 7 koniec, **255 brak odszraniania**; w logu bez odszraniania było 0, więc tamto mapowanie albo nie pasuje do tej jednostki, albo 0 też znaczy „brak". Dubluje `0x8061` (już w YAML, tam 0 = brak). Do ustalenia z logu ESPHome w czasie odszraniania (`0x8001` = 5). |
| `0x82DE`<br>OUT | `NASA_OUTDOOR_EVA_IN` | 65036 (−50 °C) | Gotowy `sensor` w komponencie; ten model nie dostarcza wartości – nie ma sensu go dodawać. Nazwa i tak niepewna: lista kodów „Eva In for EHS", pysamsungnasa „Condenser Out Temperature". |
| `0x8206`<br>OUT | `VAR_OUT_SENSOR_HIGHPRESS` | 65535 | Ciśnienie po stronie tłoczenia. Encja `High pressure` **usunięta z YAML 08.10.2026**: model nie raportuje (0xFFFF = brak czujnika), po przeliczeniu (× 9,80665) w HA wychodziło ≈ 642 679 kPa. Wracaj do niej tylko, gdy jednostka zacznie wysyłać realne wartości. Błędy 291/407/507 dotyczą wysokiego ciśnienia. |
| `0x8208`<br>OUT | `VAR_OUT_SENSOR_LOWPRESS` | 65535 | Ciśnienie po stronie ssania. Encja `Low pressure` **usunięta z YAML 08.10.2026** z tego samego powodu co `0x8206`. Błędy 296/410/443 dotyczą niskiego ciśnienia. |
| `0x82DF`<br>OUT | `VAR_OUT_SENSOR_TW1` | 65036 (−50 °C) | Temperatura wody „TW1" z jednostki zewnętrznej (protokół: `Water In 1 for EHS`). Encja `TW1 sensor reading` **usunięta z YAML 08.10.2026**: stała 65036 = −50 °C. README forka podaje, że na innych modelach jest równa `0x4238` (wylot), choć nazwa z protokołu sugeruje wlot – numeracja TW1/TW2 bywa niespójna. Użyj `0x4236`/`0x4238`. |
| `0x82E0`<br>OUT | `VAR_OUT_SENSOR_TW2` | 65036 (−50 °C) | Temperatura wody „TW2" z jednostki zewnętrznej (protokół: `Water In 2 for EHS`). Encja `TW2 sensor reading` **usunięta z YAML 08.10.2026** z tego samego powodu co `0x82DF` (README forka: na innych modelach równa `0x4236`, czyli powrotowi). |

Inne nieopisane komunikaty, które zmieniły się przy starcie sprężarki: `0x8032` (255 → 18), `0x8033` (0 → 1), `0x805E` (0 → 1), `0x4401` (15 → 93), `0x8239` (95 → 56). Sprawdzone 14.12.2026: pysamsungnasa i EHS-Sentinel też nie znają ich nazw ani znaczenia (w pysamsungnasa „Message 8032", „Layer Variable Indoor Unknown" itp.). Bez dokumentacji nie warto ich wystawiać.

## B. FSV z rejestru komponentu bez encji w YAML

Brak. Od 14.12.2026 w `samsung_hvac.yaml` są wszystkie FSV, które komponent ma w `components/samsung_nasa/nasa/fsv.py`; opisy, wartości fabryczne i stan z menu sterownika z 05.12.2026: [`fsv.md`](fsv.md).

## B2. Zawory rozprężne: kandydaci z listy kodów, niewidziani w logu 08.10.2026

Do oceny pracy zaworów rozprężnych przy niskim tłoczeniu ([`energy-diagnostics.md`](energy-diagnostics.md)). Żadnego z tych komunikatów nie było w 5-minutowym logu z 08.10.2026, więc nie wiadomo, czy ta jednostka je wysyła. Komponent tylko nasłuchuje magistrali; komunikat, którego urządzenie samo nie wysyła, można odpytać akcją `samsung_nasa.request_read` (np. w bloku `interval`) [K]. Główny zawór jednostki zewnętrznej (`0x8229`) jest już w YAML.

| ID | Nazwa NASA | Wartości | Uwagi i hipoteza |
|---|---|---|---|
| `0x4217`<br>IN | `VAR_IN_EEV_VALUE_REAL_1` | brak próbek | Lista kodów: „Current EEV development level”, czyli bieżące otwarcie zaworu rozprężnego jednostki wewnętrznej. Sterownik pokazuje „EEV Step” 0–2000 kroków w informacjach o stanie strefy wewnętrznej (M s. 18); może to być ten komunikat [W]. Instrukcja serwisowa Samsunga EHS przy E416 wymienia zawory zewnętrzny i wewnętrzny, więc jednostka hydro może mieć własny zawór [W]. Do potwierdzenia: encja na `nasa_device_1` i porównanie z odczytem na sterowniku |
| `0x4218`<br>IN | `VAR_IN_EEV_VALUE_REAL_2` | brak próbek | Drugi zawór jednostki wewnętrznej („Current EEV2 development level”). Najpewniej nieużywany w EHS [W] |
| `0x82D2`<br>OUT | `VAR_OUT_SUB_COND_EEV_STEP` | brak próbek | Zawór dochładzacza (Sub EEV). Czy AE060RXEDEG go ma, nieznane |

## C. Ustawienia z instrukcji bez encji w komponencie

Brak znanego komunikatu NASA w rejestrach komponentu (część ma wpis w liście kodów, ale bez definicji); da się je zmienić tylko na sterowniku przewodowym. Sprawdzone ponownie 14.12.2026: dla FSV 1061–1064, 4054, 4062/4063, 6022, 6031 i 6041 komunikatu nie ma ani w liście kodów (`samsung_nasa_protocol.md`, `NASA.pdf`), ani w pysamsungnasa 2.0.0a4, ani w EHS-Sentinel.

| Ustawienie | Co robi | Uwagi |
|---|---|---|
| **FSV 4062 / 4063** | Zachowanie pompy/zaworu 2-drożnego strefy 1 / 2 przy *thermo OFF*: 0 pompa wyłączona · 1 włączona · **2 cykl 7 min wył. / 3 min wł. (domyślnie)** | Wyjaśnia, dlaczego po wyłączeniu stref pompa obiegowa „na chwilę" się załącza ([`zones.md`](zones.md)). |
| **FSV 1061–1064** | Histereza thermo: woda grzanie · woda chłodzenie · pokój grzanie · pokój chłodzenie (domyślnie 0 · 1 · 0 · 1; zakres 0–7 °C) | Większa histereza = rzadsze starty sprężarki, większe wahania temperatury. Przykład z instrukcji (s. 25): cel wody grzewczej 55 °C → wyłączenie przy 57 °C, włączenie przy 55 °C − FSV 1061; chłodzenie: cel 7 °C → wyłączenie przy 7 °C, włączenie przy 7 °C + FSV 1062. Narzędzie przeciw taktowaniu sprężarki ([`NASTAWY.md`](../NASTAWY.md), sekcje 6.2 i 7). |
| **FSV 4054** | Minimalne wyjście PWM pompy: 0 → 25 %, 1 → 35 %, 2 → 45 %, 3 → 55 % | Dopełnienie FSV 4051–4053 (`0x40C4`). |
| **FSV 5031 / 5032 / 5033** | Instalacje A2A + A2W (klimatyzatory + hydro): maks. czas priorytetu A2A (30 min), min. czas bez priorytetu (5 min), priorytet 0 A2A / 1 CWU | Wiadomości `0x427D`, `0x427E`, `0x4107` są w liście kodów, ale nie w rejestrach komponentu. |
| **FSV 6022** | Minimalny czas pracy po starcie jednostki zewnętrznej (5 · 5…30 min) | Ogranicza zbyt częste starty sprężarki. |
| **FSV 6031** | Opcjonalne wyłączanie jednostki zewnętrznej przy długiej pracy na niskiej częstotliwości w grzaniu (Tak) | Podnosi efektywność, ale zmienia cykle pracy. |
| **FSV 6041** | Typ sterowania przy termostacie: 0 zawór 2-drożny · 1 pompa wtórna | Zależy od hydrauliki. |
| Funkcje sterownika (nie FSV) | Okno „Quiet Mode Automatic Time", kalibracja czujnika pokojowego, harmonogramy (dzienny/tygodniowy/roczny/święta), **Energy → Target Energy Consumption / Target Operation Time + alarm**, wybór „Cool & Heat / Heat only", wybór strefy, odniesienie temperatury | Cele energii i czasu pracy (dzienne/tygodniowe limity i alarmy) to funkcja samego sterownika przewodowego – nie ma dla niej komunikatu NASA, więc z HA jej nie ustawisz. |

Lista kodów zna jeszcze FSV 2094 (`0x412A`), 3034 (`0x4268`), 4014 (`0x426F`) i 5061 (`0x40B4`). Instrukcja MIM-E03EN ich dla tego sterownika nie opisuje (5061 występuje tylko w części o jednostce DVM Hydro AM\*\*\*\*NBD), a komponent nie ma ich w rejestrze, więc ich nie dodano.
