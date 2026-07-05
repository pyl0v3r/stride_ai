import os
import json
from typing import List, Dict, Any

class SecurityReporter:
    def __init__(self, architecture_name: str, output_dir: str = "outputs"):
        self.arch_name = architecture_name.lower().replace(" ", "_")
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_markdown(self, compilation: List[Dict[str, Any]]) -> str:
        """Compiles threats into an executive markdown risk report."""
        md = f"# StrideAI Threat Model Report: {self.arch_name.upper()}\n\n"
        md += "## Risk Summary Matrix\n\n"
        md += "| ID | Category | Threat Vector | Severity | Score |\n"
        md += "|---|---|---|---|---|\n"
        
        for idx, threat in enumerate(compilation):
            dread = threat["dread"]
            md += f"| T_{idx+1} | {threat['stride_category']} | {threat['title']} | `{dread['severity']}` | **{dread['risk_score']}** |\n"
        
        md += "\n## Deep Architectural Analysis Details\n\n"
        for idx, threat in enumerate(compilation):
            dread = threat.get("dread", {})
            stride_cat = threat.get("stride_category", "UNKNOWN")
            title = threat.get("title", "No Title Provided")
            comp_id = threat.get("affected_component", "UNKNOWN")
            desc = threat.get("description", "No description provided.")
            
            # DEFENSIVE KEY EXTRACTION: Try variations of the mitigation key
            mitigation = threat.get(
                "suggested_mitigation", 
                threat.get("mitigation", threat.get("suggested_remediation", "No mitigation provided."))
            )
            
            md += f"### [T_{idx+1}] {title}\n"
            md += f"- **STRIDE Classification:** {stride_cat}\n"
            md += f"- **Target Component ID:** `{comp_id}`\n"
            md += f"- **Calculated Risk Score:** {dread.get('risk_score', 0.0)} ({dread.get('severity', 'MEDIUM')})\n"
            md += f"- **DREAD Metrics:** D:{dread.get('damage',0)} R:{dread.get('reproducibility',0)} E:{dread.get('exploitability',0)} A:{dread.get('affected_users',0)} D:{dread.get('discoverability',0)}\n\n"
            md += f"#### Exploit Description\n{desc}\n\n"
            md += f"#### Required Engineering Mitigation\n{mitigation}\n\n"
            md += "---\n\n"
            
        return md

    def compile_reports(self, compilation: List[Dict[str, Any]]):
        """Writes both JSON logs and the compiled Markdown summary report to disk."""
        # 1. Save standard structured JSON log
        json_path = os.path.join(self.output_dir, f"{self.arch_name}_threats.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(compilation, f, indent=4)
            
        # 2. Save Markdown report
        md_path = os.path.join(self.output_dir, f"{self.arch_name}_report.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(self.generate_markdown(compilation))
            
        print(f"[+] Structured JSON Report compiled at: {json_path}")
        print(f"[+] Executive Markdown Summary built at: {md_path}")

    def generate_sarif(self, compilation: List[Dict[str, Any]]):
        """
        Compiles the threat model matrix directly into standard GitHub-compliant SARIF format.
        """
        sarif_results = []
        rules = []
        
        for idx, threat in enumerate(compilation):
            rule_id = f"STRIDE-{threat.get('stride_category', 'UNK')[:3].upper()}-{idx+1}"
            dread = threat.get("dread", {})
            
            # Defensive Fallback
            mitigation = threat.get(
                "suggested_mitigation", 
                threat.get("mitigation", threat.get("suggested_remediation", "No mitigation provided."))
            )
            # 1. Register the threat context as a formal rule
            rules.append({
                "id": rule_id,
                "shortDescription": {"text": threat.get("title", "Threat Vector")},
                "fullDescription": {"text": threat.get("description", "No description.")},
                "help": {"markdown": f"### Mitigation\n{mitigation}"}
            })
            
            # 2. Map the vulnerability result trace back to the component
            sarif_results.append({
                "ruleId": rule_id,
                "message": {
                    "text": f"Architectural Risk [{threat['stride_category']}]: {threat['title']} (DREAD Score: {dread['risk_score']})"
                },
                "level": "error" if dread["severity"] == "CRITICAL" or dread["severity"] == "HIGH" else "warning",
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {
                                "uri": "system_design.yaml" # Points to the declarative origin file
                            },
                            "region": {
                                "startLine": 1 # Baseline mapping for file-level architecture flaws
                            }
                        }
                    }
                ]
            })

        sarif_payload = {
            "$schema": "https://schemastore.azurewebsites.net/json/schema/sarif-2.1.0-rtm.5.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "StrideAI-Engine",
                            "version": "1.0.0",
                            "rules": rules
                        }
                    },
                    "results": sarif_results
                }
            ]
        }

        sarif_path = os.path.join(self.output_dir, f"{self.arch_name}_results.sarif")
        with open(sarif_path, "w", encoding="utf-8") as f:
            json.dump(sarif_payload, f, indent=4)
        print(f"[SECRET MISSION] GitHub-Compliant SARIF file compiled at: {sarif_path}")