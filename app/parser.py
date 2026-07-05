import os
import yaml
from app.schema import SystemArchitecture
from pydantic import ValidationError

def parse_architecture_file(file_path: str) -> SystemArchitecture:
    """
    Ingests a system design YAML file, executes strict schema validation,
    and constructs the validated architecture configuration object.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Configuration target missing at path: {file_path}")
        
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            raw_data = yaml.safe_load(f)
        except yaml.YAMLError as ye:
            raise ValueError(f"Structural formatting failure in targeted YAML: {str(ye)}")
            
    try:
        # Bind raw dictionary parameters directly to the strict Pydantic specification
        validated_model = SystemArchitecture(**raw_data)
        return validated_model
    except ValidationError as ve:
        print(f"\n[!] Architecture Schema Deviation Detected during compilation:")
        print(ve.json(indent=2))
        raise RuntimeError("Validation boundary breach: Aborting execution pipeline.")