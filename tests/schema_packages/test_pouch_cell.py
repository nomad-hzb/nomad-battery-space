import json
import os

import pytest
from nomad.client import normalize_all, parse
from nomad.datamodel import EntryArchive, EntryMetadata

from nomad_battery_space.schema_packages.hzb_bs_assembly_package import (
    PouchCellBattery,
)


def test_pouch_cell_from_archive():
    path = os.path.join('tests', 'data', 'pouch_cell.archive.yaml')

    archive = parse(path)[0]
    normalize_all(archive)
    data = archive.data

    assert isinstance(data, PouchCellBattery)
    assert data.assembly == 'semi-automatic'
    assert data.stack_type == 'wound'
    assert data.number_of_layers == 13
    assert data.pouch_length.to('mm').magnitude == 60
    assert data.pouch_width.to('mm').magnitude == 40
    assert data.pouch_height.to('mm').magnitude == 4.5


def test_number_of_layers_replaces_separator_layers():
    """For pouch cells 'number of layers' counts the whole stack, so the
    separator-only count of the base class is hidden in the ELN."""
    eln = PouchCellBattery.m_def.m_annotations['eln']

    assert 'separator_layers' in eln.hide
    assert 'separator_layers' not in eln.properties.order
    assert 'number_of_layers' in eln.properties.order


def test_assembly_rejects_unknown_value():
    cell = PouchCellBattery(lab_id='PC_002', name='pouch_cell_02')
    with pytest.raises((TypeError, ValueError)):
        cell.assembly = 'robot'


def test_battery_id_is_required():
    cell = PouchCellBattery(name='pouch_cell_03')

    with pytest.raises(ValueError, match='battery ID'):
        cell.normalize(EntryArchive(data=cell, metadata=EntryMetadata()), None)


def test_pouch_cell_in_search_app():
    from nomad_battery_space.apps.hzb_bat_search_app import (
        class_filter_menus,
        hzb_bat_search_app,
    )

    qualified = (
        'nomad_battery_space.schema_packages.hzb_bs_assembly_package.PouchCellBattery'
    )
    assert f'*#{qualified}' in hzb_bat_search_app.search_quantities.include

    menu = json.dumps(class_filter_menus['PouchCellBattery'].model_dump(), default=str)
    for quantity in (
        'assembly',
        'stack_type',
        'number_of_layers',
        'pouch_length',
        'pouch_width',
        'pouch_height',
    ):
        assert f'data.{quantity}#{qualified}' in menu
