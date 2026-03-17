import sys
from pathlib import Path

# Agregar directorio raiz al path para permitir `python app/main.py`
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from app import create_app


def get_application():
    """Factory para obtener la app (evita crear en import)."""
    return create_app()


if __name__ == "__main__":
    app = get_application()
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
