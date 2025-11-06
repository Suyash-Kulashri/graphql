#!/usr/bin/env python3
"""
Clear all data from Neo4j database
"""

import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

def clear_database():
    """Clear all nodes and relationships from Neo4j."""
    
    neo4j_uri = os.getenv("NEO4J_URI")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD")
    
    if not neo4j_uri:
        neo4j_uri = "neo4j://localhost:7687"
    
    if not neo4j_password:
        print("ERROR: NEO4J_PASSWORD not set")
        return
    
    print("="*60)
    print("Neo4j Database Clear")
    print("="*60)
    
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
    
    with driver.session() as session:
        # Count before deletion
        result = session.run("MATCH (n) RETURN count(n) as count")
        before_count = result.single()["count"]
        
        print(f"\nNodes before deletion: {before_count}")
        
        if before_count > 0:
            response = input(f"\n⚠️  This will delete ALL {before_count} nodes. Continue? (yes/no): ")
            
            if response.lower() != 'yes':
                print("Operation cancelled.")
                driver.close()
                return
            
            print("\nDeleting all nodes and relationships...")
            
            # Delete all nodes and relationships
            session.run("MATCH (n) DETACH DELETE n")
            
            # Verify deletion
            result = session.run("MATCH (n) RETURN count(n) as count")
            after_count = result.single()["count"]
            
            print(f"✅ Deleted {before_count - after_count} nodes")
            print(f"Remaining nodes: {after_count}")
            
            # Drop constraints and indexes
            print("\nDropping constraints and indexes...")
            try:
                session.run("DROP CONSTRAINT product_part_number IF EXISTS")
                session.run("DROP INDEX product_name IF EXISTS")
                session.run("DROP INDEX product_series IF EXISTS")
                session.run("DROP INDEX product_category IF EXISTS")
                print("✅ Constraints and indexes dropped")
            except Exception as e:
                print(f"Note: {e}")
            
            print("\n" + "="*60)
            print("✅ Database cleared successfully!")
            print("="*60)
        else:
            print("\nDatabase is already empty.")
    
    driver.close()

if __name__ == "__main__":
    clear_database()

