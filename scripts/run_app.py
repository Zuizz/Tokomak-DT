"""Serve the local native-shot API and dashboard. No model is trained at startup."""
import argparse
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from tokamak_twin.api import Application, make_server

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int)
    args = p.parse_args()
    app = Application(ROOT)
    server = make_server(app, args.port)
    print(f'Native data inspection: http://{server.server_address[0]}:{server.server_address[1]} — model UNAVAILABLE', flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
