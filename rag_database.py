from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from neo4j import GraphDatabase
import bcrypt
from datetime import datetime
import rag_config as config

class MilvusDB:
    def __init__(self):
        self.connect()
        self.create_collection()
    
    def connect(self):
        """Connect to Milvus"""
        connections.connect(
            alias="default",
            host=config.MILVUS_HOST,
            port=config.MILVUS_PORT
        )
    
    def create_collection(self):
        """Create Milvus collection if it doesn't exist"""
        if utility.has_collection(config.MILVUS_COLLECTION_NAME):
            self.collection = Collection(config.MILVUS_COLLECTION_NAME)
            return
        
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=1536),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=512),
            FieldSchema(name="page", dtype=DataType.INT64),
        ]
        
        schema = CollectionSchema(fields=fields, description="PDF documents collection")
        self.collection = Collection(name=config.MILVUS_COLLECTION_NAME, schema=schema)
        
        # Create index
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        self.collection.create_index(field_name="embedding", index_params=index_params)
    
    def get_collection(self):
        """Get the collection instance"""
        return self.collection


class Neo4jDB:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            config.NEO4J_URI,
            auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
        )
        self.create_constraints()
    
    def close(self):
        self.driver.close()
    
    def create_constraints(self):
        """Create constraints and indexes"""
        with self.driver.session() as session:
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (u:User) REQUIRE u.username IS UNIQUE")
    
    def register_user(self, username, password):
        """Register a new user"""
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        with self.driver.session() as session:
            result = session.run(
                """
                MERGE (u:User {username: $username})
                ON CREATE SET u.password = $password, u.created_at = datetime()
                RETURN u
                """,
                username=username,
                password=hashed.decode('utf-8')
            )
            return result.single() is not None
    
    def verify_user(self, username, password):
        """Verify user credentials"""
        with self.driver.session() as session:
            result = session.run(
                "MATCH (u:User {username: $username}) RETURN u.password as password",
                username=username
            )
            record = result.single()
            
            if record:
                stored_password = record["password"]
                return bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8'))
            return False
    
    def save_chat_message(self, username, role, content):
        """Save a chat message"""
        with self.driver.session() as session:
            session.run(
                """
                MATCH (u:User {username: $username})
                CREATE (m:Message {
                    role: $role,
                    content: $content,
                    timestamp: datetime()
                })
                CREATE (u)-[:SENT]->(m)
                """,
                username=username,
                role=role,
                content=content
            )
    
    def get_chat_history(self, username, limit=50):
        """Get chat history for a user"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User {username: $username})-[:SENT]->(m:Message)
                RETURN m.role as role, m.content as content, m.timestamp as timestamp
                ORDER BY m.timestamp DESC
                LIMIT $limit
                """,
                username=username,
                limit=limit
            )
            messages = []
            for record in result:
                messages.append({
                    "role": record["role"],
                    "content": record["content"],
                    "timestamp": record["timestamp"]
                })
            return list(reversed(messages))
    
    def clear_chat_history(self, username):
        """Clear chat history for a user"""
        with self.driver.session() as session:
            session.run(
                """
                MATCH (u:User {username: $username})-[:SENT]->(m:Message)
                DETACH DELETE m
                """,
                username=username
            )
    
    def track_document_upload(self, username, filename, file_size, processing_time, source_type='pdf', images_data=None):
        """Track document upload analytics and associated images"""
        with self.driver.session() as session:
            # Create document node
            result = session.run(
                """
                MATCH (u:User {username: $username})
                CREATE (d:Document {
                    filename: $filename,
                    file_size: $file_size,
                    processing_time: $processing_time,
                    upload_time: datetime(),
                    status: 'processed',
                    source_type: $source_type
                })
                CREATE (u)-[:UPLOADED]->(d)
                RETURN elementId(d) as doc_id
                """,
                username=username,
                filename=filename,
                file_size=file_size,
                processing_time=processing_time,
                source_type=source_type
            )
            
            # Store image metadata if available
            if images_data and len(images_data) > 0:
                doc_id = result.single()['doc_id']
                for img_data in images_data:
                    session.run(
                        """
                        MATCH (d:Document) WHERE elementId(d) = $doc_id
                        CREATE (i:Image {
                            filename: $filename,
                            path: $path,
                            page: $page,
                            source: $source,
                            created_at: datetime()
                        })
                        CREATE (d)-[:CONTAINS_IMAGE]->(i)
                        """,
                        doc_id=doc_id,
                        filename=img_data['filename'],
                        path=img_data['path'],
                        page=img_data['page'],
                        source=img_data['source']
                    )
    
    def track_query_analytics(self, username, query_text, response_time, sources_count):
        """Track query analytics"""
        with self.driver.session() as session:
            session.run(
                """
                MATCH (u:User {username: $username})
                CREATE (q:Query {
                    query_text: $query_text,
                    response_time: $response_time,
                    sources_count: $sources_count,
                    timestamp: datetime()
                })
                CREATE (u)-[:ASKED]->(q)
                """,
                username=username,
                query_text=query_text,
                response_time=response_time,
                sources_count=sources_count
            )
    
    def get_user_analytics(self, username):
        """Get comprehensive analytics for a user"""
        with self.driver.session() as session:
            # Document statistics
            doc_stats = session.run(
                """
                MATCH (u:User {username: $username})-[:UPLOADED]->(d:Document)
                RETURN 
                    count(d) as total_documents,
                    sum(d.file_size) as total_size,
                    avg(d.processing_time) as avg_processing_time,
                    max(d.upload_time) as last_upload,
                    count(CASE WHEN d.source_type = 'pdf' THEN 1 END) as pdf_count,
                    count(CASE WHEN d.source_type = 'url' THEN 1 END) as url_count
                """,
                username=username
            ).single()
            
            # Query statistics
            query_stats = session.run(
                """
                MATCH (u:User {username: $username})-[:ASKED]->(q:Query)
                RETURN 
                    count(q) as total_queries,
                    avg(q.response_time) as avg_response_time,
                    avg(q.sources_count) as avg_sources,
                    max(q.timestamp) as last_query
                """,
                username=username
            ).single()
            
            # Recent activity
            recent_activity = session.run(
                """
                MATCH (u:User {username: $username})-[:ASKED]->(q:Query)
                RETURN q.query_text as query_text, q.timestamp as timestamp, q.response_time as response_time
                ORDER BY q.timestamp DESC
                LIMIT 10
                """,
                username=username
            ).data()
            
            # Document list
            documents = session.run(
                """
                MATCH (u:User {username: $username})-[:UPLOADED]->(d:Document)
                RETURN d.filename as filename, d.file_size as file_size, d.upload_time as upload_time, d.processing_time as processing_time, d.source_type as source_type
                ORDER BY d.upload_time DESC
                LIMIT 20
                """,
                username=username
            ).data()
            
            return {
                'documents': {
                    'total': doc_stats['total_documents'] or 0,
                    'total_size': doc_stats['total_size'] or 0,
                    'avg_processing_time': doc_stats['avg_processing_time'] or 0,
                    'last_upload': doc_stats['last_upload'],
                    'pdf_count': doc_stats['pdf_count'] or 0,
                    'url_count': doc_stats['url_count'] or 0
                },
                'queries': {
                    'total': query_stats['total_queries'] or 0,
                    'avg_response_time': query_stats['avg_response_time'] or 0,
                    'avg_sources': query_stats['avg_sources'] or 0,
                    'last_query': query_stats['last_query']
                },
                'recent_activity': recent_activity,
                'document_list': documents
            }
    
    def get_system_analytics(self):
        """Get system-wide analytics"""
        with self.driver.session() as session:
            # Overall statistics
            stats = session.run(
                """
                MATCH (u:User)
                OPTIONAL MATCH (u)-[:UPLOADED]->(d:Document)
                OPTIONAL MATCH (u)-[:ASKED]->(q:Query)
                RETURN 
                    count(DISTINCT u) as total_users,
                    count(d) as total_documents,
                    count(q) as total_queries,
                    sum(d.file_size) as total_storage
                """
            ).single()
            
            # Daily activity
            daily_activity = session.run(
                """
                MATCH (q:Query)
                WHERE q.timestamp >= datetime() - duration('P7D')
                RETURN 
                    date(q.timestamp) as date,
                    count(q) as queries,
                    avg(q.response_time) as avg_response_time
                ORDER BY date DESC
                LIMIT 7
                """,
            ).data()
            
            return {
                'system': {
                    'total_users': stats['total_users'] or 0,
                    'total_documents': stats['total_documents'] or 0,
                    'total_queries': stats['total_queries'] or 0,
                    'total_storage': stats['total_storage'] or 0
                },
                'daily_activity': daily_activity
            }