"""The demo's server.

It prints where it would listen and exits, so a check returns instead of
waiting for a server that never stops.
"""

import argparse

parser = argparse.ArgumentParser(description="notes-cli")
parser.add_argument("--port", type=int, default=8080)
args = parser.parse_args()

print(f"notes-cli ready on port {args.port}")
