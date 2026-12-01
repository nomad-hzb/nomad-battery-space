#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

"""
Battery Components Package

Data model for HZB battery components and sample preparation.

Core components:
- BS_Chemical: Purchased or in-house made substances (synthesis, processing)
- ElectrodeMaterial: Synthesized electrode materials (replaced by BS_Chemical)
- ElectrodeSheet: Cast electrode sheets
- ElectrolyteStock: Electrolyte solutions
- SeparatorStock: Separator material

Sample components:
- ElectrodeSample: Prepared electrode samples with geometry
- ElectrolyteSample: Prepared electrolyte samples
- SeparatorSample: Prepared separator samples

Base class:
- BatterySample: Base class for all battery types

Geometry support for samples (CircleGeometry, RectangleGeometry, OtherGeometry)
"""

from typing import TYPE_CHECKING

from nomad.datamodel.data import ArchiveSection
from nomad.datamodel.metainfo.annotations import SchemaAnnotation
from nomad.datamodel.metainfo.basesections.v1 import (
    ReadableIdentifiers,
    SynthesisMethod,
)
from nomad.datamodel.metainfo.eln import ELNSubstance
from nomad.metainfo import (
    Enum,
    Quantity,
    Reference,
    SchemaPackage,
    Section,
    SectionProxy,
    SubSection,
)

if TYPE_CHECKING:
    from nomad.datamodel.datamodel import EntryArchive
    from structlog.stdlib import BoundLogger

from .categories import BatteryDataSpaceCategory
from .utilities import (
    BS_ProductInfo,
    BS_VoilaNotebook,  # noqa: F401 - Re-export for package registration
    CircleGeometry,  # noqa: F401 - Re-export for backward compatibility with old data
    DimensionsAndWeights,
    ElectrodeDimensionsAndWeights,
    GeometricalShape,  # noqa: F401 - Re-export for backward compatibility with old data
    Notes,
    OtherGeometry,  # noqa: F401 - Re-export for backward compatibility with old data
    PrecursorReference,
    ProcessedFromMixin,
    RectangleGeometry,  # noqa: F401 - Re-export for backward compatibility with old data
    SampleProcessing,
    VolumeAndWeights,
)
from .utilities.helpers import (
    collect_and_store_elements,
    copy_product_info,
    display_name,
    find_reference_cycle,
    sync_entry_name,
    validate_required,
)

m_package = SchemaPackage()


# ============================================================================
# BATCH COMPONENTS (Pre-Assembly)
# ============================================================================


class BS_ChemicalReference(ArchiveSection):
    """
    Reference to an initial chemical with automatic name resolution.

    This section allows referencing an initial chemical substance.
    """

    m_def = Section(
        label_quantity='chemical_name',
        a_eln={
            'label': 'Chemical',
            'hide': ['chemical_name'],
        },
    )

    chemical = Quantity(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        type=Reference(SectionProxy('BS_Chemical')),
        description='Reference to the initial chemical substance.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'label': 'chemical',
            'showSectionLabel': True,
        },
    )
    chemical_name = Quantity(
        type=str,
        description='Auto-populated name of the referenced chemical for display in the UI list.',
    )
    role = Quantity(
        type=str,
        description='Role of this chemical in the synthesis or formulation.',
        a_eln=dict(
            component='EnumEditQuantity',
            props=dict(
                # includes the roles of ActiveMaterialComponent (electrode_materials),
                # which BS_Chemical replaces
                suggestions=[
                    'active material',
                    'conductive agent',
                    'binder',
                    'current collector',
                    'solvent',
                    'electrolyte salt',
                    'precursor',
                    'dopant',
                    'additive',
                    'other',
                ]
            ),
        ),
    )
    volume = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000918',
            'https://purl.archive.org/tfsco/TFSCO_00002158',
        ],
        type=float,
        description='Volume of the chemical used.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'volume',
            'defaultDisplayUnit': 'milliliter',
        },
        unit='milliliter',
    )
    mass = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000125',
            'https://purl.archive.org/tfsco/TFSCO_00005020',
        ],
        type=float,
        description='Mass of the chemical used.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass',
            'defaultDisplayUnit': 'gram',
        },
        unit='gram',
    )
    concentration_mol = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000033'],
        type=float,
        description='Molar concentration of the chemical (mol per liter).',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'molar concentration',
            'defaultDisplayUnit': 'mol/l',
        },
        unit='mol/l',
    )
    concentration_mass = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000033'],
        type=float,
        description='Mass concentration by volume (mass per volume).',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass concentration',
            'defaultDisplayUnit': 'g/l',
        },
        unit='g/l',
    )
    fraction = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000033'],
        type=float,
        description='Concentration expressed as a ratio or percentage (mass, volume, or mole fractions). \n'
        'Applicable for both liquids and solids. \n\n'
        'Available units: % (percent), ppm (parts per million).',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'fraction',
            'defaultDisplayUnit': '%',
        },
        unit='dimensionless',
    )
    mass_fraction = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000033'],
        type=float,
        description='Mass of solute per unit mass of total solution.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass fraction (wt%)',
            'minValue': 0,
            'maxValue': 100,
        },
    )
    volume_fraction = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000033'],
        type=float,
        description='Volume of solute per unit volume of total solution.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'volume fraction (% V/V)',
        },
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        # Auto-populate chemical_name from the referenced BS_Chemical's entry metadata
        try:
            if self.chemical:
                if hasattr(self.chemical, 'name') and self.chemical.name:
                    self.chemical_name = self.chemical.name
                elif (
                    hasattr(self.chemical, 'entry_metadata')
                    and self.chemical.entry_metadata
                ):
                    try:
                        self.chemical_name = self.chemical.entry_metadata.entry_name
                    except (AttributeError, TypeError):
                        pass
        except Exception as e:
            logger.error(f'Error normalizing BS_ChemicalReference: {e}')


class MaterialSynthesisMethodReference(ArchiveSection):
    """
    Reference to a research paper or publication related to material synthesis.

    Stores DOI and URL link to the paper.
    """

    doi = Quantity(
        type=str,
        description='Digital Object Identifier (DOI) of the publication.',
        a_eln={
            'component': 'StringEditQuantity',
            'label': 'DOI',
        },
    )
    paper_reference = Quantity(
        type=str,
        shape=['*'],
        description='Direct URL link to the research paper or publication.',
        a_eln={
            'component': 'URLEditQuantity',
            'label': 'paper URL',
        },
    )


# class BS_InstrumentReference(EntityReference):
#     """
#     A section used for referencing an Instrument.
#     """

#     reference = Quantity(
#         type=Instrument,
#         description='A reference to a NOMAD `Instrument` entry.',
#         a_eln=ELNAnnotation(
#             component='ReferenceEditQuantity',
#             label='instrument reference',
#         ),
#     )


class MaterialSynthesisMethod(SynthesisMethod):
    """
    Extended synthesis method for material synthesis with publication references and yield percentage.

    """

    m_def = Section(
        a_eln={
            'hide': ['samples'],
            'properties': {
                'order': [
                    'steps',
                    'instruments',
                    'yield_percent',
                    'references',
                ],
            },
        }
    )

    # instruments = SubSection(
    #     section_def=InstrumentReference,
    #     description="""
    #     A list of all the instruments and their role in this process.
    #     """,
    #     repeats=True,
    # )

    yield_percent = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000720'],
        type=float,
        description='Synthesis yield percentage.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'yield',
            'defaultDisplayUnit': '%',
            'props': {'minValue': 0, 'maxValue': 100},
        },
        unit='dimensionless',
    )

    references = SubSection(
        section_def=MaterialSynthesisMethodReference,
        repeats=True,
        description='Publication references related to this synthesis method.',
    )


class BS_Chemical(ELNSubstance):
    """
    A chemical substance, purchased from a supplier or made in-house.

    Purchased chemicals are described by `product_info`. Chemicals made in-house
    (e.g. a binder solution, a synthesized or spray-dried active material) list
    their inputs in `chemicals` and are described by `synthesis` and/or
    `processing`. They can be used as inputs for electrode sheets, electrolyte
    stocks or other chemicals.

    Replaces ElectrodeMaterial for new data.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        label='HZB Battery: Chemical',
        a_eln={
            'label': 'HZB Battery: Chemical',
            'entry_type': 'Chemical',
            'hide': ['description'],
            'properties': {
                'order': [
                    'name',
                    # "creator",
                    'synthesis',
                    'processing',
                    'volume_and_weights',
                    'elemental_composition',
                    'pure_substance',
                    'chemicals',
                    'product_info',
                ],
                'order_default': [
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    # creator = Quantity(
    #     type=CreatorReference,
    #     description='Person who created this initial chemical entry.',
    #     a_eln={
    #         "component": "AuthorEditQuantity",
    #         "label": "creator",
    #     },
    # )

    # pure_substance = SubSection(section_def=PubChemPureSubstanceSectionCustom)

    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='Input chemicals of the synthesis or processing of this chemical, '
        'with role and amounts.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    synthesis = SubSection(
        section_def=MaterialSynthesisMethod,
        description='Synthesis of a chemical made in-house: steps, instruments and '
        'publication references.',
    )
    processing = SubSection(
        section_def=SampleProcessing,
        description='Further processing of the input chemicals (e.g. spray drying): '
        'ordered steps and instruments.',
    )
    volume_and_weights = SubSection(
        section_def=VolumeAndWeights,
        description='Volume and mass of the chemical. Taken from product info for '
        'purchased chemicals, unless already filled in.',
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased chemicals.',
        a_eln={
            'label': 'product info / supplier',
        },
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.volume_and_weights = copy_product_info(
                self.volume_and_weights,
                self.product_info,
                VolumeAndWeights,
                {'mass': 'product_weight', 'volume': 'product_volume'},
            )

        # `chemicals` refers to the same type, so self-references (A -> A) and
        # cycles (A -> B -> A) are possible. Referenced chemicals are therefore
        # only read (their stored aggregated_elements), never normalized again.
        cycle = find_reference_cycle(self, _input_chemicals)
        if cycle:
            names = ' -> '.join(display_name(c) for c in cycle)
            logger.error(
                f'Chemical refers to itself via its input chemicals: {names}. '
                'Remove the circular reference.'
            )

        # Results are only written for the chemical's own entry, not when it is
        # normalized from a referencing entry (e.g. an electrode sheet)
        collect_and_store_elements(
            self,
            archive if archive is not None and archive.data is self else None,
            chemicals=self.chemicals,
        )


def _input_chemicals(chemical):
    """Referenced input chemicals of a BS_Chemical (for cycle detection)."""
    return [ref.chemical for ref in (chemical.chemicals or []) if ref.chemical]


class ElectrodeMaterialReference(PrecursorReference):
    """
    Reference to an electrode material used as precursor of another electrode material.
    """

    reference = Quantity(
        type=Reference(SectionProxy('ElectrodeMaterial')),
        description='The electrode material this electrode material was derived from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'label': 'precursor material',
            'showSectionLabel': True,
        },
    )


class ElectrodeMaterial(ELNSubstance, ProcessedFromMixin):
    """
    Synthesized electrode material.

    This represents the electrode material created through a synthesis process
    for use in the battery. It includes references to
    initial chemicals used as inputs, composition information, and synthesis
    methodology details.

    An electrode material can also be derived from another electrode material
    by processing (e.g. spray drying), see `precursors` and `processing`.

    Replaced by BS_Chemical: no new entries can be created. Existing entries
    stay readable and editable until they are migrated.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        # Hides the type from "Create new entry" in the GUI. Does not block
        # uploads of archive files.
        a_schema=SchemaAnnotation(enabled=False),
        label='HZB Battery: Electrode Material',
        a_eln={
            'label': 'HZB Battery: Electrode Material',
            'entry_type': 'ElectrodeMaterial',
            'hide': ['description'],
            'properties': {
                'order': [
                    'name',
                    # "creator",
                    'synthesis',
                    'precursors',
                    'processing',
                    'yield_percent',
                    'description',
                    'volume_and_weights',
                    'elemental_composition',
                    'pure_substance',
                    'chemicals',
                    'product_info',
                ],
                'order_default': [
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    # chemical_composition_or_formulas = create_string_quantity(
    #     "chemical composition/formula",
    #     description="Chemical composition or formula of the synthesized electrode material (e.g., LiCoO2, NCA, etc.).",
    # )

    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='References to the chemical substances used as input materials for synthesizing this electrode material.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    synthesis = SubSection(
        section_def=MaterialSynthesisMethod,
        description='Detailed synthesis methodology including steps, instruments, timing, and publication references.',
    )
    precursors = SubSection(
        section_def=ElectrodeMaterialReference,
        repeats=True,
        description='Electrode materials this material was derived from by processing.',
        a_eln={'label': 'precursor materials'},
    )

    yield_percent = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000720'],
        type=float,
        description='Synthesis yield percentage.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'yield',
            'defaultDisplayUnit': '%',
            'props': {'minValue': 0, 'maxValue': 100},
        },
        unit='dimensionless',
    )
    volume_and_weights = SubSection(
        section_def=VolumeAndWeights,
        description='Volume and mass information for the synthesized electrode material.',
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased electrode materials.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.volume_and_weights = copy_product_info(
                self.volume_and_weights,
                self.product_info,
                VolumeAndWeights,
                {'mass': 'product_weight', 'volume': 'product_volume'},
            )

        # Normalize all referenced chemicals to ensure fresh data
        if self.chemicals:
            for chem_ref in self.chemicals:
                if chem_ref.chemical:
                    chem_ref.chemical.normalize(archive, logger)

        # Collect and store elements from all sources, including precursor materials
        collect_and_store_elements(
            self,
            archive,
            chemicals=self.chemicals,
            referenced_components=[p.reference for p in self.precursors],
        )


class ActiveMaterialComponent(ArchiveSection):
    """
    A component material in an electrode sheet.

    This section represents an active material (e.g., cathode material, binder, current collector)
    that is part of the electrode sheet, with its role and mass contribution.
    """

    m_def = Section(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_79d1b273_58cd_4be6_a250_434817f7c261'
        ],
        label_quantity='material_name',
        a_eln={
            'hide': ['material_name'],
        },
    )

    material = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_79d1b273_58cd_4be6_a250_434817f7c261'
        ],
        type=Reference(ElectrodeMaterial.m_def),
        description='Reference to the electrode material used in this component.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'label': 'material',
            'showSectionLabel': True,
        },
    )
    material_name = Quantity(
        type=str,
        description='Auto-populated name of the referenced electrode material for display in the UI list.',
    )
    role = Quantity(
        links=['https://www.ebi.ac.uk/chebi/CHEBI:51086'],
        type=str,
        description='Role of this material in the sheet (e.g., active material, binder, current collector, additive).',
        a_eln=dict(
            component='EnumEditQuantity',
            props=dict(
                suggestions=[
                    'current collector',
                    'binder',
                    'active material',
                    'additive',
                    'conductive agent',
                ]
            ),
        ),
    )
    mass = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000125',
            'https://purl.archive.org/tfsco/TFSCO_00005020',
        ],
        type=float,
        description='Mass of this material component in the sheet.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass',
            'defaultDisplayUnit': 'milligram',
            'units': ['gram', 'milligram', 'microgram'],
        },
        unit='milligram',
    )
    wt_percent = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000125'],
        type=float,
        description='Weight percent (wt%) of this material component in the electrode sheet.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'wt%',
            'minValue': 0,
            'maxValue': 100,
        },
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        # Auto-populate material_name from the referenced ElectrodeMaterial
        try:
            if self.material:
                if hasattr(self.material, 'name') and self.material.name:
                    self.material_name = self.material.name
                elif (
                    hasattr(self.material, 'entry_metadata')
                    and self.material.entry_metadata
                ):
                    try:
                        self.material_name = self.material.entry_metadata.entry_name
                    except (AttributeError, TypeError):
                        pass
        except Exception as e:
            logger.error(f'Error normalizing ActiveMaterialComponent: {e}')


class ElectrodeSheet(ELNSubstance):
    """
    Cast electrode sheet for battery assembly.

    Represents a prepared electrode sheet created through coating/casting.
    Includes multiple active material components (active material, binders,
    current collectors, additives) with their individual roles and masses.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_0f007072_a8dd_4798_b865_1bf9363be627'
        ],
        label='HZB Battery: Electrode Sheet',
        a_eln={
            'label': 'HZB Battery: Electrode Sheet',
            'entry_type': 'ElectrodeSheet',
            'hide': ['description'],
            'properties': {
                'order': [
                    'name',
                    'casting_procedure',
                    'processing',
                    'dimensions_and_weights',
                    'elemental_composition',
                    'pure_substance',
                    'chemicals',
                    'electrode_materials',
                    'product_info',
                ],
                'order_default': [
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    casting_procedure = Quantity(
        type=str,
        description='Procedure used to cast the electrode sheet (e.g., dry casting, spray coating, etc.).',
        a_eln=dict(
            label='casting procedure',
            component='EnumEditQuantity',
            props=dict(
                suggestions=[
                    'Doctor blade casting',
                    'Spray coating',
                    'Dip coating',
                    'Printing',
                    'Dry casting',
                    'Roll casting',
                ]
            ),
        ),
    )

    electrode_materials = SubSection(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_79d1b273_58cd_4be6_a250_434817f7c261'
        ],
        section_def=ActiveMaterialComponent,
        repeats=True,
        description='Components (active materials, binders, current collectors, additives) that make up the electrode sheet.',
        a_eln={
            'label': 'electrode materials',
        },
    )
    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='References to initial chemical substances used as input materials for this electrode sheet.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    processing = SubSection(
        section_def=SampleProcessing,
        description='How this electrode sheet was made and treated: ordered steps (e.g. mixing, casting, drying, calendering) and instruments.',
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased electrode sheets.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    dimensions_and_weights = SubSection(
        section_def=DimensionsAndWeights,
        description='Geometric surface area and mass information for the electrode sheet.',
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.dimensions_and_weights = copy_product_info(
                self.dimensions_and_weights,
                self.product_info,
                DimensionsAndWeights,
                {'mass': 'product_weight'},
            )

        # Normalize all referenced materials and chemicals to ensure fresh data
        if self.electrode_materials:
            for mat_component in self.electrode_materials:
                if mat_component.material:
                    mat_component.material.normalize(archive, logger)

        if self.chemicals:
            for chem_ref in self.chemicals:
                if chem_ref.chemical:
                    chem_ref.chemical.normalize(archive, logger)

        # Collect and store elements from all sources
        collect_and_store_elements(
            self, archive, materials=self.electrode_materials, chemicals=self.chemicals
        )


class ElectrolyteStockReference(PrecursorReference):
    """
    Reference to an electrolyte stock used as precursor of another electrolyte stock.
    """

    reference = Quantity(
        type=Reference(SectionProxy('ElectrolyteStock')),
        description='The electrolyte stock this electrolyte stock was derived from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'label': 'precursor electrolyte stock',
            'showSectionLabel': True,
        },
    )


class ElectrolyteStock(ELNSubstance, ProcessedFromMixin):
    """
    Electrolyte stock solution.

    Extends the baseclasses Electrolyte with stock/batch specific information.
    Contains salts and solvents mixed together for use in battery assembly.
    Tracks state (liquid/solid) and volume.

    An electrolyte stock can also be derived from another electrolyte stock
    by processing (e.g. drying, adding an additive), see `precursors` and `processing`.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_fb0d9eef_92af_4628_8814_e065ca255d59'
        ],
        label='HZB Battery: Electrolyte Stock',
        a_eln={
            'label': 'HZB Battery: Electrolyte Stock',
            'entry_type': 'ElectrolyteStock',
            'hide': ['description'],
            'properties': {
                'order': [
                    'name',
                    'state',
                    'precursors',
                    'processing',
                    'volume_and_weights',
                    'elemental_composition',
                    'pure_substance',
                    'chemicals',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
            state='Liquid',  # TODO: remove from here after the issue is fixed @FAIRmat
        ),
    )

    StateEnum = Enum(['Liquid', 'Solid'])
    state = Quantity(
        type=StateEnum,
        description='Physical state of the electrolyte stock.',
        a_eln={
            'component': 'EnumEditQuantity',
            'label': 'state',
            'default': 'Liquid',
        },
    )
    precursors = SubSection(
        section_def=ElectrolyteStockReference,
        repeats=True,
        description='electrolyte stocks this electrolyte stock was derived from by processing.',
        a_eln={'label': 'precursor electrolyte stocks'},
    )
    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='References to initial chemical substances used as input materials for this electrolyte stock.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased electrolyte stocks.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    volume_and_weights = SubSection(
        section_def=VolumeAndWeights,
        description='Volume and mass information for the electrolyte stock.',
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description=(
            'Chemical elements aggregated from all referenced components for NOMAD search.'
        ),
        a_eln={
            'label': 'aggregated elements',
        },
    )

    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.volume_and_weights = copy_product_info(
                self.volume_and_weights,
                self.product_info,
                VolumeAndWeights,
                {'mass': 'product_weight', 'volume': 'product_volume'},
            )

        # Normalize all referenced chemicals to ensure fresh data
        if self.chemicals:
            for chem_ref in self.chemicals:
                if chem_ref.chemical:
                    chem_ref.chemical.normalize(archive, logger)

        # Collect and store elements from all sources, including precursors
        collect_and_store_elements(
            self,
            archive,
            chemicals=self.chemicals,
            referenced_components=[p.reference for p in self.precursors],
        )


class SeparatorStockReference(PrecursorReference):
    """
    Reference to an separator stock used as precursor of another separator stock.
    """

    reference = Quantity(
        type=Reference(SectionProxy('SeparatorStock')),
        description='The separator stock this separator stock was derived from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'label': 'precursor separator stock',
            'showSectionLabel': True,
        },
    )


class SeparatorStock(ELNSubstance, ProcessedFromMixin):
    """
    Separator material stock.

    Represents a sheet of separator material (e.g., porous polymer,
    ceramic coating) used to separate anode and cathode in the battery.

    A separator stock can also be derived from another separator stock
    by processing (e.g. coating), see `precursors` and `processing`.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_331e6cca_f260_4bf8_af55_35304fe1bbe0'
        ],
        label='HZB Battery: Separator Stock',
        a_eln={
            'label': 'HZB Battery: Separator Stock',
            'entry_type': 'SeparatorStock',
            'hide': ['description'],
            'properties': {
                'order': [
                    'name',
                    'synthesis',
                    'precursors',
                    'processing',
                    'dimensions_and_weights',
                    'elemental_composition',
                    'pure_substance',
                    'chemicals',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    synthesis = SubSection(
        section_def=MaterialSynthesisMethod,
        description='Detailed synthesis methodology including steps, instruments, timing, and publication references.',
    )
    precursors = SubSection(
        section_def=SeparatorStockReference,
        repeats=True,
        description='separator stocks this separator stock was derived from by processing.',
        a_eln={'label': 'precursor separator stocks'},
    )

    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='References to initial chemical substances used as input materials for this separator stock.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased separator stocks.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    dimensions_and_weights = SubSection(
        section_def=DimensionsAndWeights,
        description='Thickness and geometric dimensions of the separator stock.',
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.dimensions_and_weights = copy_product_info(
                self.dimensions_and_weights,
                self.product_info,
                DimensionsAndWeights,
                {'mass': 'product_weight'},
            )

        # Normalize all referenced chemicals to ensure fresh data
        if self.chemicals:
            for chem_ref in self.chemicals:
                if chem_ref.chemical:
                    chem_ref.chemical.normalize(archive, logger)

        # Collect and store elements from all sources, including precursors
        collect_and_store_elements(
            self,
            archive,
            chemicals=self.chemicals,
            referenced_components=[p.reference for p in self.precursors],
        )


# ============================================================================
# SAMPLE COMPONENTS (Cut/Prepared from Batch)
# ============================================================================


class ElectrodeSample(ELNSubstance):
    """
    Prepared electrode sample for battery assembly.

    This is a cut/prepared sample from an ElectrodeSheet with specific
    dimensions and properties for use in the battery assembly.
    The geometry subsection supports multiple shape types (Circle, Rectangle, Other).
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_0f007072_a8dd_4798_b865_1bf9363be627'
        ],
        label='HZB Battery: Electrode Sample',
        a_eln={
            'label': 'HZB Battery: Electrode Sample',
            'entry_type': 'ElectrodeSample',
            'hide': ['pure_substance', 'elemental_composition', 'description'],
            'properties': {
                'order': [
                    'name',
                    'electrode_sheet',
                    'processing',
                    'dimensions_and_weights',
                    'chemicals',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    electrode_sheet = Quantity(
        type=Reference(ElectrodeSheet.m_def),
        description='Reference to the electrode sheet this sample comes from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'showSectionLabel': True,
        },
    )
    processing = SubSection(
        section_def=SampleProcessing,
        description='How this electrode sample was prepared from the sheet: ordered steps (e.g. cutting, drying) and instruments.',
    )
    dimensions_and_weights = SubSection(
        section_def=ElectrodeDimensionsAndWeights,
        description='Geometric shape, dimensions and mass information for the electrode sample.',
    )
    chemicals = SubSection(
        links=['http://purl.obolibrary.org/obo/CHEBI_24431'],
        section_def=BS_ChemicalReference,
        repeats=True,
        description='References to chemical substances used as input materials for this electrode sample.',
        a_eln={
            'label': 'chemicals',
            'showSectionLabel': True,
        },
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased electrode samples.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.dimensions_and_weights = copy_product_info(
                self.dimensions_and_weights,
                self.product_info,
                ElectrodeDimensionsAndWeights,
                {'mass': 'product_weight'},
            )

        # Copy thickness from parent sheet only if child has no own thickness
        if self.electrode_sheet and self.electrode_sheet.dimensions_and_weights:
            parent_thickness = self.electrode_sheet.dimensions_and_weights.thickness
            if parent_thickness is not None:
                if not self.dimensions_and_weights:
                    self.dimensions_and_weights = ElectrodeDimensionsAndWeights()
                if self.dimensions_and_weights.thickness is None:
                    self.dimensions_and_weights.thickness = parent_thickness

        # Normalize referenced components
        if self.electrode_sheet:
            self.electrode_sheet.normalize(archive, logger)
        if self.chemicals:
            for chem_ref in self.chemicals:
                if chem_ref.chemical:
                    chem_ref.chemical.normalize(archive, logger)

        # Collect and store elements from all sources
        collect_and_store_elements(
            self,
            archive,
            chemicals=self.chemicals,
            referenced_components=[self.electrode_sheet],
        )


class ElectrolyteSample(ELNSubstance):
    """
    Prepared electrolyte sample for battery assembly.

    This is a measured amount of electrolyte from the ElectrolyteStock
    for use in a specific battery cell.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_fb0d9eef_92af_4628_8814_e065ca255d59'
        ],
        label='HZB Battery: Electrolyte Sample',
        a_eln={
            'label': 'HZB Battery: Electrolyte Sample',
            'hide': ['elemental_composition', 'pure_substance', 'description'],
            'properties': {
                'order': [
                    'name',
                    'electrolyte_stock',
                    'volume_and_weights',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    electrolyte_stock = Quantity(
        type=Reference(ElectrolyteStock.m_def),
        description='Reference to the electrolyte stock this sample comes from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'showSectionLabel': True,
        },
    )
    volume_and_weights = SubSection(
        section_def=VolumeAndWeights,
        description='Volume and mass information for the electrolyte sample.',
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased electrolyte samples.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.volume_and_weights = copy_product_info(
                self.volume_and_weights,
                self.product_info,
                VolumeAndWeights,
                {'mass': 'product_weight', 'volume': 'product_volume'},
            )

        # Normalize referenced electrolyte_stock
        if self.electrolyte_stock:
            self.electrolyte_stock.normalize(archive, logger)

        # Collect and store elements from all sources
        collect_and_store_elements(
            self, archive, referenced_components=[self.electrolyte_stock]
        )


class SeparatorSample(ELNSubstance):
    """
    Prepared separator sample for battery assembly.

    This is a cut sample from the SeparatorStock for use in a specific
    battery cell assembly.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_331e6cca_f260_4bf8_af55_35304fe1bbe0'
        ],
        label='HZB Battery: Separator Sample',
        a_eln={
            'label': 'HZB Battery: Separator Sample',
            'hide': ['elemental_composition', 'pure_substance', 'description'],
            'properties': {
                'order': [
                    'name',
                    'separator_stock',
                    'dimensions_and_weights',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    separator_stock = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_331e6cca_f260_4bf8_af55_35304fe1bbe0'
        ],
        type=Reference(SeparatorStock.m_def),
        description='Reference to the separator stock this sample comes from.',
        a_eln={
            'component': 'ReferenceEditQuantity',
            'showSectionLabel': True,
        },
    )
    dimensions_and_weights = SubSection(
        section_def=DimensionsAndWeights,
        description='Thickness and geometric dimensions of the separator sample.',
    )

    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased separator samples.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Copy supplier/product values into the volume/mass section
        if self.product_info:
            self.dimensions_and_weights = copy_product_info(
                self.dimensions_and_weights,
                self.product_info,
                DimensionsAndWeights,
                {'mass': 'product_weight'},
            )

        # Copy thickness from parent stock only if child has no own thickness
        if self.separator_stock and self.separator_stock.dimensions_and_weights:
            parent_thickness = self.separator_stock.dimensions_and_weights.thickness
            if parent_thickness is not None:
                if not self.dimensions_and_weights:
                    self.dimensions_and_weights = DimensionsAndWeights()
                if self.dimensions_and_weights.thickness is None:
                    self.dimensions_and_weights.thickness = parent_thickness

        # Normalize referenced components
        if self.separator_stock:
            self.separator_stock.normalize(archive, logger)

        # Collect and store elements from all sources
        collect_and_store_elements(
            self, archive, referenced_components=[self.separator_stock]
        )


# ============================================================================
# BASE BATTERY SAMPLE
# ============================================================================


class BatterySample(ELNSubstance):
    """
    Base class for battery samples - provides common fields for all battery types.

    This is a generalized battery entry that serves as the base for specific
    battery implementations (e.g., CoinCellBattery).
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/battery#battery_68ed592a_7924_45d0_a108_94d6275d57f0'
        ],
        label='HZB Battery: Generic Sample',
        a_eln={
            'label': 'HZB Battery: Generic Sample',
            'entry_type': 'BatterySample',
            'hide': ['pure_substance', 'elemental_composition', 'description'],
            'properties': {
                'order': [
                    'lab_id',
                    'name',
                    'datetime',
                    'working_electrode',
                    'working_electrode_active_material_mass',
                    'counter_electrode',
                    'reference_electrode',
                    'separator',
                    'separator_layers',
                    'electrolyte',
                    'procedure_sketch',
                    'aggregated_elements',
                    'product_info',
                ],
                'order_default': [
                    'description',
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
        ),
    )

    substance_identifiers = SubSection(
        section_def=ReadableIdentifiers, a_eln=dict(label='sample identifiers')
    )
    lab_id = Quantity(
        type=str,
        description="""
        A human readable battery ID that is at least unique for the lab.
        """,
        a_eln=dict(component='StringEditQuantity', label='battery ID', required=True),
    )
    name = Quantity(
        type=str,
        description='The name of the battery entry.',
        a_eln=dict(component='StringEditQuantity', label='battery name', required=True),
    )

    # description = Quantity(
    #     type=str,
    #     description="""
    #     A field for adding additional information about the battery that is not captured
    #     by the other quantities and subsections.
    #     """,
    #     a_eln=dict(
    #         component='RichTextEditQuantity',
    #         label='detailed battery description',
    #         props={"height": 200}, required=False
    #     ),
    # )

    procedure_sketch = Quantity(
        type=str,
        description='Photo or PDF file showing the assembly procedure sketch or technical drawing that documents the battery assembly steps and configuration.',
        a_eln={'component': 'FileEditQuantity'},
    )
    aggregated_elements = Quantity(
        type=str,
        shape=['*'],
        description='Chemical elements aggregated from all referenced components for NOMAD search.',
        a_eln={
            'label': 'aggregated elements',
        },
    )
    product_info = SubSection(
        section_def=BS_ProductInfo,
        description='Product information for supplier/commercially purchased batteries or battery assemblies.',
        a_eln={
            'label': 'product info / supplier',
        },
    )
    # ---- Battery Components ----
    working_electrode = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_fb988878_ee54_4350_9ee9_228c00c3ad35'
        ],
        type=Reference(ElectrodeSample.m_def),
        description='The working electrode sample used in the battery (negative or positive depending on setup).',
        a_eln={'component': 'ReferenceEditQuantity', 'showSectionLabel': True},
    )
    working_electrode_active_material_mass = Quantity(
        type=float,
        unit='gram',
        description='Active material mass of the working electrode. Read-only: taken '
        'from the referenced working electrode sample.',
        a_eln={
            'label': 'active material mass (working electrode)',
            'defaultDisplayUnit': 'gram',
        },
    )
    counter_electrode = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_871bc4a4_2d17_4b88_9b0f_7ab85f14afea'
        ],
        type=Reference(ElectrodeSample.m_def),
        description='The counter/auxiliary electrode sample used in the battery (opposite polarity to the working electrode).',
        a_eln={'component': 'ReferenceEditQuantity', 'showSectionLabel': True},
    )
    reference_electrode = Quantity(
        type=Reference(ElectrodeSample.m_def),
        description='Reference electrode for three-electrode setup (optional).',
        a_eln={'component': 'ReferenceEditQuantity', 'showSectionLabel': True},
    )
    separator = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_331e6cca_f260_4bf8_af55_35304fe1bbe0'
        ],
        type=Reference(SeparatorSample.m_def),
        description='The separator sample separating anode and cathode.',
        a_eln={'component': 'ReferenceEditQuantity', 'showSectionLabel': True},
    )
    separator_layers = Quantity(
        type=int,
        description='Number of separator layers stacked in this cell. All layers are '
        'pieces of the referenced separator sample (same material and dimensions).',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'number of separator layers',
            'props': {'minValue': 1},
        },
    )
    electrolyte = Quantity(
        links=[
            'https://w3id.org/emmo/domain/electrochemistry#electrochemistry_fb0d9eef_92af_4628_8814_e065ca255d59'
        ],
        type=Reference(ElectrolyteSample.m_def),
        description='The electrolyte sample used in the battery.',
        a_eln={'component': 'ReferenceEditQuantity', 'showSectionLabel': True},
    )
    notes = SubSection(
        section_def=Notes,
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:
        super().normalize(archive, logger)
        sync_entry_name(self, archive)

        # Normalize all referenced battery components to ensure fresh data
        if self.working_electrode:
            self.working_electrode.normalize(archive, logger)

        # Read-only copy, always taken from the working electrode sample
        dimensions = (
            self.working_electrode.dimensions_and_weights
            if self.working_electrode
            else None
        )
        self.working_electrode_active_material_mass = getattr(
            dimensions, 'active_material_mass', None
        )
        if self.counter_electrode:
            self.counter_electrode.normalize(archive, logger)
        if self.reference_electrode:
            self.reference_electrode.normalize(archive, logger)
        if self.separator:
            self.separator.normalize(archive, logger)
        if self.electrolyte:
            self.electrolyte.normalize(archive, logger)

        # Validate required lab/battery id
        validate_required(self.lab_id, name='battery ID')

        # Collect and store elements from all referenced components
        referenced_components = [
            self.working_electrode,
            self.counter_electrode,
            self.reference_electrode,
            self.separator,
            self.electrolyte,
        ]
        collect_and_store_elements(
            self, archive, referenced_components=referenced_components
        )


# ============================================================================
# PACKAGE INITIALIZATION
# ============================================================================

m_package.__init_metainfo__()
