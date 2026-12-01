from baseclasses import ProductInfo
from nomad.metainfo import Quantity, SchemaPackage, Section

m_package = SchemaPackage()


class BS_ProductInfo(ProductInfo):
    """
    Product information extended for battery components: adds the delivered
    number of pieces for products not sold by volume or weight.
    """

    m_def = Section(
        label_quantity='product_number',
        a_eln={
            'properties': {
                'order': [
                    'product_number',
                    'lot_number',
                    'product_volume',
                    'product_weight',
                    'product_amount',
                    'shipping_date',
                    'opening_date',
                    'supplier',
                    'product_description',
                    'cost',
                ],
            },
        },
    )

    product_amount = Quantity(
        type=int,
        description='Delivered number of pieces, for products not sold by volume '
        'or weight (e.g. a pack of 100 separator sheets).',
        a_eln=dict(component='NumberEditQuantity', label='product amount (pcs)'),
    )


# ============================================================================
# PACKAGE INITIALIZATION
# ============================================================================

m_package.__init_metainfo__()
