# Data Model Overview

The `nomad-battery-space` plugin documents battery research along the way a cell is
actually built in the lab: from purchased or self-made chemicals, via cast sheets and
mixed stocks, to the pieces that go into a cell, and finally to the assembled cell and the
measurements done on it.

Every step is its own ELN entry. Entries are connected by **references**, so each cell can
be traced back to the materials and chemicals it was made from.

## The preparation chain

```mermaid
flowchart LR
    subgraph Chain ["Any entry of the chain"]
        direction LR
        CH[Chemical]

        subgraph Stock ["Stock (batch level)"]
            ES[Electrode Sheet]
            EL[Electrolyte Stock]
            SE[Separator Stock]
        end

        subgraph Sample ["Sample (cell level)"]
            EDS[Electrode Sample]
            ELS[Electrolyte Sample]
            SES[Separator Sample]
        end

        CELL[Battery Cell]

        CH -. made from .-> CH
        CH --> ES
        CH --> EL
        CH --> SE
        EL -. processing .-> EL
        SE -. processing .-> SE
        ES -- cut from --> EDS
        EL -- taken from --> ELS
        SE -- cut from --> SES
        EDS --> CELL
        ELS --> CELL
        SES --> CELL
    end

    M[Measurement]
    Chain -. measured .-> M
```

The model has three levels:

| Level | Entry types | What it represents |
|---|---|---|
| **Chemical** | [Chemical](component_types.md#chemical) | A substance bought from a supplier or made in-house (e.g. an active material, a binder solution), the starting point of every chain. |
| **Stock** | [Electrode Sheet](component_types.md#electrode-sheet), [Electrolyte Stock](component_types.md#electrolyte-stock), [Separator Stock](component_types.md#separator-stock) | A batch that is synthesized, mixed or bought once and used for many cells. |
| **Sample** | [Electrode Sample](component_types.md#electrode-sample), [Electrolyte Sample](component_types.md#electrolyte-sample), [Separator Sample](component_types.md#separator-sample) | The individual piece that goes into one cell: a punched electrode, a dosed amount of electrolyte, a cut separator. |

The former *Electrode Material* is replaced by the chemical and only kept for existing
entries, see [Electrode Material (deprecated)](component_types.md#electrode-material).

On top of these, the [battery cell](cell_assembly_types.md) entries combine the samples
into an assembled cell: either the generic battery sample or a specialized type for a
specific cell format.

[Measurements](measurements.md) store raw data files and can be linked to **any** entry type of
the chain.

??? example "Example: coin cell set-up (click to expand)"
    How the entries are used for a coin cell: on the left the entries you create before
    the assembly, on the right the coin cell entry, which references the samples in their
    roles (working, counter and reference electrode, electrolyte, separator).

    Click the image to enlarge it.

    ![Coin cell set-up: entries before assembly and their roles in the coin cell](../diagrams/Coincell_setup_visualization.png)

## Design principles

- **One entry per physical object.** A stock is created once and referenced by every
  sample cut from it. Properties are stored in one place.
- **Traceability by reference.** Entries point to their inputs. The links are listed in
  [Links between entries](reference_model.md).
- **Derived samples keep their type.** A spray-dried active material is again a
  chemical, a dried electrolyte again an electrolyte stock, linked to the original by a
  [processing](reference_model.md#derived-from-another-entry-precursors-and-processing)
  step. This way, intermediates can be measured too.
- **Bought or made.** Every stock and sample can either be made in the lab (with
  chemicals, synthesis or processing) or bought (with
  [product information](../reference/references.md#product-info)).
- **Searchable composition.** The chemical elements of all inputs are collected upwards,
  so a cell can be found by the elements of its electrodes and electrolyte. See
  [Aggregated elements](reference_model.md#aggregated-elements).

## Class diagram

??? info "Class diagram of all entry types (click to expand)"
    All entry types with their fields and the links between them, grouped by chemicals,
    synthesis, electrode, electrolyte, separator and battery. The shared help sections
    are shown at the bottom.

    Click the image to enlarge it.

    ![Class diagram of the nomad-battery-space entry types](../diagrams/BS_schema_class_diagram.svg)

    Not yet shown in the diagram: [precursors and processing](reference_model.md#derived-from-another-entry-precursors-and-processing)
    and [measurements](measurements.md). The pouch cell is planned and not available yet.

## Where to go next

- [Materials and Components](component_types.md): all chemical, stock and sample entry types with their fields.
- [Links between entries](reference_model.md): how entries reference each other, and which values are filled automatically.
- [Battery Cells](cell_assembly_types.md): the generic battery sample and the specialized cell types.
- [Measurements](measurements.md): uploading raw data files and linking them to samples.
