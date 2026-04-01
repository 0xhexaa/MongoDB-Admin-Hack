import importlib
import sys
from pathlib import Path
from sanic import Sanic, response
from sanic.blueprints import Blueprint
from sanic.request import Request
from sanic.exceptions import NotFound
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROOT = Path(__file__).parent.parent


def create_app():
    app = Sanic("HexaMongoDBLab")

    app.config.CORS_ORIGINS = "*"
    app.config.CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    app.config.CORS_HEADERS = ["Content-Type", "Authorization"]

    static_dir = ROOT / "Frontend" / "static"
    static_dir.mkdir(parents=True, exist_ok=True)
    app.static("/static", str(static_dir))

    _load_website_blueprint(app)

    load_blueprints(app)

    @app.exception(NotFound)
    async def not_found(request: Request, exception):
        return response.json(
            {"error": "Not Found", "message": f"Endpoint {request.path} not found"},
            status=404,
        )

    @app.exception(Exception)
    async def general_error(request: Request, exception):
        logger.error(f"Unhandled error: {exception}", exc_info=True)
        return response.json(
            {"error": "Internal Server Error", "message": str(exception)},
            status=500,
        )

    @app.route("/api/health", methods=["GET"])
    async def health_check(request: Request):
        from Backend.Services.mongodb_service import mongodb_service
        return response.json({
            "status": "healthy",
            "service": "Hexa MongoDB Lab",
            "version": "1.0.0",
            "mongodb_connected": mongodb_service.is_connected()
        })

    @app.route("/api/endpoints", methods=["GET"])
    async def list_endpoints(request: Request):
        endpoints = []
        for route in app.router.routes:
            if hasattr(route, "path") and route.path.startswith("/api"):
                endpoints.append({
                    "path": route.path,
                    "methods": [m for m in route.methods if m != "HEAD"],
                    "name": route.name,
                })
        return response.json({"endpoints": endpoints})

    return app


def _load_website_blueprint(app: Sanic):
    try:
        from Backend.Blueprints.website import blueprint as website_bp
        app.blueprint(website_bp)
        logger.info("Loaded website blueprint")
    except Exception as e:
        logger.error(f"Failed to load website blueprint: {e}", exc_info=True)


def load_blueprints(app: Sanic):
    blueprints_dir = ROOT / "Backend" / "Blueprints"

    if not blueprints_dir.exists():
        logger.warning(f"Blueprints directory not found at {blueprints_dir}")
        return

    for file_path in sorted(blueprints_dir.glob("*.py")):
        if file_path.name in ("__init__.py", "website.py"):
            continue

        module_name = f"Backend.Blueprints.{file_path.stem}"

        try:
            module = importlib.import_module(module_name)

            if hasattr(module, "blueprint"):
                bp = getattr(module, "blueprint")
                if isinstance(bp, Blueprint):
                    app.blueprint(bp)
                    logger.info(f"Loaded blueprint: {bp.name} from {module_name}")
                else:
                    logger.warning(f"'blueprint' in {module_name} is not a Blueprint instance")
            else:
                logger.debug(f"No blueprint found in {module_name}")

        except Exception as e:
            logger.error(f"Failed to load blueprint from {module_name}: {e}", exc_info=True)