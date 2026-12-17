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
Battery Assembly Package

This module implements specific data models for assembled battery cells,
extending the generalized BatterySample with format-specific parameters
(e.g., coin cell, pouch cell, cylindrical cell). Each battery type includes
parameters specific to its assembly and form factor while inheriting
common components (electrodes, separator, electrolyte) from BatterySample.
"""

from typing import TYPE_CHECKING

from nomad.metainfo import (
    Enum,
    Quantity,
    SchemaPackage,
    Section,
)

if TYPE_CHECKING:
    from nomad.datamodel.datamodel import EntryArchive
    from structlog.stdlib import BoundLogger

from .categories import BatteryDataSpaceCategory
from .hzb_bs_package import BatterySample

m_package = SchemaPackage()


class CoinCellBattery(BatterySample):
    """
    Coin cell battery assembly with specific coin cell parameters.

    This extends BatterySample with coin cell-specific assembly parameters
    like case type and crimping method/pressure.

    Battery components (electrodes, separator, electrolyte) are inherited
    from the BatterySample base class.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/battery#battery_b7fdab58_6e91_4c84_b097_b06eff86a124'
        ],
        label='HZB Battery: Coin Cell',
        a_eln={
            'label': 'HZB Battery: Coin Cell',
            'entry_type': 'CoinCell',
            'hide': ['pure_substance', 'elemental_composition', 'description'],
            'properties': {
                'order': [
                    'lab_id',
                    'name',
                    'datetime',
                    'case_id',
                    'case_crimp',
                    'pressure',
                    'working_electrode',
                    'working_electrode_active_material_mass',
                    'counter_electrode',
                    'reference_electrode',
                    'separator',
                    'separator_layers',
                    'electrolyte',
                    'product_info',
                ],
                'order_default': [
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
            case_crimp='manual',  # TODO: remove from here after the issue is fixed @FAIRmat
        ),
    )

    # ---- Coin Cell Specific Parameters ----

    case_id = Quantity(
        type=str,
        description=(
            'Coin cell case identifier based on standardized or non-standardized dimensions.\n\n'
            'Enter the numeric code with first two digits indicating nominal diameter and last two digits indicating nominal height.\n'
            '- 2032: 20 mm diameter, 3.2 mm height.\n'
            '- 2025: 20 mm diameter, 2.5 mm height.\n'
            '- operando: self-constructed operando cells for in-situ measurements'
        ),
        a_eln=dict(
            label='case-id',
            component='EnumEditQuantity',
            props=dict(
                suggestions=[
                    '2032',
                    '2025',
                    'operando',
                ]
            ),
        ),
    )

    CaseCrimpEnum = Enum(['manual', 'automatic'])
    case_crimp = Quantity(
        type=CaseCrimpEnum,
        description='Method used to seal/crimp the coin cell case.',
        a_eln={
            'component': 'EnumEditQuantity',
            'label': 'case-crimp',
            'default': 'manual',
        },
    )

    pressure = Quantity(
        type=float,
        unit='MPa',
        description='Applied pressure during crimping (for automatic crimping).',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'pressure (automatic only)',
            'defaultDisplayUnit': 'MPa',
        },
    )

    def normalize(self, archive: 'EntryArchive', logger: 'BoundLogger') -> None:

        super().normalize(archive, logger)

        # set pressure to None if manual crimping is used
        if self.case_crimp == 'manual':
            self.pressure = None


class PouchCellBattery(BatterySample):
    """
    Pouch cell battery assembly with pouch-specific parameters.

    Extends BatterySample with the outer pouch dimensions, the number of layers
    in the cell stack and how the cell was assembled (by hand or by machine).

    Unlike coin cells, the number of layers of a pouch cell counts all layers of
    the cell stack (electrodes, current collectors, separator), not only the
    separator layers. Therefore ``separator_layers`` is hidden and replaced by
    ``number_of_layers``.
    """

    m_def = Section(
        categories=[BatteryDataSpaceCategory],
        links=[
            'https://w3id.org/emmo/domain/battery#battery_392b3f47_d62a_4bd4_a819_b58b09b8843a'
        ],
        label='HZB Battery: Pouch Cell',
        a_eln={
            'label': 'HZB Battery: Pouch Cell',
            'entry_type': 'PouchCell',
            'hide': [
                'pure_substance',
                'elemental_composition',
                'description',
                'separator_layers',
            ],
            'properties': {
                'order': [
                    'lab_id',
                    'name',
                    'datetime',
                    'assembly',
                    'stack_type',
                    'number_of_layers',
                    'pouch_length',
                    'pouch_width',
                    'pouch_height',
                    'working_electrode',
                    'working_electrode_active_material_mass',
                    'counter_electrode',
                    'reference_electrode',
                    'separator',
                    'electrolyte',
                    'procedure_sketch',
                    'aggregated_elements',
                    'product_info',
                ],
                'order_default': [
                    'substance_identifiers',
                ],
            },
        },
        a_template=dict(
            substance_identifiers=dict(),
            assembly='manual',
        ),
    )

    # ---- Pouch Cell Specific Parameters ----

    AssemblyEnum = Enum(['manual', 'semi-automatic', 'automatic'])
    assembly = Quantity(
        type=AssemblyEnum,
        description=(
            'How the cell was assembled (stacking/winding, sealing, filling):\n'
            '- manual: all steps by hand\n'
            '- semi-automatic: some steps by machine, e.g. machine stacking '
            'with manual sealing\n'
            '- automatic: assembled on a pilot or production line'
        ),
        a_eln={
            'component': 'EnumEditQuantity',
            'label': 'assembly',
            'default': 'manual',
        },
    )

    stack_type = Quantity(
        type=str,
        description=(
            'Arrangement of electrodes and separator in the pouch:\n'
            '- stacked: single electrode sheets stacked with separator sheets\n'
            '- Z-folded: electrode sheets placed into a Z-folded separator\n'
            '- wound: electrodes and separator wound into a flat jelly roll'
        ),
        a_eln=dict(
            component='EnumEditQuantity',
            label='stack type',
            props=dict(suggestions=['stacked', 'Z-folded', 'wound']),
        ),
    )

    number_of_layers = Quantity(
        type=int,
        description=(
            'Number of layers in the cell stack, counted through the thickness '
            'of the cell (electrodes, current collectors and separator).'
        ),
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'number of layers',
            'props': {'minValue': 1},
        },
    )

    pouch_length = Quantity(
        type=float,
        unit='mm',
        description='Outer length of the pouch.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'pouch length',
            'defaultDisplayUnit': 'mm',
        },
    )

    pouch_width = Quantity(
        type=float,
        unit='mm',
        description='Outer width of the pouch.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'pouch width',
            'defaultDisplayUnit': 'mm',
        },
    )

    pouch_height = Quantity(
        type=float,
        unit='mm',
        description='Outer height (thickness) of the pouch.',
        a_eln={
            'component': 'NumberEditQuantity',
            'label': 'pouch height',
            'defaultDisplayUnit': 'mm',
        },
    )


m_package.__init_metainfo__()
