# Changelog

All notable changes to this plugin will be documented in this file.

## [0.3.0] - 2026-12-17

> **Note on versioning:** From 0.3.0 on, the plugin follows [Semantic Versioning](https://semver.org/) strictly: new features (e.g. new entry types or quantities) increase the minor version, bug fixes the patch version. Releases 0.2.4–0.2.6 contained new features and changes to the data model but were released as patch versions; their version numbers are kept because released Oasis images refer to them.

### Added
- **Pouch cell**: New entry type `PouchCellBattery` ("HZB Battery: Pouch Cell") in `hzb_bs_assembly_package`, based on `BatterySample`
- **Search App**: new "Pouch Cell" filter menu

### Changed
- **Documentation** updated to the data model of 0.2.6 and 0.3.0
  - Chemical: purchased or made in-house, with input chemicals, synthesis (incl. yield) and processing; electrode sheets list all their components under `chemicals`
  - Electrode Material described as deprecated (replaced by Chemical) and removed from overview, workflow and diagrams
  - Links between entries: derived chemicals are linked via `chemicals` + `processing`, electrolyte and separator stocks via `precursors` + `processing`; extended list of chemical roles
  - New fields: processing steps of electrode sheets and samples, active material mass (Electrode Dimensions and Weights), product amount
  - Pouch cell added to the battery cell types

### Fixed
- **Dimensions and weights**: In the GUI, the subsection `dimensions_and_weights` no longer offers `ElectrodeDimensionsAndWeights` as a selectable subtype; both now derive from a common base `BaseDimensionsAndWeights`. The electrode variant is labeled "Electrode Dimensions and Weights"

## [0.2.6] - 2026-12-01

### Added
- **Chemicals made in-house**: `BS_Chemical` now also describes chemicals made in-house (e.g. binder solution, synthesized or spray-dried active material)
  - New subsections `chemicals` (input chemicals with role and amounts), `synthesis` (`MaterialSynthesisMethod`), `processing` (`SampleProcessing`) and `volume_and_weights`
  - Elements of the input chemicals are aggregated into `aggregated_elements` and the search results
  - Circular references between chemicals (A → A, A → B → A) are detected and reported as an error
  - Mass and volume are copied from `product_info` if not set
  - The roles of chemicals were combined with the roles of `ElectrodeMaterial` components
- **Synthesis yield**: New quantity `yield_percent` in `MaterialSynthesisMethod`
- **Processing steps for electrode sheets and samples**: New `processing` subsection (`SampleProcessing`) in `ElectrodeSheet` and `ElectrodeSample` (e.g. casting, drying, calendering, cutting)
- **Product amount**: New `BS_ProductInfo` (schema package entry point `hzb_utilities_product_info`) with `product_amount` (number of pieces, e.g. a pack of separator sheets); used as `product_info` in all battery entry types
- **Active material mass**: `ElectrodeSample` has `active_material_mass` in its `dimensions_and_weights` (`ElectrodeDimensionsAndWeights`); battery cells show it as read-only `working_electrode_active_material_mass`, taken from the working electrode
- **Separator layers**: New quantity `separator_layers` (number of stacked separator layers) in `BatterySample` and `CoinCellBattery`
- **Search App**: New filters
  - Chemical: volume/mass, chemical references and synthesis yield
  - Electrode Sample: active material mass
  - Battery cells: active material mass of the working electrode, number of separator layers
  - Product info: product amount
- **Entry type category "HZB Battery"**: All battery entry types are grouped under their own filter chip in the "Create entry" dialog
- **Dashboards**: New dashboard entry points `changelog_dashboard` ("Changelog") and `maintenance_dashboard` ("Maintenance") that render external Markdown pages (Oasis changelog, maintenance notes) in the NOMAD look, incl. light/dark theme
  - New dependencies: `httpx`, `markdown-it-py`
- **Documentation**: New tutorial page "Workflow" describing how to document battery samples step by step

### Changed
- `ElectrodeMaterial` is replaced by `BS_Chemical` and hidden from "Create entry"; existing entries stay readable and editable until they are migrated
- Documentation: Tutorial overview rewritten; the homepage link points to the HZB battery NOMAD Oasis
### Fixed
- The entry name of new entries is now the name of the sample instead of the file name (search, project overview, reference selection). Workaround for NOMAD not updating `entry_name` after deriving `name` from the file name; applied to all battery entry types and `BS_Measurement`

### Removed
- Outdated tutorial pages "Register battery sample" and "Register coin cell sample"

## [0.2.5] - 2026-11-13

### Changed
- **Documentation**: Rewritten for the current data model (chemical, stocks, samples, battery cells, measurements); the descriptions of the deprecated depricated entry type classes were removed
  - New pages: links between entries (incl. precursors/processing workflow), measurements, reference of entry types and shared sections
  - Coin cell setup visualization and schema class diagram included in the overview
  - Schema class diagram updated to the current data model (precursors/processing, synthesis of separator stock, pure substance sections, corrected units)
  - Theme aligned with the current NOMAD documentation (Material for MkDocs 9, light/dark mode, NOMAD logo); removed outdated header override and the `polyfill.io` script
- Dev dependencies: `mkdocs-material` is no longer pinned to 8.1.1; added `mkdocs-glightbox`
- README: repository URL and contacts updated

### Fixed
- `SeparatorSample` no longer overwrites its own thickness with the thickness of its separator stock; the stock thickness is only used if no thickness is set (same as `ElectrodeSample`)
- New ELN entries are prefilled: `ElectrolyteStock.state` with `Liquid` and `CoinCellBattery.case_crimp` with `manual` (default moved to the ELN annotation and the entry template)

### Removed
- Tests and test data for the deprecated data model; coin cell tests updated to the current model, new tests for element aggregation along the preparation chain and for thickness inheritance

## [0.2.4] - 2026-10-30

### Added
- **Search App**: 
  -  New filter `Project Name` 
  -  `authors` column in search results
- **Precursor/processing relation for derived samples**: `ElectrodeMaterial`, `ElectrolyteStock` and `SeparatorStock` can now be derived from other entries of the same type by processing (e.g. spray drying)
  - New `precursors` subsection with typed references (`ElectrodeMaterialReference`, `ElectrolyteStockReference`, `SeparatorStockReference`)
  - New `processing` subsection (`SampleProcessing`) describing steps and instruments
  - Elements of precursors are included in `aggregated_elements`
- **Processing utilities package**: New `hzb_utilities_processing` schema package entry point 
- **Measurement entry**: New `hzb_bs_measurement` schema package with `BS_Measurement` ("HZB Battery: Measurement")
  - Raw data files of any format (e.g. `.dta`, `.nxs`) can be uploaded; they are stored, not parsed
  - Links to one or more measured samples via `BS_SampleReference`, which accepts all battery samples (by reference or by sample ID)
- `ElectrolyteStock` and `SeparatorStock`: `elemental_composition` and `pure_substance` are now added to the ELN
- **Mass/volume from product info**: Mass and volume from `product_info` are copied into `dimensions_and_weights` / `volume_and_weights` if not set
- **SeparatorStock synthesis**: New `synthesis` subsection (`MaterialSynthesisMethod`)
- **Ontology links**: Links to CHEBI, PATO, EMMO electrochemistry and TFSCO terms for several classes and quantities
- **Documentation**: Coin cell setup visualization (`docs/diagrams/Coincell_setup_visualization.png`)

### Changed
- **Compatibility with NOMAD 2.0.0**
- **Search App**: Renamed from "BS ELN" to "Battery Data Space Search"; the `upload_name` column is shown as "Project name"
- **Search App**: Filter groups are named by human-readable labels (e.g. "Electrode Material" instead of "ElectrodeMaterial Properties"); simplified creation of class filter menus
- `ElectrodeSample` only inherits the thickness of its electrode sheet if no thickness is set yet
- Dependencies: Python >= 3.11 required, `pymatgen-core>=2026.10.16` constraint

### Fixed
- Repository URL in `pyproject.toml` now points to `nomad-hzb/nomad-battery-space`

## [0.2.3] - 2026-08-04

### Added
- **Schema class diagrams**: D2 format diagrams for visual documentation of schema relationships

### Changed
- **Search App**: Refined and improved search interface with enhanced filter functionality
- **Result columns**: Improved column configuration and display in search results
- **BS_Chemical filter group**: Aligned filter structure for better organization
- **Voila Finder App**: Stability improvements and CI/CD fixes

### Fixed
- Multiple CI/CD pipeline issues and GitHub Actions compatibility
- Added constraint dependencies for pymatgen-core

## [0.2.2] - 2026-07-23

### Added
- **Voila Finder App**: New search application for discovering and launching Voila notebooks
- **BS_VoilaNotebook Schema**: Extended Voila notebook schema for batch notebook uploads
- **Voila launch functionality**: Direct launch of Voila dashboards from search results

### Fixed
- Error handling for non-jupyter file uploads in Voila notebook validation

## [0.2.1] - 2026-07-20

### Fixed
- Bug fix for 'notes' field in ElectrolyteStock schema
- Fixed default value 'manual' in case_crimp for coin cells

## [0.2.0] - 2026-07-10

### Added
- **Search App Interface**: New search app with filter menus for battery data discovery
- **CoinCellBattery search filters**: Specialized search filters for coin cell batteries
- **Electrolyte Search Filters**: Advanced search filters for Electrolyte classes
- **BS_ChemicalReference properties**: Extended chemical reference properties in search app
- **OPTIMADE filter support**: Integration with OPTIMADE for materials discovery
- **Filter submenus**: Hierarchical filter menus for various schema classes 
- **Histogram data thickness filters**: Data analysis filters for material properties 
- **Search functionality**: Author filtering and type-based search capabilities 

### Changed
- **Utilities Subpackage**: Reorganized helper classes and utilities structure 
- **Redesigned filter menus**: Improved UX for search app with better organization
- **Class filter menus structure**: Enhanced class filtering hierarchy
  
### Fixed
- Removed unnecessary chemicals filter from SeparatorSample filters
- Fixed imports for nomad classes (Ruff linting)
- Various code improvements and test fixes

## [0.1.1] - 2026-06-25

### Added
- **New Data Model**: Complete refactoring of battery components data model based on **3-tier electrode architecture**
  - Restructured entire battery components package with new hierarchical design
  - Created new ``hzb_bs_assembly_package`` and enhanced ``hzb_bs_package``
  - Deprecated old battery assembly and sample packages
- **Automatic element aggregation**: Improved ``aggregated_elements`` resolution for all battery components 
- **Dimension/Mass/Volume**: Restructured component property storage 
- **ProductInfo/Supplier fields**: Extended all battery entity classes with supplier information 
- **Enhanced filter menus**: Improved search and discovery capabilities
- **Casting procedure dropdown**: Added suggestions for ElectroSheet casting procedures 

### Changed
- Pure substance field made more flexible across schemas
- Hierarchical ``aggregated_elements`` improved
- Dependencies: Pinned nomad-baseclasses to v1.0.1

### Fixed
- Description fields validation fixes
- Code improvements and linting fixes

## [0.1.0] - 2026-04-17

### Added
- Imported HZB baseclasses for reusing standardized data schemas
- Added **Voila schema** support for interactive visualizations and batch upload functionality
  
### Initial Release
This release was a snapshot of the existing development state. 
The foundational work was done in the development phase (Nov 2025 - Apr 2026):

- **Battery Cell Schemas**: CoinCellBattery, PouchCell, and CylindricalCell schemas 
- **Battery Component Classes**: Anode, Cathode, Electrolyte, and Separator schemas
- **Component References**: Schema for tracking battery component dependencies 
- **Testing Infrastructure**: Pytest test suite with reference validation
- **Documentation**: Initial documentation structure and sample registration
- **Code Quality**: Ruff linting fixes, code refactoring, and mandatory field validation

