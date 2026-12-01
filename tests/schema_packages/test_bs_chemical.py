"""
BS_Chemical extended for chemicals made in-house (tester feedback point 3):
synthesis (with yield), input chemicals, processing, volume/weights,
aggregated elements.
"""

import json
from unittest.mock import MagicMock

import pytest
from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata
from nomad.datamodel.metainfo.basesections.v1 import ProcessStep

from nomad_battery_space.apps.hzb_bat_search_app import class_filter_menus
from nomad_battery_space.schema_packages.hzb_bs_package import (
    ActiveMaterialComponent,
    BS_Chemical,
    BS_ChemicalReference,
    ElectrodeMaterial,
    ElectrodeSheet,
    MaterialSynthesisMethod,
)
from nomad_battery_space.schema_packages.utilities import (
    SampleProcessing,
    VolumeAndWeights,
)
from nomad_battery_space.schema_packages.utilities.helpers import (
    find_reference_cycle,
)


def normalized(data):
    archive = EntryArchive(data=data, metadata=EntryMetadata())
    normalize_all(archive)
    return archive


def chemical(name, elements=(), inputs=()):
    chem = BS_Chemical.m_from_dict(
        {'name': name, 'elemental_composition': [{'element': e} for e in elements]}
    )
    link(chem, *inputs)
    return chem


def link(source, *targets):
    source.chemicals = [BS_ChemicalReference(chemical=t) for t in targets]


def cycle_errors(chem):
    logger = MagicMock()
    chem.normalize(chem.m_root(), logger)
    return [
        c.args[0]
        for c in logger.error.call_args_list
        if 'refers to itself' in c.args[0]
    ]


# ---- Schema ----


def test_has_fields_of_electrode_material_except_precursors():
    """yield_percent moved into synthesis, as it refers to the synthesis."""
    chem_props = set(BS_Chemical.m_def.all_properties)
    material_props = set(ElectrodeMaterial.m_def.all_properties)

    assert material_props - chem_props == {'precursors', 'yield_percent'}
    assert 'yield_percent' in MaterialSynthesisMethod.m_def.all_quantities


def test_new_fields_use_same_sections_as_electrode_material():
    subs = BS_Chemical.m_def.all_sub_sections
    assert subs['synthesis'].sub_section.section_cls is MaterialSynthesisMethod
    assert subs['processing'].sub_section.section_cls is SampleProcessing
    assert subs['volume_and_weights'].sub_section.section_cls is VolumeAndWeights
    assert subs['chemicals'].sub_section.section_cls is BS_ChemicalReference
    assert subs['chemicals'].repeats


def test_chemical_reference_points_to_bs_chemical():
    quantity = BS_ChemicalReference.m_def.all_quantities['chemical']
    target = quantity.type.target_section_def
    assert target.qualified_name() == BS_Chemical.m_def.qualified_name()


def test_order_lists_new_fields():
    order = BS_Chemical.m_def.m_annotations['eln'].properties.order
    for name in [
        'synthesis',
        'processing',
        'volume_and_weights',
        'chemicals',
    ]:
        assert name in order
    assert 'precursors' not in order


def role_suggestions(cls):
    eln = cls.m_def.all_quantities['role'].m_annotations['eln']
    return eln.props['suggestions']


def test_chemical_roles_include_electrode_material_roles():
    old_chemical_roles = {
        'solvent',
        'precursor',
        'dopant',
        'binder',
        'electrolyte salt',
        'additive',
        'other',
    }
    material_roles = set(role_suggestions(ActiveMaterialComponent))
    merged = role_suggestions(BS_ChemicalReference)

    assert set(merged) == old_chemical_roles | material_roles
    assert len(merged) == len(set(merged))


# ---- Existing data ----


def test_existing_purchased_chemical_loads_unchanged():
    """Chemicals stored before the change have none of the new fields."""
    chem = BS_Chemical.m_from_dict(
        {
            'name': 'NMP',
            'elemental_composition': [{'element': e} for e in 'CHNO'],
            'product_info': {'product_number': '328634', 'product_weight': 1000.0},
        }
    )
    archive = normalized(chem)

    assert chem.synthesis is None
    assert chem.processing is None
    assert not chem.chemicals
    assert chem.aggregated_elements == ['C', 'H', 'N', 'O']
    assert archive.results.material.elements == ['C', 'H', 'N', 'O']
    # mass taken over from the product info
    assert chem.volume_and_weights.mass.to('gram').magnitude == 1000.0


def test_product_info_does_not_overwrite_own_mass():
    chem = BS_Chemical.m_from_dict(
        {
            'name': 'NMP',
            'volume_and_weights': {'mass': 250.0},
            'product_info': {'product_weight': 1000.0, 'product_volume': 1000.0},
        }
    )
    normalized(chem)

    assert chem.volume_and_weights.mass.to('gram').magnitude == 250.0
    assert chem.volume_and_weights.volume.to('milliliter').magnitude == 1000.0


def test_existing_role_values_stay_valid():
    ref = BS_ChemicalReference.m_from_dict({'role': 'my own role'})
    assert ref.role == 'my own role'


# ---- Chemicals made in-house ----


def test_binder_solution_made_from_input_chemicals():
    binder = chemical('binder', 'CHF')
    solvent = chemical('NMP', 'CHNO')
    solution = BS_Chemical(
        name='binder solution 10 wt%',
        chemicals=[
            BS_ChemicalReference(chemical=binder, role='binder', mass_fraction=10),
            BS_ChemicalReference(chemical=solvent, role='solvent', mass_fraction=90),
        ],
        synthesis=MaterialSynthesisMethod(
            steps=[ProcessStep(name='stirring', duration=3600)],
            yield_percent=0.98,
        ),
    )
    archive = normalized(solution)

    assert [r.chemical_name for r in solution.chemicals] == ['binder', 'NMP']
    assert solution.aggregated_elements == ['C', 'F', 'H', 'N', 'O']
    assert archive.results.material.elements == ['C', 'F', 'H', 'N', 'O']

    stored = BS_Chemical.m_from_dict(solution.m_to_dict())
    assert stored.synthesis.steps[0].name == 'stirring'
    assert stored.synthesis.yield_percent == pytest.approx(0.98)


def test_processed_chemical_keeps_step_order():
    names = ['spray drying', 'sieving']
    nmc = chemical('NMC111', ['Li', 'Ni', 'Mn', 'Co', 'O'])
    fine = BS_Chemical(
        name='NMC111 fine',
        chemicals=[BS_ChemicalReference(chemical=nmc, role='active material')],
        processing=SampleProcessing(steps=[ProcessStep(name=n) for n in names]),
    )
    normalized(fine)

    assert fine.aggregated_elements == ['Co', 'Li', 'Mn', 'Ni', 'O']
    stored = BS_Chemical.m_from_dict(fine.m_to_dict())
    assert [s.name for s in stored.processing.steps] == names


def test_elements_are_passed_on_through_two_levels():
    """Sheet <- binder solution <- binder: elements of the binder reach the sheet."""
    binder = chemical('binder', 'CHF')
    solution = chemical('binder solution', inputs=[binder])
    normalized(binder)
    normalized(solution)

    sheet = ElectrodeSheet(
        name='sheet', chemicals=[BS_ChemicalReference(chemical=solution)]
    )
    archive = normalized(sheet)

    assert 'F' in sheet.aggregated_elements
    assert 'F' in archive.results.material.elements


# ---- Self-references and cycles ----


def test_self_reference_is_reported_without_recursion():
    chem = chemical('A', 'C')
    link(chem, chem)
    normalized(chem)  # must not raise RecursionError

    errors = cycle_errors(chem)
    assert errors and 'A -> A' in errors[0]


def as_raw_file(entry_id, mainfile):
    """A referenced entry as NOMAD loads it from its raw file: no derived `name`."""
    raw = BS_Chemical()
    EntryArchive(data=raw, metadata=EntryMetadata(entry_id=entry_id, mainfile=mainfile))
    return raw


def test_self_reference_loaded_from_raw_file_shows_names():
    chem = chemical('sulfur carbon powder', 'CS')
    EntryArchive(data=chem, metadata=EntryMetadata(entry_id='a'))
    link(chem, as_raw_file('a', 'scp.archive.json'))

    errors = cycle_errors(chem)
    assert errors and 'sulfur carbon powder -> sulfur carbon powder' in errors[0]


def test_cycle_member_without_name_shows_file_name():
    a = chemical('A')
    EntryArchive(data=a, metadata=EntryMetadata(entry_id='a'))
    b = as_raw_file('b', 'b.archive.json')
    link(a, b)
    link(b, a)

    errors = cycle_errors(a)
    assert errors and 'A -> b.archive.json -> A' in errors[0]


def test_cycle_over_two_chemicals_is_reported():
    a, b = chemical('A', 'C'), chemical('B', 'H')
    link(a, b)
    link(b, a)
    normalized(a)
    normalized(b)

    errors = cycle_errors(a)
    assert errors and 'A -> B -> A' in errors[0]


def test_cycle_not_including_self_terminates_without_error():
    a, b, c = chemical('A'), chemical('B'), chemical('C')
    link(a, b)
    link(b, c)
    link(c, b)
    normalized(a)

    assert cycle_errors(a) == []


def test_chain_without_cycle_has_no_error():
    a, b, c = chemical('A'), chemical('B'), chemical('C')
    link(a, b, c)
    link(b, c)
    normalized(a)

    assert cycle_errors(a) == []


def test_sheet_with_self_referencing_chemical_normalizes():
    """Sheets normalize their chemicals; a cycle there must not recurse."""
    chem = chemical('A', 'C')
    link(chem, chem)
    sheet = ElectrodeSheet(
        name='sheet', chemicals=[BS_ChemicalReference(chemical=chem)]
    )
    archive = normalized(sheet)

    assert sheet.aggregated_elements == ['C']
    # the sheet's results are not taken over by the chemical
    assert archive.results.material.elements == ['C']


def test_unresolvable_reference_is_skipped():
    def broken(_):
        raise RuntimeError('reference cannot be resolved')

    assert find_reference_cycle(chemical('A'), broken) is None


# ---- Search app ----


def test_search_menu_offers_new_chemical_filters():
    dumped = json.dumps(class_filter_menus['BS_Chemical'].model_dump(), default=str)
    suffix = '#nomad_battery_space.schema_packages.hzb_bs_package.BS_Chemical'
    for path in [
        'data.chemicals.role',
        'data.volume_and_weights.mass',
        'data.volume_and_weights.volume',
        'data.synthesis.yield_percent',
    ]:
        assert f'{path}{suffix}' in dumped
