import sys
import argparse
import logging
from app.parser import parse_architecture_file
from app.engine import StrideEngine
from app.reporter import SecurityReporter

logging.basicConfig(level=logging.WARNING, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

def main():
    parser = argparse.ArgumentParser(
        description="StrideAI: Automated, AI-Powered Threat Modeling CLI Tool",
        epilog="Engineered for advanced cloud security posture auditing."
    )
    parser.add_argument(
        "-i", "--input", 
        required=True, 
        help="Path targeting the input configuration system_design.yaml file"
    )
    parser.add_argument(
        "-o", "--output-dir", 
        default="outputs", 
        help="Target folder path to compile threat reports into"
    )
    
    args = parser.parse_args()

    print("==================================================")
    print("      StrideAI Automated Compliance Engine      ")
    print("==================================================")

    try:
        # 1. Parse and validate architecture configuration fields
        architecture = parse_architecture_file(args.input)
        print(f"[+] Successfully loaded system layout: {architecture.metadata.get('name', 'Unknown')}")

        # 2. Spin up inference engine connection layers
        engine = StrideEngine()
        reporter = SecurityReporter(architecture.metadata.get('name', 'strideai'), output_dir=args.output_dir)

        compilation_matrix = []

        # 3. Iterate systematically across each data flow structure path
        for group_name, flows in architecture.data_flows.items():
            print(f"\n[*] Evaluating Data Flow Category: {group_name.upper()}")
            for flow in flows:
                print(f"Interrogating path vectors via Claude API for: {flow.id} ({flow.name})...")
                
                # Retrieve raw STRIDE threat objects from Claude's response window
                discovered_threats = engine.analyze_data_flow(architecture, flow)
                
                # 4. Programmatically score and stamp risk metrics via local DREAD algorithm
                for threat in discovered_threats:
                    enriched_threat = engine.compute_dread_scoring(threat)
                    compilation_matrix.append(enriched_threat)

        # 5. Compile and export structural deliverables out of band
        if compilation_matrix:
            print("\n[+] Analysis complete. Compiling operational deliverables...")
            reporter.compile_reports(compilation_matrix)
            reporter.generate_sarif(compilation_matrix)
            print("\n[+] Success! Review your reports inside the outputs directory.")
        else:
            print("\n[!] Analysis concluded with zero structural threat hits returned.")

    except Exception as e:
        print(f"\n[-] Critical Pipeline Execution Crash: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()