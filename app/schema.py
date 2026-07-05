from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class ComponentSchema(BaseModel):
    id: str = Field(..., description="Unique alphanumeric identifier (e.g., C1)")
    name: str = Field(..., description="Human-readable resource designation")
    type: str = Field(..., description="Structural tier class (e.g., SPA, RDBMS, Microservice)")
    environment: str = Field(..., description="Network enclave designation")
    data_handled: List[str] = Field(default=[])
    security_controls: List[str] = Field(default=[])

class TrustBoundarySchema(BaseModel):
    id: str
    name: str
    separated_components: List[str] = Field(..., min_items=2)
    threat_profile: str

class DataFlowSchema(BaseModel):
    id: str
    name: str
    path: List[str] = Field(..., min_items=2, description="Ordered execution array of component IDs")
    protocol: str = Field(..., description="Communication method (e.g., HTTPS, gRPC, SQL)")
    description: str

class SystemArchitecture(BaseModel):
    version: str
    metadata: Dict[str, str]
    components: List[ComponentSchema]
    trust_boundaries: List[TrustBoundarySchema]
    data_flows: Dict[str, List[DataFlowSchema]]