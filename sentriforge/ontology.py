from rdflib import Graph, Namespace

graph = Graph()

graph.parse("knowledge/sensors.ttl", format="turtle")

SF = Namespace("urn:sentriforge:")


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