from nomad.config.models.plugins import SchemaPackageEntryPoint


class HZBBSPackageEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.hzb_bs_package import (
            m_package,
        )

        return m_package


class HZBBSAssemblyPackageEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.hzb_bs_assembly_package import (
            m_package,
        )

        return m_package


class HZBBSMeasurementPackageEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.hzb_bs_measurement_package import (
            m_package,
        )

        return m_package


class HZBUtilitiesVoilaNotebookEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.voila_notebook import (
            m_package,
        )

        return m_package


class HZBUtilitiesNotesEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.notes import (
            m_package,
        )

        return m_package


class HZBUtilitiesGeometryEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.geometry import (
            m_package,
        )

        return m_package


class HZBUtilitiesDimensionsEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.dimensions import (
            m_package,
        )

        return m_package


class HZBUtilitiesProcessingEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.processing import (
            m_package,
        )

        return m_package


class HZBUtilitiesProductInfoEntryPoint(SchemaPackageEntryPoint):
    def load(self):
        from nomad_battery_space.schema_packages.utilities.product_info import (
            m_package,
        )

        return m_package


hzb_bs_package = HZBBSPackageEntryPoint(
    name='hzb_bs',
    description='Schema package for HZB battery samples.',
)

hzb_bs_assembly_package = HZBBSAssemblyPackageEntryPoint(
    name='hzb_bs_assembly',
    description='Schema package for HZB battery assembly samples.',
)

hzb_bs_measurement_package = HZBBSMeasurementPackageEntryPoint(
    name='hzb_bs_measurement',
    description='Schema package for measurements on HZB battery samples.',
)

hzb_utilities_voila_notebook = HZBUtilitiesVoilaNotebookEntryPoint(
    name='hzb_utilities_voila_notebook',
    description='Schema class for Voila notebooks',
)

hzb_utilities_notes = HZBUtilitiesNotesEntryPoint(
    name='hzb_utilities_notes',
    description='Schema class for notes',
)

hzb_utilities_geometry = HZBUtilitiesGeometryEntryPoint(
    name='hzb_utilities_geometry',
    description='Schema classes for geometry',
)

hzb_utilities_dimensions = HZBUtilitiesDimensionsEntryPoint(
    name='hzb_utilities_dimensions',
    description='Schema classes for dimensions',
)

hzb_utilities_processing = HZBUtilitiesProcessingEntryPoint(
    name='hzb_utilities_processing',
    description='Schema classes for samples derived from other samples by processing',
)

hzb_utilities_product_info = HZBUtilitiesProductInfoEntryPoint(
    name='hzb_utilities_product_info',
    description='Product information extended for battery components',
)
