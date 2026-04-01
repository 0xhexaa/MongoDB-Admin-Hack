
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class MongoDBService:

    
    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.current_db = None
        self.current_user = None
        
    def connect(self, host: str, port: int, username: str = None, password: str = None, 
                auth_db: str = "admin", auth_required: bool = False) -> Dict[str, Any]:

        try:
            if auth_required and username and password:
                self.client = MongoClient(
                    host, port,
                    username=username,
                    password=password,
                    authSource=auth_db,
                    serverSelectionTimeoutMS=5000
                )
            else:
                self.client = MongoClient(host, port, serverSelectionTimeoutMS=5000)
            
            self.client.admin.command('ping')
            
            if auth_required and username and password:
                self.current_user = username
            else:
                self.current_user = "anonymous"
                
            logger.info(f"Connected to MongoDB at {host}:{port} as {self.current_user}")
            return {"success": True, "message": f"Connected as {self.current_user}"}
            
        except ConnectionFailure as e:
            logger.error(f"Connection failed: {e}")
            return {"success": False, "message": f"Connection failed: {str(e)}"}
        except OperationFailure as e:
            logger.error(f"Authentication failed: {e}")
            return {"success": False, "message": f"Authentication failed: {str(e)}"}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "message": str(e)}
    
    def disconnect(self):

        if self.client:
            self.client.close()
            self.client = None
            logger.info("Disconnected from MongoDB")
    
    def is_connected(self) -> bool:

        try:
            if self.client:
                self.client.admin.command('ping')
                return True
            return False
        except:
            return False
    
    def list_databases(self) -> List[str]:

        if not self.is_connected():
            return []
        return [db for db in self.client.list_database_names() 
                if db not in ['admin', 'local', 'config']]
    
    def list_collections(self, db_name: str) -> List[str]:

        if not self.is_connected():
            return []
        db = self.client[db_name]
        return db.list_collection_names()
    
    def get_documents(self, db_name: str, collection_name: str, 
                      filter_query: Dict = None, limit: int = 100) -> List[Dict]:

        if not self.is_connected():
            return []
        try:
            db = self.client[db_name]
            collection = db[collection_name]
            filter_query = filter_query or {}
            cursor = collection.find(filter_query).limit(limit)
            docs = []
            for doc in cursor:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
                docs.append(doc)
            return docs
        except Exception as e:
            logger.error(f"Error getting documents: {e}")
            return []
    
    def insert_document(self, db_name: str, collection_name: str, document: Dict) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            db = self.client[db_name]
            collection = db[collection_name]
            result = collection.insert_one(document)
            return {
                "success": True, 
                "message": "Document inserted", 
                "inserted_id": str(result.inserted_id)
            }
        except Exception as e:
            logger.error(f"Insert failed: {e}")
            return {"success": False, "message": str(e)}
    
    def delete_document(self, db_name: str, collection_name: str, doc_id: str) -> Dict:

        from bson import ObjectId
        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            db = self.client[db_name]
            collection = db[collection_name]
            result = collection.delete_one({"_id": ObjectId(doc_id)})
            if result.deleted_count > 0:
                return {"success": True, "message": "Document deleted"}
            return {"success": False, "message": "Document not found"}
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            return {"success": False, "message": str(e)}
    
    def delete_all_documents(self, db_name: str, collection_name: str) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            db = self.client[db_name]
            collection = db[collection_name]
            result = collection.delete_many({})
            return {
                "success": True, 
                "message": f"Deleted {result.deleted_count} documents"
            }
        except Exception as e:
            logger.error(f"Delete all failed: {e}")
            return {"success": False, "message": str(e)}
    
    def drop_collection(self, db_name: str, collection_name: str) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            db = self.client[db_name]
            db[collection_name].drop()
            return {"success": True, "message": f"Collection {collection_name} dropped"}
        except Exception as e:
            logger.error(f"Drop collection failed: {e}")
            return {"success": False, "message": str(e)}
    
    def drop_database(self, db_name: str) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            self.client.drop_database(db_name)
            return {"success": True, "message": f"Database {db_name} dropped"}
        except Exception as e:
            logger.error(f"Drop database failed: {e}")
            return {"success": False, "message": str(e)}
    
    def get_database_info(self) -> List[Dict]:

        if not self.is_connected():
            return []
        info = []
        for db_name in self.list_databases():
            db = self.client[db_name]
            stats = db.command('dbStats')
            info.append({
                "name": db_name,
                "sizeOnDisk": stats.get('dataSize', 0),
                "collections": len(db.list_collection_names())
            })
        return info
    
    def get_users(self) -> List[Dict]:
        if not self.is_connected():
            return []
        try:
            admin_db = self.client['admin']
            users = list(admin_db.system.users.find(
                {}, 
                {'_id': 0, 'credentials': 0}  
            ))
            return users
        except Exception as e:
            logger.error(f"Get users failed: {e}")
            return []
    
    def create_user(self, username: str, password: str, role: str = "root") -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected to MongoDB"}
        try:
            admin_db = self.client['admin']
            admin_db.command("createUser", username, pwd=password, roles=[role])
            return {"success": True, "message": f"User {username} created with {role} role"}
        except Exception as e:
            logger.error(f"Create user failed: {e}")
            return {"success": False, "message": str(e)}
    
    def test_bruteforce(self, host: str, port: int, username: str, password: str, 
                        auth_db: str = "admin") -> Dict:

        try:
            client = MongoClient(host, port, username=username, password=password,
                                authSource=auth_db, serverSelectionTimeoutMS=3000)
            client.admin.command('ping')
            client.close()
            return {"success": True, "username": username, "password": password}
        except:
            return {"success": False}
    
    def nosql_injection_test(self, db_name: str, collection_name: str, 
                            field: str, payload: Dict) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected"}
        try:
            db = self.client[db_name]
            collection = db[collection_name]
            
            query = {field: payload}
            results = list(collection.find(query).limit(10))
            
            for doc in results:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
            
            return {
                "success": True,
                "message": f"Found {len(results)} documents",
                "docs": results,
                "count": len(results)
            }
        except Exception as e:
            logger.error(f"Injection test failed: {e}")
            return {"success": False, "message": str(e)}
    
    def escalate_privileges(self, username: str) -> Dict:

        if not self.is_connected():
            return {"success": False, "message": "Not connected"}
        try:
            admin_db = self.client['admin']
            admin_db.command("grantRolesToUser", username, roles=["root"])
            return {"success": True, "message": f"User {username} escalated to root"}
        except Exception as e:
            logger.error(f"Escalation failed: {e}")
            return {"success": False, "message": str(e)}


mongodb_service = MongoDBService()