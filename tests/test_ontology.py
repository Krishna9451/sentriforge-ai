import pytest

from rdflib import Graph
from sentriforge import ontology
from sentriforge.ontology import lookup_alarm, SF

@pytest.mark.parametrize(
    "sensor, component, alarm",
    [
        ("temperature", "ThermalSystem", "HighTemperature"),
        ("pressure", "PressureSystem", "HighPressure"),
        ("cpu", "Processor", "HighLoad"),
        ("packet_loss", "Network", "CommunicationsWarning"),
        ("latency", "Network", "CommunicationsWarning"),
    ]
)
def test_sensor_lookup(sensor, component, alarm):

    result = lookup_alarm(sensor)

    assert result["sensor"] == sensor
    assert result["component"] == component
    assert result["alarm"] == alarm

def test_unknown_sensor():

    result = lookup_alarm("humidity")

    assert result == {"error": "Sensor not found"}

def test_missing_alarm(monkeypatch):

    test_graph = Graph()

    test_graph += ontology.graph

    test_graph.remove(
        (SF.latency, SF.triggers, SF.CommunicationsWarning)
    )

    monkeypatch.setattr(ontology, "graph", test_graph)

    with pytest.raises(ValueError, match="Invalid alarm count: latency"):
        ontology.validate_ontology()

def test_invalid_component_type(monkeypatch):

    test_graph = Graph()

    test_graph += ontology.graph

    test_graph.remove(
        (SF.temperature, SF.monitors, SF.ThermalSystem)
    )

    test_graph.add(
        (SF.temperature, SF.monitors, SF.HighPressure)
    )

    monkeypatch.setattr(ontology, "graph", test_graph)

    with pytest.raises(
        ValueError,
        match="Invalid component type: temperature"
    ):
        ontology.validate_ontology()