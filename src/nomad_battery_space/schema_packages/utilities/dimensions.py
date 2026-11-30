from nomad.datamodel.data import ArchiveSection
from nomad.metainfo import Quantity, SchemaPackage, Section, SubSection

from .geometry import GeometricalShape

m_package = SchemaPackage()


class DimensionsAndWeights(ArchiveSection):
    """
    Composite subsection combining thickness, mass, and shape information for solid materials.
    """

    m_def = Section(
        label='Dimensions and Weights',
    )

    thickness = Quantity(
        type=float,
        description='Thickness of the solid material.',
        unit='micrometer',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'thickness',
            'defaultDisplayUnit': 'micrometer',
        },
    )
    mass = Quantity(
        type=float,
        description='Mass of the material.',
        unit='gram',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass',
            'defaultDisplayUnit': 'gram',
        },
    )
    shape = SubSection(
        section_def=GeometricalShape,
        description='Geometric shape and dimensions of the material.',
    )


class ElectrodeDimensionsAndWeights(DimensionsAndWeights):
    """
    Dimensions and weights of an electrode sample, extended by the mass of the
    active material. 
    """

    m_def = Section(
        label='Dimensions and Weights',
        a_eln={
            'properties': {
                'order': ['thickness', 'mass', 'active_material_mass', 'shape'],
            },
        },
    )

    active_material_mass = Quantity(
        type=float,
        description='Mass of the active material in this electrode sample.',
        unit='gram',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'active material mass',
            'defaultDisplayUnit': 'gram',
        },
    )


class VolumeAndWeights(ArchiveSection):
    """
    Composite subsection combining mass and volume information for materials and liquids.
    """

    m_def = Section(
        label='Volume and Weights',
    )

    volume = Quantity(
        type=float,
        description='Volume of the material or solution.',
        unit='milliliter',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'volume',
            'defaultDisplayUnit': 'milliliter',
        },
    )
    mass = Quantity(
        type=float,
        description='Mass of the material or solution.',
        unit='gram',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'mass',
            'defaultDisplayUnit': 'gram',
        },
    )


# ============================================================================
# PACKAGE INITIALIZATION
# ============================================================================

m_package.__init_metainfo__()
