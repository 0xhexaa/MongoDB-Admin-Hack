import aiohttp
from pathlib import Path
from sanic import response
from sanic.blueprints import Blueprint
from sanic.request import Request
from sanic.exceptions import NotFound
import logging

logger = logging.getLogger(__name__)

blueprint = Blueprint("HexaWebsite", url_prefix="/")

ROOT = Path(__file__).parent.parent.parent


def _resolve_html() -> Path | None:
    candidates = [
        ROOT / "Frontend" / "templates" / "index.html",
        ROOT / "Frontend" / "index.html",
        ROOT / "index.html",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def _render_html(html_path: Path) -> str:
    html = html_path.read_text(encoding="utf-8")
    html = html.replace("{{ url_for('static', filename='style.css') }}", "/static/css/style.css")
    html = html.replace("{{ url_for('static', filename='app.js') }}", "/static/js/app.js")
    return html


_ERROR_HTML = """<!DOCTYPE html>
<html>
<head>
  <title>{title}</title>
  <style>
    body {{
      font-family: monospace;
      display: flex;
      justify-content: center;
      align-items: center;
      height: 100vh;
      margin: 0;
      background: #0a0f1e;
      color: #00ff00;
    }}
    .error {{
      text-align: center;
      padding: 2rem;
      border: 1px solid #ff4d6a;
      border-radius: 8px;
      background: rgba(255, 77, 106, 0.1);
    }}
    .error h1 {{ color: #ff4d6a; }}
    .error p {{ margin: 0.25rem 0; color: #c8dce8; }}
    a {{ color: #00e5a0; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <div class="error">
    <h1>{heading}</h1>
    <p>{message}</p>
    {extra}
  </div>
</body>
</html>"""


@blueprint.route("/", methods=["GET"])
async def index(request: Request):
    html_path = _resolve_html()

    if not html_path:
        return response.html(
            _ERROR_HTML.format(
                title="Hexa MongoDB Lab",
                heading="⚠️ index.html not found",
                message="Expected at Frontend/templates/index.html",
                extra="",
            )
        )

    return response.html(_render_html(html_path))


@blueprint.route("/favicon.ico")
async def favicon(request: Request):
    return response.empty(status=204)


@blueprint.exception(NotFound)
async def not_found(request: Request, exception):
    return response.html(
        _ERROR_HTML.format(
            title="404 - Page Not Found",
            heading="404 - Page Not Found",
            message="The page you're looking for doesn't exist.",
            extra='<p><a href="/">← Back to Home</a></p>',
        ),
        status=404,
    )