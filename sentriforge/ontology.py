from rdflib import Graph, Namespace, RDF

graph = Graph()

graph.parse("knowledge/sensors.ttl", format="turtle")

SF = Namespace("urn:sentriforge:")
def validate_ontology():

    expected_sensors = [
        "temperature",
        "pressure",
        "cpu",
        "packet_loss",
        "latency"
    ]

    for sensor in expected_sensors:

        sensor_uri = SF[sensor]

        if (sensor_uri, RDF.type, SF.Sensor) not in graph:
            raise ValueError(f"Missing sensor: {sensor}")

        components = list(
            graph.objects(sensor_uri, SF.monitors)
        )

        alarms = list(
            graph.objects(sensor_uri, SF.triggers)
        )

        if len(components) != 1:
            raise ValueError(f"Invalid component count: {sensor}")

        if len(alarms) != 1:
            raise ValueError(f"Invalid alarm count: {sensor}")

        if (components[0], RDF.type, SF.Component) not in graph:
            raise ValueError(f"Invalid component type: {sensor}")

        if (alarms[0], RDF.type, SF.Alarm) not in graph:
            raise ValueError(f"Invalid alarm type: {sensor}")

    


def lookup_alarm(sensor):

    query = """
    PREFIX sf: <urn:sentriforge:>

    SELECT ?component ?alarm
    WHERE {
        ?sensor sf:monitors ?component .
        ?sensor sf:triggers ?alarm .
    }
    """

    results = graph.query(
        query,
        initBindings={"sensor": SF[sensor]}
    )

    for row in results:
        return {
            "sensor": sensor,
            "component": str(row.component).removeprefix(str(SF)),
            "alarm": str(row.alarm).removeprefix(str(SF))
        }

    return {"error": "Sensor not found"}


if __name__ == "__main__":
    validate_ontology()
    print("Ontology validation successful")

    sensors=[
        "temperature",
        "pressure",
        "cpu",
        "packet_loss",
        "latency"
    ]
    print ("total triplets:", len(graph))

    for sensor in sensors:
        print(lookup_alarm(sensor))