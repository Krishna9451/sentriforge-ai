# Knowledge Architecture

## Overview

SentriForge AI combines structured knowledge, semantic
retrieval and prompt-based instructions to support
evidence-grounded industrial diagnostics.

## Knowledge Placement Strategy

| Information | Storage | Reason |
|---|---|---|
| Sensor-component relationships | RDF Ontology | Exact structured relationships |
| Sensor-alarm mappings | RDF Ontology | Deterministic lookup |
| Technical manuals | RAG Index | Contextual retrieval |
| Troubleshooting procedures | RAG Index | Detailed textual information |
| Agent behaviour | System Prompt | Instruction-based control |
| Response formatting | System Prompt | Consistent responses |
| Alarm thresholds | Python Configuration | Deterministic comparisons |
| Human approval | Application Logic | Enforced execution control |

## Ontology

The ontology is implemented using RDF, OWL vocabulary,
Turtle serialization and RDFLib.

It represents five simulated sensors:

- Temperature
- Pressure
- CPU utilization
- Packet loss
- Network latency

Relationships:

- Sensor monitors Component
- Sensor triggers Alarm

SPARQL queries retrieve associated components and alarms.

## RAG

Technical manuals are retrieved using TF-IDF or
Sentence Transformers with FAISS.

RAG provides contextual information about simulated
faults, troubleshooting and boundary testing.

## Prompt Engineering

System prompts define supervisor responsibilities,
tool selection guidance, evidence requirements and
response constraints.

## Validation

Ontology validation checks:

- Required sensor existence
- Component relationship cardinality
- Alarm relationship cardinality
- Component type correctness
- Alarm type correctness

## Evaluation and Reliability

The CI pipeline includes:

- Automated unit tests
- Parameterized ontology tests
- Mock LLM supervisor tests
- Retrieval Hit@1 and Hit@3
- Guardrail accuracy
- Workflow success
- Evaluation regression gates
- Live judge calibration on main
- MCP smoke testing
- Docker container testing

## Limitations

- All industrial data is synthetic.
- The ontology represents a limited demonstration domain.
- Live judge evaluations depend on external API availability.
- Four calibration cases are insufficient to establish
  general LLM reliability.
- Offline CI retrieval evaluation uses TF-IDF.