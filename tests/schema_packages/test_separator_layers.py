import pytest
from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata

from nomad_battery_space.schema_packages.hzb_bs_assembly_package import (
    CoinCellBattery,
)
from nomad_battery_space.schema_packages.hzb_bs_package import BatterySample

CELLS = [BatterySample, CoinCellBattery]


def eln_order(cls):
    return cls.m_def.m_annotations['eln'].properties.order


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_separator_layers_shown_below_separator(cls):
    assert 'separator_layers' in cls.m_def.all_quantities

    order = eln_order(cls)
    assert order.index('separator_layers') == order.index('separator') + 1


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_existing_cell_loads_without_separator_layers(cls):
    cell = cls.m_from_dict({'lab_id': 'cell_1', 'name': 'old cell'})
    archive = EntryArchive(data=cell, metadata=EntryMetadata())
    normalize_all(archive)

    assert cell.separator_layers is None


@pytest.mark.parametrize('cls', CELLS, ids=lambda c: c.__name__)
def test_separator_layers_round_trip(cls):
    cell = cls(lab_id='cell_2', name='three layers', separator_layers=3)
    reloaded = cls.m_from_dict(cell.m_to_dict())

    assert reloaded.separator_layers == 3


def test_separator_layers_rejects_non_integer():
    cell = BatterySample(lab_id='cell_3', name='invalid')
    with pytest.raises((TypeError, ValueError)):
        cell.separator_layers = 'two'


def test_separator_layers_in_coin_cell_search_menu():
    import json

    from nomad_battery_space.apps.hzb_bat_search_app import class_filter_menus

    menu = json.dumps(class_filter_menus['CoinCellBattery'].model_dump(), default=str)
    assert (
        'data.separator_layers#nomad_battery_space.schema_packages.'
        'hzb_bs_assembly_package.CoinCellBattery'
    ) in menu
