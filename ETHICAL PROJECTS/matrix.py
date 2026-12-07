import secrets
import time
import sys

print("\033[92m=== MATRIX STREAM ACTIVATED (Ctrl+C to stop) ===")
try:
    while True:
        line = " ".join(secrets.token_hex(4) for _ in range(8))
        print(line)
        time.sleep(0.05)
except KeyboardInterrupt:
    print("\033[0m\n[Matrix stream stopped]")
