import subprocess
import time

def run_cliclick(cmd):
    """Helper to run a cliclick command."""
    print(f"Running: cliclick {cmd}")
    result = subprocess.run(["cliclick"] + cmd.split(), capture_output=True, text=True)
    if result.stdout:
        print("Output:", result.stdout.strip())
    if result.stderr:
        print("Error:", result.stderr.strip())

# 1. Get current mouse position
run_cliclick("p")

time.sleep(2)

# 2. Move mouse to X=300, Y=300
run_cliclick("m:300,300")

time.sleep(1)

# 3. Click at that position
run_cliclick("c:300,300")

time.sleep(1)

# 4. Scroll down a bit
run_cliclick("w:-200")

print("✅ Test completed")