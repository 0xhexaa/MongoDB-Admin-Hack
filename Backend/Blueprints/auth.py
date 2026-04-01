
from sanic.blueprints import Blueprint
from sanic.request import Request
from sanic import response
import logging
from Backend.Services.mongodb_service import mongodb_service

logger = logging.getLogger(__name__)

blueprint = Blueprint("auth", url_prefix="/auth")


@blueprint.route("/run", methods=["POST"])
async def run_auth(request: Request):

    try:
        data = request.json or {}
        
        result = mongodb_service.connect(
            host=data.get('ip', '127.0.0.1'),
            port=int(data.get('port', 27017)),
            username=data.get('username'),
            password=data.get('password'),
            auth_db=data.get('auth_db', 'admin'),
            auth_required=data.get('auth_required', False)
        )
        
        return response.json({
            "status": "ok" if result["success"] else "error",
            "message": result["message"]
        })
        
    except Exception as e:
        logger.error(f"Auth run error: {e}")
        return response.json({
            "status": "error",
            "message": str(e)
        })


@blueprint.route("/brute", methods=["POST"])
async def brute_force(request: Request):

    try:
        data = request.json or {}
        
        result = mongodb_service.test_bruteforce(
            host=data.get('ip', '127.0.0.1'),
            port=int(data.get('port', 27017)),
            username=data.get('username'),
            password=data.get('password'),
            auth_db=data.get('auth_db', 'admin')
        )
        
        return response.json({
            "status": "ok" if result["success"] else "error",
            "message": f"{data.get('username')}:{data.get('password')} - {'Success' if result['success'] else 'Failed'}"
        })
        
    except Exception as e:
        logger.error(f"Brute force error: {e}")
        return response.json({
            "status": "error",
            "message": str(e)
        })