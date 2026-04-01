
from sanic.blueprints import Blueprint
from sanic.request import Request
from sanic import response
import logging
from Backend.Services.mongodb_service import mongodb_service

logger = logging.getLogger(__name__)

blueprint = Blueprint("db", url_prefix="/db")


@blueprint.route("/list", methods=["GET"])
async def list_databases(request: Request):

    try:
        dbs = mongodb_service.list_databases()
        return response.json({"status": "ok", "data": dbs})
    except Exception as e:
        logger.error(f"List databases error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/list_detail", methods=["GET"])
async def list_databases_detail(request: Request):

    try:
        dbs = mongodb_service.get_database_info()
        return response.json({"status": "ok", "data": dbs})
    except Exception as e:
        logger.error(f"List databases detail error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/collections", methods=["POST"])
async def list_collections(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        if not db_name:
            return response.json({"status": "error", "message": "Database name required"})
        
        cols = mongodb_service.list_collections(db_name)
        return response.json({"status": "ok", "data": cols})
    except Exception as e:
        logger.error(f"List collections error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/documents", methods=["POST"])
async def get_documents(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        filter_query = data.get('filter', {})
        
        if not db_name or not col_name:
            return response.json({"status": "error", "message": "Database and collection required"})
        
        docs = mongodb_service.get_documents(db_name, col_name, filter_query)
        return response.json({"status": "ok", "data": docs})
    except Exception as e:
        logger.error(f"Get documents error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/insert", methods=["POST"])
async def insert_document(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        doc = data.get('doc')
        
        if not db_name or not col_name or not doc:
            return response.json({"status": "error", "message": "Missing parameters"})
        
        result = mongodb_service.insert_document(db_name, col_name, doc)
        return response.json(result)
    except Exception as e:
        logger.error(f"Insert document error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/delete_doc", methods=["POST"])
async def delete_document(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        doc_id = data.get('doc_id')
        
        if not db_name or not col_name or not doc_id:
            return response.json({"status": "error", "message": "Missing parameters"})
        
        result = mongodb_service.delete_document(db_name, col_name, doc_id)
        return response.json(result)
    except Exception as e:
        logger.error(f"Delete document error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/delete_all", methods=["POST"])
async def delete_all_documents(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        
        if not db_name or not col_name:
            return response.json({"status": "error", "message": "Missing parameters"})
        
        result = mongodb_service.delete_all_documents(db_name, col_name)
        return response.json(result)
    except Exception as e:
        logger.error(f"Delete all error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/drop_collection", methods=["POST"])
async def drop_collection(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        
        if not db_name or not col_name:
            return response.json({"status": "error", "message": "Missing parameters"})
        
        result = mongodb_service.drop_collection(db_name, col_name)
        return response.json(result)
    except Exception as e:
        logger.error(f"Drop collection error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/drop_database", methods=["POST"])
async def drop_database(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        
        if not db_name:
            return response.json({"status": "error", "message": "Database name required"})
        
        result = mongodb_service.drop_database(db_name)
        return response.json(result)
    except Exception as e:
        logger.error(f"Drop database error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/users", methods=["GET"])
async def get_users(request: Request):

    try:
        users = mongodb_service.get_users()
        return response.json({"status": "ok", "data": users})
    except Exception as e:
        logger.error(f"Get users error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/create_user", methods=["POST"])
async def create_user(request: Request):

    try:
        data = request.json or {}
        username = data.get('username')
        password = data.get('password')
        role = data.get('role', 'root')
        
        if not username or not password:
            return response.json({"status": "error", "message": "Username and password required"})
        
        result = mongodb_service.create_user(username, password, role)
        return response.json(result)
    except Exception as e:
        logger.error(f"Create user error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/escalate", methods=["POST"])
async def escalate_user(request: Request):

    try:
        data = request.json or {}
        username = data.get('username')
        
        if not username:
            return response.json({"status": "error", "message": "Username required"})
        
        result = mongodb_service.escalate_privileges(username)
        return response.json(result)
    except Exception as e:
        logger.error(f"Escalate error: {e}")
        return response.json({"status": "error", "message": str(e)})


@blueprint.route("/inject", methods=["POST"])
async def nosql_injection(request: Request):

    try:
        data = request.json or {}
        db_name = data.get('db')
        col_name = data.get('col')
        field = data.get('field')
        payload = data.get('payload')
        
        if not db_name or not col_name or not field or not payload:
            return response.json({"status": "error", "message": "Missing parameters"})
        
        result = mongodb_service.nosql_injection_test(db_name, col_name, field, payload)
        return response.json(result)
    except Exception as e:
        logger.error(f"Injection error: {e}")
        return response.json({"status": "error", "message": str(e)})