# Energia, zasilanie i diagnostyka

Pobór prądu, produkcja ciepła (do liczenia COP), parametry zasilania jednostki zewnętrznej, liczniki życia urządzenia, typ jednostki wewnętrznej i kody błędów. Legenda kolumn i tagów źródeł: [`README.md`](README.md). Czujniki obiegu chłodniczego i falownika: [`outdoor-unit.md`](outdoor-unit.md).

## Jak policzyć COP z tych wpisów

- **COP chwilowy** ≈ `0x4426` ÷ `0x8413` (moc cieplna oddana ÷ moc elektryczna, oba w W). Wartości odświeżają się w różnych momentach i przy rozruchu mocno „skaczą", więc sensowny jest raczej wynik uśredniony. W `samsung_hvac.yaml` nie ma takiego czujnika.
- **COP skumulowany** ≈ `0x4427` ÷ `0x8414` (kWh ÷ kWh). W chwili zapisu logu: 48 580,4 kWh ÷ 17 151,8 kWh ≈ **2,83** (licznik życiowy od instalacji, w tym CWU i ogrzewanie). W `samsung_hvac.yaml` nie ma takiego czujnika.
- **COP godzinowy i dzienny** nie są liczone w ESPHome (usunięte 11.10.2026): właściciel liczy je w Home Assistant z liczników `0x4427` i `0x8414`.
- **Grzałka booster jest wliczana po obu stronach.** Gdy pracuje (`0x4087` = On), pompa dolicza ok. 3,1 kW do poboru (`0x8413`, `0x8414`) i ok. 3,1–3,2 kW do ciepła (`0x4426`, `0x4427`) – log 08.11.2026, godzina z grzałką: licznik `0x8414` +5,84 kWh przy 2,69 kWh z `0x8411`; licznik `0x4427` +6,97 kWh przy 3,87 kWh policzonych z przepływu i ΔT. COP z tych liczników jest więc wtedy średnią sprężarki i grzałki. W instalacji właściciela grzałki booster fizycznie nie ma (właściciel, 14.12.2026), więc te ok. 3 kW to wartość nominalna dopisywana przy FSV 3031 = On, a nie pomiar. **COP samej sprężarki** = moc cieplna z `0x42E9` × ΔT (zob. [`hydraulics.md`](hydraulics.md)) ÷ `0x8411`.
- Licznik `0x8414` nie obejmuje pomp obiegowych ani grzałki backup zmierzonych osobno – poza grzałką booster (wyżej) liczy jednostkę zewnętrzną. Energię grzałek i pomp szacuje sama pompa na podstawie FSV 3081–3083 (od 14.12.2026 encje `FSV 3081 Backup heater stage 1 power` … `FSV 3083 Booster heater power`, zob. [`fsv.md`](fsv.md)); instrukcja zastrzega, że pomiary produktu mogą różnić się od rzeczywistego zużycia.

## Wpisy

| ID | Encja | Wartości | Co to jest | Na co wpływa, uwagi | Źr. |
|---|---|---|---|---|---|
| `0x8413`<br>OUT | `Outdoor Instantaneous Power` *(sensor)* | W<br>log: **15–1745**<br>log 07–09.11.2026: **14–6100** | Chwilowa moc elektryczna – suma modułów (`LVAR_OUT_CONTROL_WATTMETER_1W_1MIN_SUM`). | Dla Home Assistant: moc urządzenia (`device_class: power`). Rośnie z częstotliwością sprężarki (`0x8238`). **Zawiera grzałkę booster**: 08.11.2026, gdy grzałka pracowała (`0x4087` = On), wskazanie było o ok. 3,1 kW wyższe niż `0x8411` (6,0 vs 2,9 kW przy prądzie sprężarki 12,4 A). To samo dotyczy licznika `0x8414` oraz ciepła `0x4426` i `0x4427`. Skąd pompa bierze moc grzałki, nie wiadomo – możliwe, że z FSV 3083 (domyślnie 3 kW); potwierdzi to odczyt encji `FSV 3083 Booster heater power` (w YAML od 14.12.2026). W instalacji właściciela grzałki nie ma (właściciel, 14.12.2026), więc te ok. 3,1 kW to wartość dopisywana przez sterownik, nie pomiar. Lista kodów mówi o odświeżaniu co ok. 30 s; w logu co ok. 44 s. | P K L W U |
| `0x8411`<br>OUT | `Outdoor unit inst. power consumed` *(sensor)* | W<br>log: **0–1652**<br>log 07–09.11.2026: **0–2970** | Moc chwilowa pojedynczej jednostki zewnętrznej (`WATTMETER_1UNIT`). | Moc samej jednostki zewnętrznej (sprężarka, wentylator, elektronika). Równa `0x8413`, dopóki nie pracuje grzałka booster; z grzałką `0x8413` jest wyższe o ok. 3,1 kW (log 08.11.2026). Jedyny odczyt mocy bez grzałki – do COP samej sprężarki dziel przez niego moc cieplną policzoną z przepływu i ΔT. Lista kodów: „not used by the controller", odświeżany rzadziej. | P K L |
| `0x8414`<br>OUT | `Outdoor Cumulative Energy` *(sensor)* | kWh (surowo Wh × 0,001), `total_increasing`<br>log: **17 151,826 → 17 151,889** | Skumulowane zużycie energii elektrycznej jednostki zewnętrznej (`WATTMETER_ALL_UNIT_ACCUM`). | Nadaje się do panelu Energia w HA. Jednostka zewnętrzna plus grzałka booster, gdy pracuje (log 08.11.2026: +3,15 kWh w godzinie z grzałką ponad to, co wynika z `0x8411`). Mianownik skumulowanego COP (COP godzinowy i dzienny liczy właściciel w Home Assistant). Czujnik ma w YAML `id: heat_pump_cumulative_energy` – potrzebne temu wyliczeniu. | P K L |
| `0x8217`<br>OUT | `Outdoor Current` *(sensor)* | A (surowo × 0,1)<br>log: **0 → 7,9**<br>log 07–09.11.2026: **0–16,0** | Prąd sprężarki 1 (`SENSOR_CT1`; w YAML „Outdoor Current"). | Rośnie z obciążeniem; 230 V × 7,9 A ≈ 1,8 kW, zgodnie z `0x8413`. Błędy 462/464/485 dotyczą nadprądów i czujnika prądu. W zapisie 07–09.11.2026 normalna praca do ok. 13,4 A; oba błędy 462 poprzedził skok prądu w kilkanaście sekund przy stałej częstotliwości (10,9 → 13,4 A przy 81 Hz; 12,1 → 16,0 A przy 74 Hz). Błędy 464 przy nieudanych rozruchach zapisały się przy 0–1,1 A, bo próbka co ok. 11–22 s nie łapie krótkiego impulsu. | P K L |
| `0x82DB`<br>OUT | `Outdoor phase current` *(sensor)* | A (surowo, bez skali; jednostka z YAML)<br>log: **0, 5–9** | Prąd fazowy jednostki zewnętrznej (`VAR_OUT_PHASE_CURRENT`, „Phase current value”). Dodane 14.12.2026. | Rozdzielczość 1 A. W tym samym logu prąd sprężarki `0x8217` wynosił 0–7,9 A, więc wartości są w amperach bez dzielnika (pysamsungnasa: jednostka A, bez skali) [W]. Prawdopodobnie prąd całej jednostki pobierany z sieci (sprężarka, wentylator, elektronika), czyli nieco więcej niż `0x8217` [W] – do potwierdzenia porównaniem historii obu encji. Brak wpisu w rejestrze komponentu na `main`, więc jednostka jest zdefiniowana w `samsung_hvac.yaml`. | P L W |
| `0x24FC`<br>OUT | `Outdoor Voltage` *(sensor)* | V<br>log: **212–215**<br>log 07–09.11.2026: **199–221**, mediana 212 | Napięcie zasilania mierzone przez jednostkę zewnętrzną (`LVAR_NM_OUT_SENSOR_VOLTAGE`). | Do monitorowania jakości zasilania. Błędy 466/483/488 dotyczą nad-/podnapięć i czujnika napięcia. W zapisie 07–09.11.2026 napięcie **nie spadało z obciążeniem** (średnio 211 V przy 0 A i 213–214 V przy 10–16 A), więc nie widać słabego styku ani przeciążonej linii; odczyty 199–202 V wystąpiły tylko trzy razy, zawsze w pierwszych minutach po ponownym połączeniu ESP. Mediana 212 V to ok. 8 % poniżej 230 V – dokładność pomiaru jednostki nieznana, warto porównać z miernikiem. | P K L W |
| `0x4284`<br>IN | `Indoor unit power consumption` *(sensor)* | W<br>log: brak próbek | Moc pobierana przez jednostkę wewnętrzną (`NASA_INDOOR_POWER_CONSUMPTION`). | Ten model prawdopodobnie jej nie raportuje. Dokładność zależy od FSV 3081–3083 (moce grzałek). | P K |
| `0x4426`<br>IN | `Heat pump produced power (last minute)` *(sensor)* | W (int16)<br>log: **0 → 3990 → 2630 → 4031** | Moc cieplna oddana przez pompę w ostatniej minucie (`LVAR_IN_4426`). Wcześniej nazywana `Heat pump produced energy (last minute)` – nazwa myliła, bo jednostką jest wat, nie kWh. | Licznik własny pompy; licznik COP chwilowego (zob. wyżej). Spada do 0 przy postoju i podczas odszraniania. Bez grzałki zgadza się z mocą policzoną z przepływu i ΔT (log 07–09.11.2026: różnica do 3 %); z pracującą grzałką booster jest o ok. 3,1–3,2 kW wyższy. **Log 11/12.12.2026:** dopisane ok. 3 kW pojawiają się także wtedy, gdy grzałka nie grzeje (zasobnik stygł, moc z przepływu 1,58 kW wobec 4,53 kW z `0x4426`). Udział grzałki jest więc najpewniej wyliczany z jej mocy nominalnej, a nie mierzony [W]; Ciepło i prąd z liczników (`0x4426`, `0x4427`, `0x8413`, `0x8414`) są wtedy zawyżone o ok. 3 kW, a COP liczony z nich traci sens. W instalacji właściciela grzałki booster nie ma (właściciel, 14.12.2026), więc dopisane ok. 3 kW to energia, której nie było. | P K L W U |
| `0x4427`<br>IN | `Heat pump produced energy (total)` *(sensor)* | kWh (surowo Wh × 0,001), `total_increasing`<br>log: **48 580,404 → 48 580,580** | Skumulowana energia cieplna oddana przez pompę od instalacji (`LVAR_IN_4427`). | Licznik życiowy ciepła (CWU + ogrzewanie); licznik COP skumulowanego (wyżej) oraz COP godzinowego i dziennego (`COP - Hourly`, `COP - Daily`). Pomiar produktu – może odbiegać od licznika ciepła. Czujnik ma w YAML `id: heat_pump_produced_energy` – potrzebne temu wyliczeniu. | P K L |
| `0x4423`<br>IN | `Days since installation` *(sensor)* | dni (surowo minuty ÷ 1440)<br>log: **1616,6 d** (2 327 872 min ≈ 4,4 roku) | Czas od daty instalacji wpisanej w menu serwisowym (`LVAR_IN_MINS_SINCE_INST`). | Informacyjnie (gwarancja, przeglądy). Nie wpływa na sterowanie. | P K L |
| `0x4424`<br>IN | `Hours active since installation` *(sensor)* | godziny (surowo minuty ÷ 60)<br>log: **17 329 h** (1 039 743 min) | Czas aktywnej pracy od instalacji (`LVAR_IN_MINS_ACTIVE_SINCE_INST`). | Informacyjnie; ok. 45 % czasu od instalacji (porównaj `0x4423`). Nie wpływa na sterowanie. | P K L |
| `0x4229`<br>IN | `Indoor unit model (text)` *(text_sensor, diagnostic)* | kod typu jednostki; mapowanie z YAML: 115 EHS Split · 116 EHS Mono · 117 EHS TDM · 125 EHS HT, inne → „Unknown (N)”<br>log: **115** | Informacja o modelu jednostki wewnętrznej (`VAR_IN_MODEL_INFORMATION`, „Indoor unit model information”). Dodane 14.12.2026. | Nie wpływa na sterowanie. Teksty to wpisy EHS z tablicy modeli z NASA.ptc, opublikowanej w pysamsungnasa (2.0.0a4); według niej 115 = EHS Split. Czy to zgadza się z zestawem urządzeń właściciela, nie sprawdzono – potwierdzi tabliczka znamionowa [W]. Brak wpisu w rejestrze komponentu na `main`, więc mapowanie jest w `samsung_hvac.yaml`. | P L W |
| `0x8235`<br>OUT | `error_code` *(sensor)*<br>`Error description (text)` *(text_sensor)* | liczba = numer błędu (0 = brak), text: opis; 91 kodów w komponencie, inne → „Unknown (N)"<br>log: **0**<br>log 07–09.11.2026: **0, 416, 462, 464**<br>log 07–14.12.2026: **0 → 919**<br>log 14.12.2026: **919 → 0** (15:10:59)<br>protokół serwisu 25.11.2026: **101, 604** (jednostka hydro) | Aktywny kod błędu układu (`VAR_OUT_ERROR_CODE`) – ten sam numer, co „Exxx" na sterowniku. Sensor ma kategorię *diagnostic* i publikuje tylko zmiany. | Przydatne do powiadomień. Kody związane z hydrauliką: 911 niski przepływ, 913 wyłącznik przepływu, 914 błędne podłączenie termostatu, 919 niewykonana dezynfekcja, 920 błąd karty SD (FSV). Czujniki wody: 897–904, 910, 916. Błędy sprężarki/falownika: głównie 4xx. Pełna lista: `text_sensors.py` (mapowanie). Zachowanie zaobserwowane 07–09.11.2026: błąd 464 kasuje się sam po ok. 60 s, błąd 462 po 4–6 s, a jednostka ponawia rozruch po ok. 3,5 min; **po 9 błędach 464 z rzędu w 28 min (jeden w czasie pracy i 8 nieudanych ponowień rozruchu) kod został na stałe**, a strefy i CWU wyłączyły się (`0x4000`, `0x411E`, `0x4065` = Off) do ręcznego włączenia. Błąd 416 pozostał aktywny przez 66 min, choć sprężarka w tym czasie pracowała. Opis zdarzenia: sekcja „Zapis awarii" niżej. **Log 12.12.2026 07:00:** 919 po nieudanej dezynfekcji (grzałka booster „On” przez 8 h, zasobnik nie dogrzał się, zob. `0x4087`); w HA bez zmiany do 14.12.2026 15:10:59, kiedy zgasł przy zmianie trybu pracy przez właściciela (Auto → Heat). Wróci przy następnej dezynfekcji, dopóki FSV 3041 jest włączona, a grzałki nie ma. | P K L U |

## Zapis awarii 07–09.11.2026 (błędy 464, 462, 416)

Źródło: eksport historii Home Assistant (CSV, 141 encji, 07.11 08:00 – 09.11 11:00 czasu polskiego; w pliku czasy są w UTC, tutaj podane jako CET = UTC+1). Drugi eksport (09.11 16:00 – 10.11 09:40) opisuje podsekcja „Ciąg dalszy". Fakty poniżej to odczyty z tego zapisu [**L**]; wnioski są oznaczone jako hipotezy [**W**]. Pompa miała wtedy ok. 1646 dni i 17 660 h pracy (`0x4423`, `0x4424`).

### Przebieg

| Kiedy (CET) | Co zapisano |
|---|---|
| 07.11 09:58 | Pierwszy błąd **464** w stanie ustalonym: 15 Hz, 2,7 A, 0,66 kW, tłoczenie 45 °C przy celu 70 °C, IPM 27 °C, sieć 217 V. Po 3,5 min rozruch udany. |
| 07.11 18:30 – 08.11 06:30 | Praca jeszcze poprawna: 35–50 Hz, 65–85 W ciepła na 1 Hz, COP 2,0–2,7 przy −2…−6 °C na zewnątrz i wodzie 32–34 °C, odszranianie co 1,5–2,5 h. |
| 08.11 06:38 | Błąd **462** przy starcie ładowania CWU: 81 Hz (zlecone 87 Hz), prąd 10,9 → 13,4 A tuż przed wyłączeniem. |
| 08.11 06:52 – 08:00 | CWU z grzałką booster; COP sprężarki 1,4–1,7. |
| 08.11 08:02 | Błąd **464** przy 41 Hz, minutę po przełączeniu zaworu z CWU na ogrzewanie; tłoczenie 97 °C, góra sprężarki 90 °C. |
| 08.11 08:15 – 09:40 | Moc cieplna na 1 Hz spada z 65 do 10 W; o 09:25 przy 15 Hz pobór 0,47 kW (dobę wcześniej 0,67 kW) i brak ciepła; czynnik na wymienniku płytowym chłodniejszy od wody (`0x4206` 25–31 °C przy wodzie 31–34 °C). |
| 08.11 09:41 – 10:09 | Błąd **464** przy rozpędzaniu do 40 Hz, potem 8 nieudanych rozruchów gorącej sprężarki co ok. 3,5 min; po dziewiątym błędzie z rzędu blokada do 23:32. |
| 08.11 23:33 – 23:57 | Po ręcznym włączeniu 7 nieudanych rozruchów (464) zimnej sprężarki (−3 °C). |
| 09.11 00:01 – 02:30 | Rozruch udany: 78 Hz, 3,0 kW, początkowo 5 kW ciepła (COP 1,7), po 2,5 h ok. 0,3 kW; tłoczenie do 110 °C przy celu 72 °C; `0x8218` cieplejszy od powietrza. |
| 09.11 03:39 | Błąd **462** przy 74 Hz, prąd 12,1 → 16,0 A. |
| 09.11 06:37 | Błąd **416** po odczycie tłoczenia 116,5 °C. |
| 09.11 07:45 – 10:07 | Obroty rosną z 40 do 76 Hz, pobór z 1,2 do 2,9 kW; ciepła mniej niż pobranej energii (od 08:00: 4,1 kWh z 4,8 kWh, COP 0,85), parownik w temperaturze powietrza. |
| 09.11 10:35 – 11:00 | 56 Hz, 1,5 kW, brak ciepła, **tłoczenie 27–31 °C** przy celu 62 °C (sprężarka tłoczy mokrą mieszaninę). |

Bilans 09.11 00:00 – 11:00: pobrane 21,3 kWh, oddane 14,3 kWh (COP 0,67). Dla porównania noc 07/08.11 (18:30 – 06:30): 15,3 kWh → 30,2 kWh (COP 1,97). Razem błąd 464 wystąpił 18 razy, 462 dwa razy, 416 raz.

### Ciąg dalszy 09.11 16:00 – 10.11 09:40 (bez błędów)

Drugi eksport, 17,7 h; między 11:00 a 16:00 09.11 danych nie ma. Fakty [**L**]:

- `0x8235` = 0 przez cały czas, żadnego odszraniania (`0x8061` = 0) przy −2…+4 °C na zewnątrz, sprężarka pracuje bez przerwy na 55–78 Hz. Jeden rozruch (09.11 21:07, po włączeniu strefy 1) udany za pierwszym razem.
- Bilans: 45,3 kWh pobrane, 34,3 kWh oddane, **COP 0,76** (licznik `0x4427` i moc z przepływu × ΔT zgodne do 3 %).
- Tłoczenie `0x820A` trzyma się celu `0x8223` (68–72 °C), chwilowo do 94,7 °C po rozruchu; najniżej 45,8 °C. IPM do 39 °C, przepływ 28,7–29,9 L/min, napięcie 207–220 V.
- Sprawność zmienia się z temperaturą wody powrotnej `0x4236`:

| Okres (CET) | Powrót | Sprężarka | Pobór → ciepło | COP | `0x8218` − `0x8204` |
|---|---|---|---|---|---|
| 09.11 16:00 – 21:00 (tylko strefa 2) | 30,6 °C | 60–72 Hz | 12,4 → 7,3 kWh | 0,59 | +1,9 K |
| 09.11 21:30 – 10.11 01:00 | 26,1 °C | 60–68 Hz | 6,9 → 8,3 kWh | 1,19 | −1,2 K |
| 10.11 01:00 – 09:40 | 28,8 °C | 72–78 Hz | 24,2 → 19,0 kWh | 0,79 | +1,0 K |

Wniosek [**W**]: usterka trwa, choć nie ma już kodów błędów, przegrzewania ani mokrej pracy. Dwukrotna zmiana COP przy zmianie temperatury wody o 4,5 K pasuje do przecieku między stroną wysokiego i niskiego ciśnienia (im wyższe ciśnienie skraplania, tym więcej gazu wraca na ssanie), czyli do sprężarki lub zaworu 4-drożnego. Brak odszraniań przez wiele godzin pracy przy temperaturze bliskiej 0 °C jest dodatkowym objawem, że parownik nie pobiera ciepła.

### Co wykluczają dane

- **Hydraulika**: przepływ `0x42E9` stały 29,5–30,3 L/min (CWU ok. 25 L/min) przez cały zapis, bez błędów 911/913.
- **Zasilanie**: napięcie `0x24FC` nie spada z obciążeniem, szyna DC `0x823B` bez załamań przed błędami.
- **Przegrzanie falownika**: IPM `0x8254` najwyżej 44 °C.
- **Brak czynnika** [W]: 09.11 tłoczenie spadało do temperatury nasycenia (27–31 °C), co wymaga cieczy w obiegu, a parownik był cieplejszy od powietrza, nie zimniejszy.

### Hipoteza [W]

Obieg przestał sprężać: gorący gaz wraca na stronę ssawną zamiast do skraplacza (nieszczelność wewnętrzna sprężarki albo zawór 4-drożny w położeniu pośrednim), a nadprądy 462/464 i nieudane rozruchy wskazują na mechaniczne uszkodzenie sprężarki. Tłoczenie na przemian dużo powyżej i dużo poniżej celu `0x8223` pasuje też do niesprawnego zaworu rozprężnego jako przyczyny pierwotnej (zalewanie sprężarki cieczą). Rozstrzygnie pomiar serwisowy: ciśnienia ssania i tłoczenia, rezystancja uzwojeń i izolacji sprężarki, test przełączania zaworu 4-drożnego oraz położenie EEV (`0x8229`, dodane po awarii).

### Naprawy gwarancyjne 2026 [U]

Źródło: protokoły naprawy gwarancyjnej (właściciel, 14.12.2026). Urządzenie kupione 28.02.2022.

- **Jednostka zewnętrzna, 21–28.09.2026** (zgłoszenie 21.09, zakończenie 28.09): opis „zacina się zawór czterodrogowy”, **wymieniono zawór 4-drożny** (część DB96-24719A). Obieg chłodniczy był więc otwierany i napełniany po raz pierwszy już we wrześniu, **przed początkiem danych w HA (08.10.2026)**. Wszystkie dane w katalogu pochodzą z okresu po tej naprawie; danych z obiegu nigdy nieotwieranego nie ma.
- **Jednostka zewnętrzna AE060RXEDEG, listopad 2026**, protokół z datą 17.11.2026 (data zakończenia pusta): opis „brak ciśnienia na tłoczeniu”, **wymieniono sprężarkę i ponownie zawór 4-drożny** (ta sama część DB96-24719A co 28.09) oraz dalsze części na drugiej stronie protokołu (kody DB81/DB92/DB93; DB92 to w numeracji Samsunga najpewniej płytki elektroniki [W, do potwierdzenia u serwisu]). Pasuje to do hipotezy wyżej (sprężarka albo zawór 4-drożny). Ilości czynnika po napełnieniu żaden protokół nie podaje.
- **Kiedy, według danych** (średnie godzinowe HA, 08.10–14.12.2026) [L, interpretacja W]: sprężarka pracowała ostatni raz 10.11 ok. 11:00, potem do 24.11 `0x820A` i `0x8280` miały 1–10 °C, jak na zewnątrz. 24.11 13:00–15:00 brak danych (jednostka bez zasilania), o 16:00–17:00 tłoczenie 24–30 °C, czyli pierwsze uruchomienie: **wymiana najpewniej 24.11.2026**. Od ok. 18:00 24.11 do 03.12 19:00 brak jakichkolwiek danych z pompy, co pasuje do usterki jednostki wewnętrznej poniżej.
- **Jednostka wewnętrzna (hydro) AE090RNYDEG**, protokół z 25.11.2026: w czasie pracy błąd **E101** (komunikacja jednostka hydro – jednostka zewnętrzna), po dwóch ponownych uruchomieniach i wyłączeniu zasilania **E604** (komunikacja jednostka hydro – sterownik przewodowy; M s. 58). Wymieniono jedną część (kod DB92, najpewniej płytka elektroniki [W]).
- Instalacja to więc system split: wymiennik płytowy (skraplacz w grzaniu, `0x4205`/`0x4206`) jest w jednostce hydro, a sprężarka, EEV i parownik w jednostce zewnętrznej [W, z modeli i M s. 37].

### Sygnatury, które warto monitorować

Wszystkie przy pracującej sprężarce (`0x8238` > 0), poza odszranianiem:

1. `0x820A` − `0x8223` > 15 K dłużej niż 10 min przy stałej częstotliwości.
2. `0x8218` ≥ `0x8204` (parownik nie zimniejszy od powietrza) dłużej niż 20 min.
3. Moc cieplna z `0x42E9` i ΔT poniżej 40 W na 1 Hz (sprawna praca: 65–85 W/Hz przy wodzie 32–34 °C).
4. `0x4206` < `0x4238` w trybie grzania.
5. Dowolny kod 4xx w `0x8235`, także taki, który sam się skasował.
6. `0x820A` ponad 15 K poniżej `0x8223` i nie więcej niż ok. 3 K nad `0x4206` przez ponad 30 min stabilnej pracy: brak przegrzania tłoczenia, prawdopodobnie praca na mokro [W]. W zapisie 07–14.12.2026 tak było przez 99 % stabilnego grzania.
7. COP poniżej 1,5 przez godzinę ciągłej pracy bez grzałki (moc z przepływu i ΔT ÷ `0x8411`) – także wtedy, gdy `0x8235` = 0: 09–10.11.2026 pompa pracowała 17,7 h bez kodu błędu z COP 0,76.

## Praca 07–14.12.2026: COP w stanie ustalonym i niskie tłoczenie

Źródło: eksport historii HA 07.12 23:30 – 14.12 11:05 (148 encji); analiza i tabela: [`analizy/2026-12-14-tydzien-1.md`](../analizy/2026-12-14-tydzien-1.md), sekcja 5.5, odtwarzana skryptem `tools/room_sensor_report.py`. Fakty [**L**], wnioski [**W**]. Błędów 4xx w tym okresie nie było; jedyny kod to 919 (dezynfekcja bez grzałki).

- **Stan ustalony** = sprężarka pracuje ≥ 8 min, w ostatnich 30 min bez odszraniania, CWU i grzałki: 3722 min. Ciepło z `0x42E9` × ΔT, prąd z `0x8411`: **COP 2,36** przy zasilaniu ok. 30,5 °C i −1…+3 °C na zewnątrz; w każdym zakresie 15–60 Hz 2,1–2,4. Dobowy COP z liczników: 2,0–2,3, więc starty, odszranianie i postój to niewielka część strat.
- Moc cieplna na 1 Hz: **47–56 W/Hz** (07/08.11.2026 przy wodzie 32–34 °C: 65–85 W/Hz).
- Kontrola ΔT: przy stojącej sprężarce i pracującej pompie `0x4238` − `0x4236` = −0,03 K (p10–p90 −0,1…0 K), czyli ΔT jest wiarygodne do ok. 0,1 K.
- **Tłoczenie `0x820A` przez 99 % stabilnej pracy ponad 15 K poniżej celu `0x8223`** (mediana 32,4 °C przy celu ok. 66 °C), 0,2–0,5 K nad `0x4206`; `0x8280` średnio 31,6 °C. Wyjątek: długa praca na 55–66 Hz przy −8…−10 °C (14.12.2026 02:00–05:00), tłoczenie 57–68 °C.
- Ładowanie CWU (zasilanie 45–55 °C): COP 2,2–2,3, prawie tyle samo co ogrzewanie wodą o 15–20 K chłodniejszą.

Wniosek [W]: brak przegrzania tłoczenia przy niskim COP wskazuje na pracę sprężarki na mokro (zawór EEV zbyt otwarty lub nieszczelny, albo za dużo czynnika). To łagodniejsza postać objawu z 09.11.2026 10:35 („tłoczenie 27–31 °C przy celu 62 °C”). Do potwierdzenia: `0x8229` w eksporcie i pomiar serwisowy (ciśnienia ssania i tłoczenia, przegrzanie, dochłodzenie, ilość czynnika). Sprężarka i zawór 4-drożny są nowe (ok. 24.11.2026), a obieg był wtedy napełniany od nowa (drugi raz w ciągu dwóch miesięcy, poprzednio 28.09.2026).

**Przed awarią i po naprawie w tych samych warunkach (średnie godzinowe HA, 08.10–14.12.2026) [L].** Drugi eksport (141 encji): do 04.12.2026 statystyki godzinowe, potem pojedyncze odczyty uśrednione do godzin. Godziny ogrzewania = sprężarka średnio ≥ 15 Hz, przyrost licznika ogrzewania HA > 0,05 kWh, bez CWU w tej i sąsiednich godzinach i bez fikcyjnej grzałki (`0x8414` − `0x8411` > 0,5 kWh). Liczniki HA działają od 16.10, więc „przed awarią” = 17.10–06.11. Tabela i definicje: [`tools/hp_period_compare.py`](../tools/hp_period_compare.py).

| T zewn. | Okres | Godzin | Zasilanie `0x4238` [°C] | Sprężarka [Hz] | COP `0x4427`/`0x8414` | W/Hz | `0x8223` − `0x820A` [K] | `0x820A` − `0x4238` [K] | `0x820A` − `0x4206` [K] | `0x8218` − `0x8204` [K] |
|---|---|---|---|---|---|---|---|---|---|---|
| −3…0 °C | 17.10–06.11 | 23 | 33,4 | 33 | 2,44 | 69 | 25 | **13,0** | **8,1** | −1,1 |
| −3…0 °C | 04–14.12 | 59 | 32,9 | 33 | 2,01 | 53 | 35 | **2,8** | **1,4** | −0,4 |
| 0…+3 °C | 17.10–06.11 | 31 | 33,9 | 26 | 2,73 | 84 | 18 | **17,5** | **10,6** | −2,2 |
| 0…+3 °C | 04–14.12 | 20 | 33,2 | 32 | 2,22 | 59 | 33 | **3,2** | **1,4** | −0,5 |
| +3…+6 °C | 17.10–06.11 | 35 | 34,3 | 23 | 2,86 | 91 | 16 | **17,4** | **10,1** | −2,0 |
| +3…+6 °C | 04–14.12 | 7 | 28,9 | 18 | 2,13 | 53 | 32 | **0,6** | **−0,2** | +1,4 |
| całość | 07–09.11 (awaria) | 38 | 30,5 | 49 | 1,06 | 37 | 3 | 36,7 | 20,4 | 0,0 |

- **Luka do celu tłoczenia była też przed awarią** (16–25 K przy COP 2,4–2,9), więc samo niedochodzenie do `0x8223` nie jest dobrym wskaźnikiem usterki tej jednostki; wskazują ją różnice niżej. Historii sprzed 08.10.2026 nie ma (właściciel, 14.12.2026) [U].
- **Po listopadowej naprawie, przy tej samej temperaturze zewnętrznej:** tłoczenie nad temperaturą zasilania spadło z 13–18 K do 1–3 K, a nad czujnikiem czynnika w jednostce hydro (`0x4206`) z 8–11 K do ok. 1 K. Ciepło na 1 Hz spadło o 23 %, 30 % i 42 %, COP z liczników o 17,6 %, 18,7 % i 25,5 % (kolejne wiersze), a `0x8218` jest bliżej temperatury powietrza. Te same obroty i zasilanie są tylko w wierszu −3…0 °C; w 0…+3 °C sprężarka pracowała po naprawie szybciej, w +3…+6 °C woda była o 5,4 K chłodniejsza (7 godzin). Przy ładowaniu CWU (woda 39–42 °C) tłoczenie jest nad zasilaniem tak samo jak przed awarią (11,2 i 11,7 K), a COP 2,29 → 2,12 przy pogodzie chłodniejszej o 8 K. Sama temperatura wody tego nie wyjaśnia: 04–05.12.2026 przy ogrzewaniu wodą 39 °C tłoczenie było tylko 2,5 K nad zasilaniem (niżej) [W].
- **Ograniczenia:** godzin z odszranianiem skrypt nie odrzuca (zaburza to zwłaszcza `0x8218`). COP i W/Hz pochodzą z liczników pompy: ciepło z przepływu i ΔT wody 1,0–1,4 K (błąd 0,1 K to 7–10 % ciepła), zero ΔT sprawdzone tylko w grudniu, a między okresami wymieniono w obu jednostkach części DB92 (najpewniej płytki) [W]. Średnie godzinowe mieszają pracę z postojem (postój zaniża średnią różnicę `0x820A` − `0x4206`, więc przed awarią w czasie pracy była co najmniej taka jak w tabeli); w grudniu pompa obiegowa pracowała na PWM ok. 60 % zamiast ok. 95 % (przepływ 19,7 zamiast 29,6 L/min; maksimum PWM 100 % do 24.11, od 03.12 70 %, a właściciel nie zmieniał FSV 4051–4054 [U], więc najpewniej zmiana przy naprawie jednostki wewnętrznej [W]), co wg oceny [W] zmienia COP najwyżej o kilka procent; wszystkie dane są już po naprawie z 28.09.2026.

- **Nastawy v3.1 tego nie wywołały.** Przed ich wprowadzeniem (05.12.2026 ok. 23:45), od 04.12.2026 04:15, na nastawach częściowo fabrycznych (zasilanie 38,9 °C): stan ustalony 1099 min, COP 1,64, tłoczenie 2,5 K nad `0x4238` i 1,5 K nad `0x4206`. Po v3.1 (06–14.12.2026, zasilanie 31,0 °C, ta sama średnia temperatura zewnętrzna): COP 2,38, 3,1 K i 1,4 K [L]. Wyższa woda nie przywracała przegrzania, a niższa podniosła COP [W].

Wniosek [W, niepotwierdzony; właściciel jeszcze mu nie ufa]: brak przegrzania tłoczenia **pojawił się najpewniej z listopadową naprawą**, a nie przed awarią; wielkość spadku COP jest mniej pewna (ograniczenia wyżej). Hipotezy przyczyny: ilość czynnika po ponownym napełnieniu, zawór EEV lub jego sterowanie (część elektroniki też wymieniono), rzadziej sprężarka o innych parametrach. Źle zamocowany czujnik tłoczenia na nowej sprężarce jest mało prawdopodobny, ale nie wykluczony. Za tym przemawia `0x4206` w jednostce hydro, gdzie nie ruszano obiegu chłodniczego (25.11 wymieniono tam płytkę): pokazuje gaz tak samo chłodny. `0x8218` bliżej temperatury powietrza pasowałby do wyższego ciśnienia parowania przy zalanym parowniku, ale ten objaw ma ograniczenia (odszranianie, położenie czujnika, [`outdoor-unit.md`](outdoor-unit.md)). Pierwszy zapis `0x8229` (14.12.2026, 24 min) pokazuje, że sterownik prowadzi zawór EEV1 przez cały zakres 0–480 kroków w tej samej sekwencji rozruchowej co 08.10.2026, a przegrzania tłoczenia nadal nie ma [L]. To kroki zadane, nie zmierzone położenie, więc zapis nie wyklucza zaworu zaciętego mechanicznie ani nieszczelnego [W]. Stan każdego twierdzenia i kroki sprawdzające bez serwisu: raport, sekcja 5.10. Wcześniejsza wersja tego wpisu (14.12.2026) mówiła, że przyczyna istniała już przed awarią; opierała się tylko na luce do celu i jest nieaktualna. Analiza: [`analizy/2026-12-14-tydzien-1.md`](../analizy/2026-12-14-tydzien-1.md), sekcje 5.6–5.7 i 5.10.
