"""
Execute a Python script in the running UE5 editor via the remote_execution protocol.
Usage: python ue5_exec.py <script_path>
"""
import sys
import os
import time

# Add UE5 Python plugin to path
UE5_PYTHON_PATH = r"C:\Program Files\Epic Games\UE_5.6\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python"
sys.path.insert(0, UE5_PYTHON_PATH)

import remote_execution as remote

def exec_script(script_path):
    script_content = open(script_path, 'r').read()

    config = remote.RemoteExecutionConfig()
    re = remote.RemoteExecution(config)
    re.start()

    # Wait for node discovery
    deadline = time.time() + 10
    while time.time() < deadline:
        nodes = re.remote_nodes
        if nodes:
            break
        time.sleep(0.5)

    if not re.remote_nodes:
        print("ERROR: No UE5 editor nodes found. Is Python Remote Execution enabled?")
        re.stop()
        sys.exit(1)

    node_id = re.remote_nodes[0]['node_id']
    print(f"Found editor node: {node_id}")

    re.open_command_connection(node_id)
    result = re.run_command(script_content, exec_mode=remote.MODE_EXEC_FILE, raise_on_failure=False)
    re.close_command_connection()
    re.stop()

    if result.get('success'):
        print("SUCCESS")
        for line in result.get('output', []):
            print(f"  OUT: {line.get('output','')}")
    else:
        print("FAILED")
        for line in result.get('output', []):
            print(f"  {line.get('type','')}: {line.get('output','')}")

    return result.get('success', False)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ue5_exec.py <script_path>")
        sys.exit(1)
    ok = exec_script(sys.argv[1])
    sys.exit(0 if ok else 1)
