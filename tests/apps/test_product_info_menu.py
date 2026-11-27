import json
import re

from nomad_battery_space.apps.hzb_bat_search_helper import create_product_info_menu
from nomad_battery_space.schema_packages.utilities.product_info import (
    BS_ProductInfo,
)

# Fields deliberately not offered as search filters (free text, no useful facet)
NOT_IN_MENU = {'product_description'}


def menu_fields() -> set[str]:
    menu = create_product_info_menu('hzb_bs_package', 'SeparatorStock')
    dumped = json.dumps(menu.model_dump(), default=str)
    return set(re.findall(r'data\.product_info\.(\w+)#', dumped))


def test_menu_covers_every_product_info_field():
    """A new field in ProductInfo / BS_ProductInfo must be added to the menu
    (or to NOT_IN_MENU on purpose)."""
    fields = set(BS_ProductInfo.m_def.all_quantities)
    missing = fields - NOT_IN_MENU - menu_fields()
    assert not missing, f'Add to create_product_info_menu: {sorted(missing)}'


def test_menu_has_no_unknown_fields():
    unknown = menu_fields() - set(BS_ProductInfo.m_def.all_quantities)
    assert not unknown, f'Menu refers to fields that do not exist: {sorted(unknown)}'
