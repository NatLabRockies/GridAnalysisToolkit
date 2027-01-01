import pytest

from gat.scenariohandlers.file_scenario import FileScenario
from gat.scenariohandlers.plexos import PlexosScenario
from gat.scenariohandlers.reeds import ReEDsScenario
from gat.scenariohandlers.sienna import SiennaScenario


@pytest.mark.parametrize(
    "handler", [PlexosScenario, ReEDsScenario, SiennaScenario, FileScenario]
)
def test_empty_scenario_has_no_technology_mapping(handler):
    scenario = handler()
    assert scenario.generator_technology_map == {}
