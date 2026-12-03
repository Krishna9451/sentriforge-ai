from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

Scenario = Literal['normal', 'overheat', 'network', 'overload', 'pressure', 'mixed']

class Reading(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    temperature: float = Field(ge=-50, le=250)
    pressure: float = Field(ge=0, le=250)
    cpu: float = Field(ge=0, le=100)
    packet_loss: float = Field(ge=0, le=100)
    latency: float = Field(ge=0, le=10000)

class InvestigateRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    query: str = Field(default='Investigate the incident and recommend safe tests.', min_length=1, max_length=1500)
    scenario: Scenario = 'mixed'
    reading: Reading | None = None
    mode: Literal['offline', 'auto'] = 'offline'

class Approval(BaseModel):
    approved: bool
