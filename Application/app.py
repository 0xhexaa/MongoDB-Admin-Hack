import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent  
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Backend.server import create_app


def run():
    app = create_app()
    app.run(host="0.0.0.0", port=8000, debug=True, single_process=True)


if __name__ == "__main__":
    run()