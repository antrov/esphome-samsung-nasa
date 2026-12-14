# Instructions for AI agents and contributors

This repository is an ESPHome external component (`samsung_nasa`) plus the owner's Samsung EHS heat pump configuration (`samsung_hvac.yaml`).

## Mandatory: keep the catalogue in `catalog/` up to date

`catalog/` is the human-readable catalogue (in Polish) of every NASA message, Home Assistant entity and FSV setting used in `samsung_hvac.yaml`: ID, entity name, units/scaling, what it is, **what it affects**, and where the knowledge comes from. **Every change must be reflected there, in the same commit.**

You MUST update `catalog/` when you:

- add, remove or rename an entity, or change the message / `fsv` / options / filters / unit of an entity in `samsung_hvac.yaml` (or any YAML that represents the owner's installation);
- change a registry in `components/samsung_nasa/nasa/*.py` (`sensors.py`, `binary_sensors.py`, `numbers.py`, `selects.py`, `switches.py`, `text_sensors.py`, `fsv.py`, `nasa_labels.py`) in a way that alters scaling, ranges, options, mappings or labels of an entry that is in use;
- learn something from a log, a manual or a measurement that corrects or extends a description (even when no code changes);
- move a message into the YAML (move its row from `catalog/unused.md` to the right topic file) or retire one (move it back to `unused.md`).

How:

1. Find the row by message ID, e.g. `grep -rn "0x4235" catalog/`. There is one row per NASA message; if a message backs several entities, list all of them in the "Encja" cell as backticked, exact YAML names.
2. Keep six columns per row (ID/device, Encja, Wartości, Co to jest, Na co wpływa, Źr.). The legend and the source tags `M P K L W` are in `catalog/README.md`. Write in Polish.
3. State facts only with a source tag. If you infer, tag it `W` and say what would confirm it. Never invent semantics, ranges or defaults - write "brak próbek" / "nieznane" instead. Log values are examples and must be labelled `log:` with the date. Never put secrets, IP addresses or credentials in the catalogue.
4. Run `python3 tools/check_catalog.py` - it must print `catalog OK` (exit code 0). It checks that every message and entity in the YAML has a row, that no stale rows remain, and that rows have six columns and valid tags.
5. Mention the catalogue update in the commit message.

Entity names determine Home Assistant `unique_id`s (see `MIGRATION.md`). Never rename the 14 migrated entities from the mapping table in `MIGRATION.md`. Rename any other entity only for a good reason (e.g. the name is wrong in meaning), list every rename (old name, new name, reason) in the "Zmiany po migracji" section of `MIGRATION.md`, and keep the old name in the catalogue row as "Wcześniej `…`" (outside the "Encja" cell, which must contain only current names).

## Adding a sensor that is not in the component's registry

`samsung_hvac.yaml` loads the component with `external_components` from GitHub **without `ref`**, i.e. from the default branch (`main`). A change under `components/` reaches the firmware only after it is merged to `main`. A YAML entity whose message is missing from `main`'s registry is built as a "User configured" sensor with no unit, device class or scaling (a temperature of 40.0 shows up as 400).

- Define such a sensor completely in the YAML: `unit_of_measurement`, `device_class`, `state_class`, `accuracy_decimals` and `filters` (see `0x42D8`, `0x4239`). Temperatures need `lambda: return (int16_t)x;` followed by `multiply: 0.1`.
- Do not also add a registry entry on a feature branch: registry filters and YAML filters are concatenated, so a repeated `multiply: 0.1` would divide by 100 once the branch is merged.
- Check with `esphome config samsung_hvac.yaml`: the log says "Auto configured" (registry) or "User configured" (YAML) per message, and the printed config shows the filters that will apply.

## Experiment: room temperature sensors (plan v3.1 -> v3.2 / v4)

The settings plan in `NASTAWY.md` (Polish; v3.1 was rolled out on 2026-12-05) is open-loop: the heat pump runs on the weather-compensation curve only and has no real room sensor (`Zone 1 room temperature` `0x4203` is a constant 20.0 and `Zone 2 room temperature` `0x42D4` is a water temperature, see `catalog/zones.md`; do not use either as a room temperature).

From 2026-12-07 the owner is adding six room temperature sensors, assumed to be Home Assistant entities and not part of `samsung_hvac.yaml`, and uses one reading from the ventilation unit:

| ID | Room | Floor | Heating | Ventilation |
|---|---|---|---|---|
| `climate_02` | Kitchen | ground | underfloor | extract |
| `climate_03` | Living Room | ground | underfloor | supply |
| `Temperature/Humidity Sensor 7B1F` | Study (gabinet) | ground | underfloor | supply |
| `climate_04` | Pantry | ground | none | extract |
| `climate_05` | Bathroom | attic | fan coil, set point 22 C | extract |
| `climate_06` | Children bedroom | attic | fan coil, set point 22 C | supply |
| `sensor.comfoairq_inside_temperature` | not a room: Zehnder ComfoAir Q reading via the Home Assistant integration | - | - | - |

Purpose and status: in plan v3.1 the sensors are **observation only**. The goal is to **verify the v3.1 settings against the measured room temperatures and correct them in the next version, v3.2 or v4**; neither the version nor the scope of the correction is decided, and closed-loop automation is only an option. The supply / extract points come from the owner's ventilation design (table 1.4: design flows, not measurements; transcribed in section 2 of the note) and establish the **direction of the air flow**: on the ground floor (supply 130, extract 170 m3/h) air goes from the living room and study through the house to the kitchen, bathroom, lobby, technical room and pantry; on the attic floor (supply 100, extract 60 m3/h) from three bedrooms to the bathroom; the net 40 m3/h surplus flows down the stairs. So the supply side reads low, the extract side reads high, and a difference between them is not by itself a heating-curve error. The note `NASTAWY-CZUJNIKI.md` (Polish) maps every v3.1 setting to the sensors that test it and to the correction from `NASTAWY.md` section 6.2, and holds the sensor checks and the evaluation criteria.

`sensor.comfoairq_inside_temperature` is, going by third-party descriptions that were not read in full (tag `W`), the **extract air temperature measured inside the unit**: a flow-weighted average of the six extract points of the design (both bathrooms 48 %, kitchen 28 %, lobby and technical room 17 %, pantry 6.5 %) after the duct run, with an unknown offset to the rooms. It is not the temperature of the living rooms. Use it only as a cross-check after its offset to the rooms has been measured.

Status 2026-12-14 (week 1 analysed, report `analizy/2026-12-14-tydzien-1.md`, reproducible with `python3 tools/room_sensor_report.py <export.csv>`): since 2026-12-09 00:36 the owner runs `Heating Curve Shift` −2.5, and the owner declared the resulting room temperatures the target (ground floor about 23 C, attic about 21.3 C, offset-corrected). Sensor offsets from the box test are in section 1.2 of `NASTAWY-CZUJNIKI.md`; apply them before comparing rooms. The v3.2 proposals in section 8 of the report await the owner's decision. The DHW tank has no booster heater (owner, 2026-12-14) although FSV 3031 is On, so `Booster Heater` On means only that the controller adds about 3 kW to its energy counters. Space-heating COP is low in steady running too (report section 5.5: discharge temperature close to the condensing temperature, suspected wet compression); treat it as a possible refrigerant-circuit fault, not a settings problem. The installation is a split system: outdoor unit AE060RXEDEG and hydro unit AE090RNYDEG. Warranty repairs: the 4-way valve was replaced on 2026-09-28 (it was sticking), before HA history begins on 2026-10-08; the compressor and the 4-way valve again in November (service report dated 2026-11-17; the data point to 2026-11-24). Compared hour by hour at the same outdoor temperature (report section 5.7, reproducible with `python3 tools/hp_period_compare.py <export.csv>`), the discharge was 13-18 K above the supply water before the failure and is 1-3 K after the repair; by the unit's own counters the space-heating COP is 18-25 % lower after the repair. The gap to the discharge target existed before as well and is not a fault sign by itself. The missing superheat most likely appeared with the November repair; an earlier note that its cause predated the failure is superseded. The owner does not yet trust these conclusions (2026-12-14): the cause is not established and wet compression (refrigerant charge or EEV) is only a hypothesis. Report section 5.10 says which claims are robust (the missing superheat, from three thermistors) and which are weaker than first written (the size of the COP drop: pump counters, water ΔT of 1.0-1.4 K, defrost hours not excluded, same speed and water in one outdoor band only; `0x8218` near air temperature; "only at low water temperature"), and lists checks the owner can run without the service. Present those as checks and questions, not as conclusions, and do not prepare documents for the service unless the owner asks. The v3.1 settings did not cause it: on 2026-12-04/05, before v3.1, the superheat was already missing and steady COP was 1.64 at 39 C supply; v3.1 raised it to 2.38 (report section 5.8). No FSV controls the EEV or the discharge target. Since 2026-12-14 ~14:55 the firmware polls `EEV1 position` (`0x8229`) every minute: the first 24 minutes (report section 5.9) show the controller commanding 0-480 steps with the same start-up sequence as on 2026-10-08, and still no discharge superheat. `0x8229` is most likely the commanded step count, not a measured position, so it does not show that the valve itself moves freely. The service data sheet was deleted at the owner's request.

Rules for agents:

- Do not wire the sensors into control (no automation, no writes to `Heating Curve Shift` or FSV values) and do not change the values in `NASTAWY.md` section 5 on the strength of them, unless the owner explicitly asks for v3.2 / v4. Propose, do not apply.
- When the owner provides data that includes these sensors, analyse it with sections 3 and 5 of `NASTAWY-CZUJNIKI.md` (settings-to-sensors map and evaluation), record the outcome in `NASTAWY.md` section 10, and update the sensor table in the note (offsets, mounting). Tag facts from the owner `U` and everything inferred `W`; never present a hypothesis as a measurement.
- A v4-style change (new entities in `samsung_hvac.yaml`, e.g. writing FSV over NASA) is covered by the catalogue rule above: move the rows from `catalog/unused.md`, run `python3 tools/check_catalog.py`, and note it in `MIGRATION.md` where it applies.
- Do not put Home Assistant URLs, tokens or IP addresses in the note or the catalogue.

## Other conventions

- Owner-facing documentation (`MIGRATION.md`, `NASTAWY.md`, `NASTAWY-CZUJNIKI.md`, `catalog/`) is in Polish; code, YAML comments and commit messages are in English.
- Secrets live in `secrets.yaml` (git-ignored); never commit them.
- The Samsung manual (`MIM-E03EN.pdf`) is the authoritative source for FSV semantics; `samsung_nasa_protocol.md` is a community-maintained, partly unverified list of NASA codes.
