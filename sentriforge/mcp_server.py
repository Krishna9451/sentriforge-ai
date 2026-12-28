"""Optional MCP v1 stdio server; tools are simulation-only, no test execution."""
from mcp.server.fastmcp import FastMCP
from .simulator import sample, SCENARIOS
from .ml import detect
from .retrieval import get_kb
from .qa import make_tests
from .guardrails import check
from .ontology import lookup_alarm, validate_ontology

mcp=FastMCP('SentriForge AI')
validate_ontology()

@mcp.tool()
def get_alarm_details(sensor: str) -> dict:
    """Retrieve component and alarm details for a sensor
    using the RDF ontology and SPARQL."""

    return lookup_alarm(sensor)

def reading(scenario):
    if scenario not in SCENARIOS: raise ValueError('Unknown demo scenario')
    return sample(scenario)

@mcp.tool()
def analyze_scenario(scenario: str='mixed')->dict:
    """Analyze a simulated sensor scenario using the trained model."""
    r=reading(scenario); return {'reading':r.model_dump(),'detection':detect(r)}

@mcp.tool()
def search_manuals(query:str)->list:
    """Search bundled fictional manuals."""
    g=check(query)
    if not g['allowed'] or len(query)>500: raise ValueError('Blocked or oversized query')
    return get_kb().search(g['text'])

@mcp.tool()
def propose_tests(scenario:str='mixed')->list:
    """Propose safe simulated alarm boundary tests. Does not execute them."""
    return make_tests(reading(scenario))

if __name__=='__main__': mcp.run(transport='stdio')
