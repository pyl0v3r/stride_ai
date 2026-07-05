import os
import json
import logging
from anthropic import Anthropic
from app.schema import SystemArchitecture, DataFlowSchema

logger = logging.getLogger("StrideAI.Engine")

class StrideEngine:
    def __init__(self):
        """
        Initializes the Anthropic API client by extracting the token from the environment block.
        """
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            # Fallback to local .env read if active
            if os.path.exists(".env"):
                with open(".env", "r") as f:
                    for line in f:
                        if line.startswith("ANTHROPIC_API_KEY="):
                            api_key = line.strip().split("=")[1].replace('"', '')
                            break
                            
        if not api_key:
            raise RuntimeError("API Authentication Failure: ANTHROPIC_API_KEY token context missing.")
            
        # Initialize the official Anthropic client SDK
        self.client = Anthropic(api_key=api_key)
        # Using the core recommended Sonnet model for optimal engineering/cost balance
        self.model = "claude-sonnet-4-6"

    def _build_analysis_prompt(self, architecture: SystemArchitecture, flow: DataFlowSchema) -> str:
        """
        Compiles the strict structural system context and specific flow targets for the LLM.
        """
        components_payload = [c.model_dump() for c in architecture.components]
        boundaries_payload = [b.model_dump() for b in architecture.trust_boundaries]
        
        return f"""You are an elite Application Security Architect executing threat modeling using the STRIDE matrix.

SYSTEM GRAPH CONTEXT:
- Architecture Components: {json.dumps(components_payload)}
- Trust Boundaries: {json.dumps(boundaries_payload)}

TARGET PATH VECTOR TO EXAMINE:
- ID: {flow.id}
- Name: {flow.name}
- Path Sequence: {flow.path}
- Protocol/Mechanism: {flow.protocol}
- Functional Description: {flow.description}

TASK:
Examine the target path vector across the trust boundaries. Detect and extract highly plausible, context-specific security threats matching STRIDE classifications. Do not generate generic definitions. 

CRITICAL: Return ONLY a valid JSON array containing threat entries matching this exact structure template:
[
  {{
    "stride_category": "Spoofing|Tampering|Repudiation|Information Disclosure|Denial of Service|Elevation of Privilege",
    "title": "Short descriptive title of the specific exploit vector",
    "description": "Deep architectural explanation of how an attacker abuses this specific protocol/path state.",
    "affected_component": "The component ID where the flaw/vulnerability manifests"
  }}
]"""

    def analyze_data_flow(self, architecture: SystemArchitecture, flow: DataFlowSchema):

        """
        Dispatches the target flow string directly into the Claude API, 
        defensively sanitizes markdown code blocks, and extracts the raw threats array.
        """
        prompt = self._build_analysis_prompt(architecture, flow)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.0, 
                system="You are a strict AppSec automation tool. You return a raw JSON array with zero markdown blocks, conversational text, or backticks.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            raw_content = response.content[0].text.strip()
            
            # DEFENSIVE SANITIZATION: Strip markdown JSON code blocks if the LLM injected them
            if raw_content.startswith("```"):
                # Remove starting backticks and optional 'json' identifier
                lines = raw_content.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].startswith("```"):
                    lines = lines[:-1]
                raw_content = "\n".join(lines).strip()
            
            # Parse the cleaned string
            return json.loads(raw_content)
            
        except Exception as e:
            logger.error(f"[-] API processing execution fault over vector {flow.id}: {str(e)}")
            return []
        
    def compute_dread_scoring(self, threat: dict) -> dict:
        """
        Applies a clean programmatic scoring algorithm to determine risk priorities.
        DREAD = (Damage + Reproducibility + Exploitability + Affected Users + Discoverability) / 5
        """
        category = threat.get("stride_category", "").upper()
        
        # Algorithmic Baseline assignment matching enterprise risk patterns
        # Damage potential is highest on Elevation of Privilege & Tampering
        d = 9 if "ELEVATION" in category or "TAMPERING" in category else 7
        
        # Reproducibility is mapped high for standard web interaction protocols (HTTPS/SQL)
        r = 8
        
        # Exploitability maps higher for untrusted boundaries vs internal subnet flows
        e = 8 if "SPOOFING" in category else 6
        
        # Affected Users default evaluation metric
        a = 7
        
        # Discoverability maps according to systemic patterns
        discoverability = 8 if "DISCLOSURE" in category else 6
        
        score = (d + r + e + a + discoverability) / 5.0
        
        # Append calculated threat matrix back into the object map
        threat["dread"] = {
            "damage": d,
            "reproducibility": r,
            "exploitability": e,
            "affected_users": a,
            "discoverability": discoverability,
            "risk_score": round(score, 1),
            "severity": "CRITICAL" if score >= 8.0 else ("HIGH" if score >= 6.5 else "MEDIUM")
        }
        return threat