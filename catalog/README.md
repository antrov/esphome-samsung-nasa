# Katalog wpisów pompy ciepła (Samsung EHS / NASA)

Ten katalog opisuje **wszystko, co jest wystawione z pompy ciepła w `samsung_hvac.yaml`**: komunikaty NASA (rejestry), encje w Home Assistant, ustawienia serwisowe (FSV). Dla każdego wpisu znajdziesz nie tylko ID i nazwę, ale też: co to jest, w jakich jednostkach/wartościach, **na co wpływa** i skąd pochodzi ta wiedza.

> **Zasada utrzymania:** każda zmiana encji, komunikatu lub jego zachowania musi być odzwierciedlona w tym katalogu **w tym samym commicie**. Wymóg dla ludzi i agentów jest w [`AGENTS.md`](../AGENTS.md); spójność sprawdza `python3 tools/check_catalog.py`.

## Spis plików

| Plik | Zakres |
|---|---|
| [`control.md`](control.md) | Tryby pracy, tryb cichy, tryb wyjazdu, odniesienie temperatury, statusy ogólne (thermo, defrost) |
| [`zones.md`](zones.md) | Strefy 1 i 2: włączanie, temperatury zadane i pomiary wylotu, termostaty zewnętrzne, zawory, pompa obiegowa, krzywa grzewcza |
| [`dhw.md`](dhw.md) | Ciepła woda użytkowa (CWU): włączenie, tryb, temperatura zadana i w zasobniku, zawór 3-drożny, grzałka booster |
| [`hydraulics.md`](hydraulics.md) | Temperatury wody (wlot, wylot, grzałka, zawór mieszający), przepływ, temperatury czynnika na wymienniku płytowym, położenie zaworu rozprężnego jednostki wewnętrznej (encja testowa) |
| [`outdoor-unit.md`](outdoor-unit.md) | Jednostka zewnętrzna: stan pracy, sprężarka, zawory, defrost, czujniki obiegu chłodniczego, falownik, wentylator |
| [`energy-diagnostics.md`](energy-diagnostics.md) | Moc i energia (pobór, produkcja ciepła), napięcie i prąd, liczniki życia urządzenia, kody błędów, zapis awarii 07–09.11.2026, COP w stanie ustalonym i niskie tłoczenie 07–14.12.2026 |
| [`fsv.md`](fsv.md) | Ustawienia serwisowe FSV wystawione w YAML: limity 10xx, krzywe grzewcze i chłodzenia oraz termostaty 20xx, CWU 30xx z mocą grzałek, ogrzewanie 40xx (priorytet, grzałka backup, kocioł, zawór mieszający, pompa, strefy), 50xx (wyjazd, oszczędzanie CWU, szczyt mocy, PV, Smart Grid) |
| [`unused.md`](unused.md) | Czego **nie** ma w YAML: komunikaty o nieustalonym znaczeniu, martwe czujniki, kandydaci na pozycje zaworów rozprężnych, ustawienia bez znanego komunikatu |

Poza katalogiem: [`../NASTAWY.md`](../NASTAWY.md) – plan nastaw krzywej grzewczej, CWU i chłodzenia oraz ich historia (punkt wyjścia do kolejnych zmian); [`../NASTAWY-CZUJNIKI.md`](../NASTAWY-CZUJNIKI.md) – eksperyment z czujnikami pokojowymi (v3.1 → v3.2 / v4).

## Jak czytać tabele

Każdy wiersz = **jeden komunikat NASA** (jedno ID). Jeśli ten sam komunikat jest wystawiony jako kilka encji (np. `0x4067` jako sensor, binary_sensor i text_sensor), wszystkie encje są wymienione w jednym wierszu.

| Kolumna | Znaczenie |
|---|---|
| **ID** | Numer komunikatu NASA (`0x4235`) i urządzenie: **IN** = jednostka wewnętrzna / Control Kit `20.00.00` (`nasa_device_1`), **OUT** = jednostka zewnętrzna `10.00.00` (`nasa_device_2`) |
| **Encja** | Dokładna nazwa w YAML/HA w apostrofach (od niej zależy `unique_id` w HA – nie zmieniaj, patrz [`MIGRATION.md`](../MIGRATION.md)) i platforma. *number*, *select*, *switch* = odczyt i zapis; *sensor*, *binary_sensor*, *text_sensor* = tylko odczyt |
| **Wartości** | Jednostka, skala po stronie komponentu, zakres/opcje; pod spodem `log:` = przykładowa wartość z zapisu 08.10.2026, a `log 07–09.11.2026:` = zakres z historii Home Assistant z okresu awarii |
| **Co to jest** | Znaczenie komunikatu |
| **Na co wpływa, uwagi** | Skutki zmiany lub interpretacji, powiązane FSV i komunikaty, pułapki |
| **Źr.** | Skąd pochodzi opis (poniżej) |

### Tagi źródeł (kolumna „Źr.")

| Tag | Źródło | Wiarygodność |
|---|---|---|
| **M** | Instrukcja Samsunga do sterownika przewodowego / Control Kit – [`MIM-E03EN.pdf`](../MIM-E03EN.pdf), str. 6–46 | wysoka (producent) |
| **P** | Lista kodów NASA – [`samsung_nasa_protocol.md`](../samsung_nasa_protocol.md) / [`NASA.pdf`](../NASA.pdf) (nieoficjalna, od społeczności); od 14.12.2026 także biblioteka pysamsungnasa 2.0.0a4 z PyPI (definicje komunikatów i etykiety z pliku `NASA.ptc`) i `data/NasaRepository.yml` projektu EHS-Sentinel | średnia; część nazw to tylko `??`, źródła bywają ze sobą sprzeczne |
| **K** | Kod komponentu: rejestry w [`components/samsung_nasa/nasa/*.py`](../components/samsung_nasa/nasa) (skalowanie, zakresy, mapowania tekstów) | pewna co do tego, *co robi komponent* |
| **L** | Obserwacja w logu ESPHome z 08.10.2026 (21:48–21:53, instalacja właściciela) albo w historii Home Assistant z 07–10.11.2026 (dwa eksporty CSV, 51 h i 17,7 h, okres awarii) lub z 07–14.12.2026 (eksport CSV, 6,5 doby, plan v3.1 z czujnikami pokojowymi), albo średnie godzinowe ze statystyk długoterminowych HA z 08.10–14.12.2026 (eksport trzech encji `0x820A`, `0x8223`, `0x8280` oraz eksport 141 encji: statystyki do 04.12, potem odczyty uśrednione do godzin, skrypt `tools/hp_period_compare.py`), albo w eksporcie HA z 14.12.2026 14:00–15:19 (80 min, pierwszy zapis `0x8229` i `0x4217` z odpytywaniem co minutę) – zawsze z datą przy wartości | fakt, ale z jednej instalacji; próbka z 08.10 trwa 5 minut, a zapis z 07–09.11 obejmuje pracę z usterką |
| **W** | Wnioskowanie / hipoteza – spójne z danymi, lecz niepotwierdzone dokumentacją | niska; do weryfikacji |
| **V** | Instrukcja obsługi i montażu klimakonwektorów Purmo Vido S2 (wydanie 2021-11-01; plik dostarczył właściciel, nie ma go w repozytorium) | wysoka (producent) |
| **U** | Informacja od właściciela instalacji: odczyt z menu sterownika, eksport historii z HA, potwierdzenie montażu (zawsze z datą) | pewna co do tego, *co jest ustawione*; nie potwierdza interpretacji |

### O wartościach „log"

Wartości oznaczone `log:` pochodzą z jednego, pięciominutowego zapisu z 08.10.2026 (pompa grzała strefę 1, w trakcie zmieniano ustawienia stref, na końcu zasobnik CWU). To **przykłady i migawka konfiguracji**, nie wartości stałe. Brak próbki (`brak próbek`) znaczy tylko, że komunikat nie pojawił się w tym oknie (np. wysyłany rzadko lub nieobsługiwany przez ten model). Wartości oznaczone `log 07–09.11.2026:` pochodzą z eksportu historii Home Assistant (141 encji, od 07.11 08:00 do 09.11 11:00 czasu polskiego). W tym czasie pompa najpierw pracowała poprawnie, a potem z usterką obiegu chłodniczego (błędy 464, 462, 416), więc skrajne wartości z tego zapisu **nie są wartościami normalnej pracy** – przebieg i interpretacja: [`energy-diagnostics.md`](energy-diagnostics.md), sekcja „Zapis awarii". Historia HA zapisuje zmiany stanu, nie każdy komunikat z magistrali.

Aby odświeżyć przykłady, zbierz nowy zapis (`esphome logs samsung_hvac.yaml`), podsumuj go skryptem [`tools/collect_logs.py`](../tools/collect_logs.py) (opcja `--from-file`) i zaktualizuj w katalogu wartości oraz datę.

### Domyślne wartości FSV

Domyślne wartości FSV w [`fsv.md`](fsv.md) pochodzą z kolumny instrukcji dla **MIM-E03CN / MIM-E03EN / AE\*\*\*CXYB\*G** (Control Kit). Jednostki hydrauliczne R32 (AE\*\*\*RNW/CNW) mają w kilku miejscach inne domyślne (np. FSV 3011, 3022, 3031, 3043). **Instalacja właściciela** to jednostka zewnętrzna AE060RXEDEG i jednostka wewnętrzna (hydro) AE090RNYDEG (protokoły serwisu z 11.2026) [U], więc fabryczne wartości tej instalacji mogą się różnić od kolumny Control Kit [W]. Przykład: FSV 3031 = On (log 2026), choć dla Control Kit domyślnie 0.

## Znane problemy i niejasności

Obserwacje, które warto znać, zanim zaufasz konkretnej encji (szczegóły przy właściwych wierszach):

1. **Czujniki bez danych zwracają „śmieci".** Jednostka wysyła `65535` (0xFFFF = brak czujnika) lub `65036` (= −50,0 °C jako int16) tam, gdzie nie ma czujnika. Encje `High pressure` i `Low pressure` (≈ 642 679 kPa) oraz `TW1 sensor reading` i `TW2 sensor reading` (−50 °C) **usunięto z YAML 08.10.2026** (powód i opisy: [`unused.md`](unused.md)). Nadal wystawione, ale bez danych w tym modelu (pokazują −0,1 °C): `0x821A` temperatura ssania oraz `0x829F` i `0x82A0` temperatury nasycenia – do usunięcia, jeśli przeszkadzają.
2. **Nazwy encji.** Mylące nazwy poprawiono 08.10.2026 (lista starych i nowych: [`MIGRATION.md`](../MIGRATION.md), sekcja „Zmiany po migracji"; w wierszach katalogu stara nazwa jest podana jako „Wcześniej…"). Zostawione celowo, bo ich zmiana tworzy nowe encje w HA bez powodu merytorycznego: literówka „Compresor" w nazwach `0x820A` i `0x821A` oraz dwie spacje w `Silence mode  On/Off control`. `Zone 2 room temperature` (`0x42D4`) w tej instalacji pokazuje temperaturę wody, nie pokoju, ale nazwa odpowiada znaczeniu komunikatu.
3. **`device_class: water` przy °C / lpm.** Trzy czujniki ustawione bezpośrednio w YAML (`Flow`, `Water Outlet Zone 1/2`) mają `device_class: water`, który w HA oznacza objętość wody; HA może ostrzegać o niezgodnej jednostce. Odziedziczone z poprzedniej konfiguracji – decyzja o zmianie wymaga przeczytania [`MIGRATION.md`](../MIGRATION.md).
4. **`0x42CE` (FSV 3046) – minuty na magistrali, godziny w encji.** Jednostka zgłasza minuty (w logu 480 = 8 h). Wcześniejsza uwaga, że komponent tego nie uwzględnia, była błędna: od lutego 2026 rejestr w `numbers.py` dzieli odczyt przez 60 i mnoży zapis przez 60 (zakres 1–24 h); EHS-Sentinel skaluje tak samo. Encja `FSV 3046 DHW disinfection max time` jest w YAML od 14.12.2026 ([`fsv.md`](fsv.md)).
5. **`0x823B` i `0x42E8`.** Wartości po przeskalowaniu (150–170 „V" DC link, 17–20 „V" czujnika przepływu) wyglądają na niezgodne ze skalą/etykietą – traktuj jako wskaźniki względne.
6. **`0x8240` – kW czy %?** Lista kodów mówi „wartość w procentach", komponent przelicza ×0,1 jako kW; brak próbek w logu.
7. **`0x8061` – różne mapowania.** Lista kodów podaje inne wartości (255 = brak defrostu) niż komponent (0 = brak); w logu było 0, więc mapowanie komponentu zgadza się z obserwacją.
8. **Liczniki zawierają grzałkę booster.** Gdy grzałka pracuje, pobór (`0x8413`, `0x8414`) i ciepło (`0x4426`, `0x4427`) rosną o ok. 3,1 kW (log 08.11.2026); tylko `0x8411` jej nie zawiera. COP samej sprężarki: moc z przepływu i ΔT ÷ `0x8411` (zob. [`energy-diagnostics.md`](energy-diagnostics.md)). **11/12.12.2026** liczniki dopisywały ok. 3 kW przez 8 h, choć zasobnik stygł. Udział grzałki jest więc wyliczany z jej mocy nominalnej, a nie mierzony: **14.12.2026 właściciel potwierdził, że w zasobniku grzałki fizycznie nie ma** [U], a FSV 3031 = On. Liczniki pokazują wtedy energię, której nie było (zob. `0x4087`, `0x4098`).
9. **`0x4206` nasyca się na 70,0 °C.** Wyższych temperatur czynnika na wymienniku płytowym nie zobaczysz (log 07–09.11.2026).
10. **Po restarcie ESP przełączniki przez ułamek sekundy pokazują Off.** Komponent zapisuje do pompy tylko na polecenie z Home Assistant (`write_state` / `control`), a przy starcie wysyła wyłącznie żądania odczytu. Zanim przyjdzie stan z magistrali, switch ma w HA wartość Off, a number i select „unknown" (log 09.11.2026, dwa restarty: Off → On po 0,1–0,5 s dla stref, FSV 3031, FSV 4061 i `0x4111`). Pompa niczego wtedy nie przełącza, ale automatyzacja reagująca na Off zadziała fałszywie – dodaj warunek czasu trwania stanu.
11. **Zapis FSV z Home Assistant nie był testowany.** Od 14.12.2026 w YAML są wszystkie FSV z rejestru komponentu (ok. 50 nowych encji). Każda zmiana w HA zapisuje wartość w pompie tak samo jak menu sterownika. Nie sprawdzono, czy pompa przyjmuje zapis każdej z nich; ujemne wartości (np. FSV 2011) komponent zapisuje rzutowaniem na `uint16`, co w C++ nie jest gwarantowane [W]. Przed pierwszą zmianą porównaj odczyt encji z menu sterownika.
12. **FSV 4046 – minuty czy sekundy.** Tabela instrukcji podaje „(x10) min” (zakres 6–24, czyli 60–240), komponent i EHS-Sentinel – sekundy (odczyt ×10, 60–240 s, krok 30). Encja pokazuje sekundy; rozstrzygnie porównanie z menu sterownika. FSV 4044 i 4053 mają w komponencie `device_class: distance` bez jednostki – to współczynniki bez wymiaru.
13. **Odpytywanie co minutę tylko dla zaworów rozprężnych.** Komponent wysyła żądanie odczytu wszystkich komunikatów raz, przy starcie (i jednego po każdym zapisie z HA), a poza tym tylko nasłuchuje tego, co jednostki same nadają [K]. Od 14.12.2026 blok `interval` w `samsung_hvac.yaml` co minutę wysyła odczyt `0x8229` i `0x4217` (jeden pakiet rozgłoszeniowy). Jeśli zmienisz FSV na sterowniku, a jednostka nie roześle nowej wartości sama, HA pokaże starą do restartu ESP; czy rozsyła, nie sprawdzono [W]. Taki komunikat można dopisać do bloku `interval`.

## Źródła i ograniczenia

- Główne źródła to instrukcja producenta w repo (**M**), lista kodów NASA (**P**), kod komponentu (**K**) i log (**L**).
- Przy tworzeniu katalogu (08.10.2026) nie udało się pobrać stron zewnętrznych: środowisko sesji blokowało hosty (m.in. `community.openenergymonitor.org`, `*.samsung.com`, `en.wikipedia.org`), a wyszukiwanie ogólne nie zwróciło opisów konkretnych komunikatów. Opisy bez tagu **M** należy więc traktować jako dobrze uzasadnione, ale nieweryfikowane u producenta. Uzupełnienia z dokumentacji serwisowej Samsunga są mile widziane – dodaj je ze źródłem.
- 14.12.2026 ponownie sprawdzono komunikaty bez opisu z [`unused.md`](unused.md) w pysamsungnasa (PyPI) i EHS-Sentinel (GitHub). Pozwoliło to wystawić `0x420C`, `0x4229` i `0x82DB`; `0x800D` wystawiono na podstawie mapowania z rejestru komponentu, którego te źródła nie opisują. Dla `0x8032`, `0x8033`, `0x805E`, `0x4401` i `0x8239` żadne źródło nie podaje znaczenia wartości. Dla FSV 1061–1064, 4054, 4062/4063, 6022, 6031 i 6041 żadne z nich nie zna komunikatu NASA.
- Ogólne wyjaśnienia działania (np. obieg chłodniczy, falownik) to wiedza ogólna o pompach ciepła, oznaczona **W**, gdy dotyczy interpretacji konkretnego czujnika.
