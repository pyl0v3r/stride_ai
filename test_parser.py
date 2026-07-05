from app.parser import parse_architecture_file

try:
    # Reusing the valid system_design.yaml layout built previously
    arch = parse_architecture_file("system_design.yaml")
    print(f"[+] Parser Functional. Engine: {arch.metadata.get('name')}")
    print(f"[+] Registered Component Volume: {len(arch.components)}")
except Exception as e:
    print(f"[-] Execution Failure: {e}")