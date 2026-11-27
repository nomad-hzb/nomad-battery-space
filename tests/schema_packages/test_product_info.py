import pytest
from baseclasses import ProductInfo
from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryMetadata

from nomad_battery_space.schema_packages.hzb_bs_package import (
    SeparatorStock,
    m_package,
)
from nomad_battery_space.schema_packages.utilities.product_info import (
    BS_ProductInfo,
)

CLASSES_WITH_PRODUCT_INFO = [
    section.section_cls
    for section in m_package.section_definitions
    if 'product_info' in section.all_sub_sections
]


def test_original_product_info_unchanged():
    assert 'product_amount' not in ProductInfo.m_def.all_quantities


@pytest.mark.parametrize(
    'cls', CLASSES_WITH_PRODUCT_INFO, ids=lambda c: c.__name__
)
def test_all_classes_use_battery_product_info(cls):
    sub_section = cls.m_def.all_sub_sections['product_info']
    assert sub_section.sub_section.section_cls is BS_ProductInfo


def test_order_lists_every_field_with_amount_after_weight():
    order = BS_ProductInfo.m_def.m_annotations['eln'].properties.order
    assert sorted(order) == sorted(BS_ProductInfo.m_def.all_quantities)
    assert order.index('product_amount') == order.index('product_weight') + 1


def test_existing_entry_loads_and_amount_is_stored():
    """product_info stored before the change has no m_def and no amount."""
    stock = SeparatorStock.m_from_dict(
        {
            'name': 'Celgard_2400',
            'product_info': {'product_number': 'C2400', 'product_weight': 2.0},
        }
    )
    archive = EntryArchive(data=stock, metadata=EntryMetadata())
    normalize_all(archive)

    assert isinstance(stock.product_info, BS_ProductInfo)
    assert stock.product_info.product_number == 'C2400'
    assert stock.product_info.product_amount is None

    stock.product_info.product_amount = 100
    reloaded = SeparatorStock.m_from_dict(stock.m_to_dict())
    assert reloaded.product_info.product_amount == 100
