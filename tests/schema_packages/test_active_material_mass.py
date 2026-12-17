import json

import pytest
from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata

from nomad_battery_space.apps.hzb_bat_search_app import class_filter_menus
from nomad_battery_space.schema_packages.hzb_bs_assembly_package import (
    CoinCellBattery,
    PouchCellBattery,
)
from nomad_battery_space.schema_packages.hzb_bs_package import (
    BatterySample,
    ElectrodeSample,
    ElectrodeSheet,
    SeparatorSample,
    SeparatorStock,
)
from nomad_battery_space.schema_packages.utilities import (
    DimensionsAndWeights,
    ElectrodeDimensionsAndWeights,
)

CELLS = [BatterySample, CoinCellBattery, PouchCellBattery]


def normalized(data):
    archive = EntryArchive(data=data, metadata=EntryMetadata())
    normalize_all(archive)
    return data


def eln_order(section_def):
    return section_def.m_annotations['eln'].properties.order


# ---- Electrode sample ----


def test_only_electrode_sample_gets_active_material_mass():
    def dims_cls(cls):
        return cls.m_def.all_sub_sections['dimensions_and_weights'].sub_section

    assert dims_cls(ElectrodeSample).section_cls is ElectrodeDimensionsAndWeights
    for cls in (ElectrodeSheet, SeparatorStock, SeparatorSample):
        assert dims_cls(cls).section_cls is DimensionsAndWeights
    assert 'active_material_mass' not in DimensionsAndWeights.m_def.all_quantities


def test_order_lists_every_field_with_active_mass_after_mass():
    order = eln_order(ElectrodeDimensionsAndWeights.m_def)
    section = ElectrodeDimensionsAndWeights.m_def
    assert sorted(order) == sorted([*section.all_quantities, *section.all_sub_sections])
    assert order.index('active_material_mass') == order.index('mass') + 1


def test_existing_electrode_sample_loads():
    sample = ElectrodeSample.m_from_dict(
        {'name': 'old', 'dimensions_and_weights': {'mass': 0.012}}
    )
    normalized(sample)

    assert isinstance(sample.dimensions_and_weights, ElectrodeDimensionsAndWeights)
    assert sample.dimensions_and_weights.mass.to('mg').magnitude == pytest.approx(12)
    assert sample.dimensions_and_weights.active_material_mass is None


def test_sample_created_by_normalize_supports_active_mass():
    """Thickness copied from the sheet creates the section; it must be the
    electrode variant so that the active mass can be entered."""
    sheet = ElectrodeSheet(
        name='sheet', dimensions_and_weights=DimensionsAndWeights(thickness=50e-6)
    )
    sample = normalized(ElectrodeSample(name='sample', electrode_sheet=sheet))

    assert isinstance(sample.dimensions_and_weights, ElectrodeDimensionsAndWeights)


# ---- Cell ----


def electrode(active_mass_g):
    return ElectrodeSample(
        name='WE',
        dimensions_and_weights=ElectrodeDimensionsAndWeights(
            mass=0.012, active_material_mass=active_mass_g
        ),
    )


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_cell_shows_active_mass_below_working_electrode(cls):
    quantity = cls.m_def.all_quantities['working_electrode_active_material_mass']
    assert 'component' not in (quantity.m_annotations['eln'].m_to_dict() or {})

    order = eln_order(cls.m_def)
    assert (
        order.index('working_electrode_active_material_mass')
        == order.index('working_electrode') + 1
    )


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_cell_takes_active_mass_from_working_electrode(cls):
    cell = normalized(
        cls(lab_id='c1', name='cell', working_electrode=electrode(0.0094))
    )

    mass = cell.working_electrode_active_material_mass
    assert mass.to('mg').magnitude == pytest.approx(9.4)


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_cell_value_is_overwritten_not_edited(cls):
    """A value typed into the archive file is replaced by the electrode's value."""
    cell = cls(
        lab_id='c2',
        name='cell',
        working_electrode=electrode(0.0094),
        working_electrode_active_material_mass=1.0,
    )
    normalized(cell)
    assert cell.working_electrode_active_material_mass.to('mg').magnitude == (
        pytest.approx(9.4)
    )

    no_electrode = normalized(
        cls(lab_id='c3', name='cell', working_electrode_active_material_mass=1.0)
    )
    assert no_electrode.working_electrode_active_material_mass is None


# ---- Search app ----


@pytest.mark.parametrize(
    'menu, quantity',
    [
        (
            'ElectrodeSample',
            'data.dimensions_and_weights.active_material_mass#nomad_battery_space.'
            'schema_packages.hzb_bs_package.ElectrodeSample',
        ),
        (
            'CoinCellBattery',
            'data.working_electrode_active_material_mass#nomad_battery_space.'
            'schema_packages.hzb_bs_assembly_package.CoinCellBattery',
        ),
    ],
)
def test_active_mass_in_search_menus(menu, quantity):
    dumped = json.dumps(class_filter_menus[menu].model_dump(), default=str)
    assert quantity in dumped


def display_unit(quantity):
    return quantity.m_annotations['eln'].m_to_dict().get('defaultDisplayUnit')


def test_masses_displayed_and_stored_in_gram():
    """Active material mass uses gram like the existing mass field."""
    electrode = ElectrodeDimensionsAndWeights.m_def.all_quantities
    cell = BatterySample.m_def.all_quantities
    for quantity in (
        electrode['mass'],
        electrode['active_material_mass'],
        cell['working_electrode_active_material_mass'],
    ):
        assert str(quantity.unit) == 'gram'
        assert display_unit(quantity) == 'gram'
