# Battery Cells

A battery cell entry combines the samples that were assembled into one cell: electrodes,
separator and electrolyte.

There are two kinds of cell entries:

- the generic [Battery Sample](#battery-sample), which works for every cell format, and
- [specialized cell types](#specialized-cell-types) for specific formats. They have all
  fields of the battery sample plus fields for their format.

## Battery Sample

**ELN label:** HZB Battery: Generic Sample · **Class:** `BatterySample`

The generic cell entry, used for any cell format. It is also the base of all
[specialized cell types](#specialized-cell-types). Use it for formats that have no
specialized type yet.

| Field | Required | Description |
|---|---|---|
| **battery ID** (`lab_id`) | Yes | Human-readable ID of the cell, unique at least within the lab. Generated automatically when the entry is created, can be overwritten. |
| **battery name** (`name`) | Yes | Name of the entry. |
| **datetime** | | Date and time of assembly. |
| **working electrode** | | The [Electrode Sample](component_types.md#electrode-sample) used as working electrode. |
| **active material mass (working electrode)** | | Read-only, in g. Taken on save from the **active material mass** of the working electrode sample. |
| **counter electrode** | | The [Electrode Sample](component_types.md#electrode-sample) used as counter electrode. |
| **reference electrode** | | Optional, for three-electrode setups. |
| **separator** | | The [Separator Sample](component_types.md#separator-sample). |
| **number of separator layers** (`separator_layers`) | | Number of stacked separator layers, all cut from the referenced separator sample. Not shown for [pouch cells](#pouch-cell). |
| **electrolyte** | | The [Electrolyte Sample](component_types.md#electrolyte-sample). |
| **procedure sketch** | | Photo or PDF of the assembly procedure or a technical drawing. |
| **aggregated elements** | | Filled automatically from all components, see [Aggregated elements](reference_model.md#aggregated-elements). |
| **product info / supplier** | | For bought cells. |
| **sample identifiers** | | Further identifiers (collapsed by default). |
| **notes** | | Free text. |

Electrodes are named by their function in the measurement (working, counter, reference),
not by their polarity: whether the working electrode is the anode or the cathode depends
on the setup.

```yaml
data:
  m_def: nomad_battery_space.schema_packages.hzb_bs_package.BatterySample
  lab_id: BAT_001
  name: half_cell_NMC111_01
  datetime: 2026-01-15T10:30:00Z
  working_electrode: '../upload/archive/mainfile/NMC111_sheet_01_disc_03.archive.yaml#data'
  counter_electrode: '../upload/archive/mainfile/Li_foil_disc_01.archive.yaml#data'
  separator: '../upload/archive/mainfile/Celgard_2400_disc_01.archive.yaml#data'
  electrolyte: '../upload/archive/mainfile/LP30_cell_01.archive.yaml#data'
```

---

## Specialized cell types

A specialized cell type extends the [Battery Sample](#battery-sample) with fields for
one cell format, e.g. the case or the crimping of a coin cell. Electrodes, separator,
electrolyte and the aggregation of elements work the same for all of them.

Currently available:

| Cell type | ELN label | Class |
|---|---|---|
| [Coin Cell](#coin-cell) | HZB Battery: Coin Cell | `CoinCellBattery` |
| [Pouch Cell](#pouch-cell) | HZB Battery: Pouch Cell | `PouchCellBattery` |

More cell types will be added.

### Coin Cell

**ELN label:** HZB Battery: Coin Cell · **Class:** `CoinCellBattery`

A coin cell. It has all fields of the [Battery Sample](#battery-sample), including the
**number of separator layers** and the read-only **active material mass (working
electrode)**, plus:

| Field | Unit | Description |
|---|---|---|
| **case-id** | | Case code: the first two digits are the diameter in mm, the last two the height in 0.1 mm. Suggestions: `2032` (20 mm × 3.2 mm), `2025` (20 mm × 2.5 mm), `operando` (self-built cells for in-situ measurements). Other values are allowed. |
| **case-crimp** | | `manual` (default) or `automatic`. |
| **pressure** | MPa | Crimping pressure. Only used for automatic crimping; for manual crimping it is cleared on save. |

```yaml
data:
  m_def: nomad_battery_space.schema_packages.hzb_bs_assembly_package.CoinCellBattery
  lab_id: CC_001
  name: coin_cell_01
  datetime: 2026-01-15T10:30:00Z
  case_id: '2032'
  case_crimp: automatic
  pressure: 0.8
  working_electrode: '../upload/archive/mainfile/NMC111_sheet_01_disc_03.archive.yaml#data'
  counter_electrode: '../upload/archive/mainfile/Li_foil_disc_01.archive.yaml#data'
  separator: '../upload/archive/mainfile/Celgard_2400_disc_01.archive.yaml#data'
  separator_layers: 2
  electrolyte: '../upload/archive/mainfile/LP30_cell_01.archive.yaml#data'
```

### Pouch Cell

**ELN label:** HZB Battery: Pouch Cell · **Class:** `PouchCellBattery`

A pouch cell: the cell stack is sealed in a flexible foil pouch. It has all fields of the
[Battery Sample](#battery-sample) plus:

| Field | Unit | Description |
|---|---|---|
| **assembly** | | `manual` (default), `semi-automatic` (some steps by machine, e.g. machine stacking with manual sealing) or `automatic` (pilot or production line). |
| **stack type** | | How electrodes and separator are arranged. Suggestions: `stacked`, `Z-folded`, `wound` (flat jelly roll). Other values are allowed. |
| **number of layers** | | Number of layers in the cell stack, counted through the thickness of the cell: electrodes, current collectors and separator. |
| **pouch length** | mm | Outer length of the pouch. |
| **pouch width** | mm | Outer width of the pouch. |
| **pouch height** | mm | Outer height (thickness) of the pouch. |

For pouch cells, **number of layers** counts all layers of the stack, not only the
separator. The field **number of separator layers** of the battery sample is therefore
not shown.

```yaml
data:
  m_def: nomad_battery_space.schema_packages.hzb_bs_assembly_package.PouchCellBattery
  lab_id: PC_001
  name: pouch_cell_01
  datetime: 2026-01-15T10:30:00Z
  assembly: semi-automatic
  stack_type: wound
  number_of_layers: 13
  pouch_length: 60
  pouch_width: 40
  pouch_height: 4.5
  working_electrode: '../upload/archive/mainfile/NMC111_sheet_01_strip_01.archive.yaml#data'
  counter_electrode: '../upload/archive/mainfile/graphite_sheet_01_strip_01.archive.yaml#data'
  separator: '../upload/archive/mainfile/Celgard_2400_strip_01.archive.yaml#data'
  electrolyte: '../upload/archive/mainfile/LP30_cell_02.archive.yaml#data'
```

## Related pages

- [Materials and Components](component_types.md): the samples referenced by a cell.
- [Measurements](measurements.md): attaching measurement data to a cell.
