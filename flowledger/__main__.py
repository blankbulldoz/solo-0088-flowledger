import argparse
from pathlib import Path
from .custody.catalog import Catalog
from .custody.database import Database
from .custody.workbench import Workbench
from .web.server import open_server


def main():
    parser = argparse.ArgumentParser(description='运行流笺采集复核台')
    parser.add_argument('--port', type=int, default=8128)
    parser.add_argument('--database', type=Path, default=Path('.flowledger/flowledger.sqlite3'))
    args = parser.parse_args()
    args.database.parent.mkdir(parents=True, exist_ok=True)
    workbench = Workbench(Catalog(Database(args.database)))
    with open_server(args.port, workbench) as server:
        print(f'流笺 http://127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
