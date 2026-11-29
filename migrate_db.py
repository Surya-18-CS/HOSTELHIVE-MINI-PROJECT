"""
Database schema synchronization and migration script for HostelHive.
Safely adds new columns and tables without destroying existing records.
"""
import os
import sqlite3
from app import create_app
from app.extensions import db

def run_migrations():
    app = create_app()
    with app.app_context():
        # First create any missing tables using SQLAlchemy
        print("[MIGRATION] Creating any newly defined tables...")
        db.create_all()
        
        # Check if we are running SQLite or MySQL
        engine_uri = str(db.engine.url)
        from config import BASE_DIR
        db_path = BASE_DIR / 'hostelhive.db'
        print(f"[MIGRATION] Target database engine: {engine_uri}, file: {db_path}")
        
        if 'sqlite' in engine_uri:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # 1. Check complaints columns
            cursor.execute("PRAGMA table_info(complaints)")
            existing_cols = [row[1] for row in cursor.fetchall()]
            
            new_complaint_cols = [
                ("ai_authenticity", "VARCHAR(30) DEFAULT 'Likely Genuine'"),
                ("ai_authenticity_reason", "TEXT NULL"),
                ("verification_status", "VARCHAR(30) DEFAULT 'Not Required'"),
                ("warden_decision", "VARCHAR(30) NULL"),
                ("warden_decision_remarks", "TEXT NULL"),
                ("verified_by_warden_id", "INTEGER NULL"),
                ("verification_timestamp", "DATETIME NULL")
            ]
            
            for col_name, col_type in new_complaint_cols:
                if col_name not in existing_cols:
                    print(f"  -> Adding column {col_name} to complaints table...")
                    cursor.execute(f"ALTER TABLE complaints ADD COLUMN {col_name} {col_type}")
                    
            conn.commit()
            conn.close()
            print("[MIGRATION] SQLite column sync completed successfully.")
            
        elif 'mysql' in engine_uri:
            # For MySQL, run ALTER TABLE ADD COLUMN IF NOT EXISTS
            with db.engine.connect() as conn:
                mysql_cols = [
                    ("ai_authenticity", "VARCHAR(30) DEFAULT 'Likely Genuine'"),
                    ("ai_authenticity_reason", "TEXT NULL"),
                    ("verification_status", "VARCHAR(30) DEFAULT 'Not Required'"),
                    ("warden_decision", "VARCHAR(30) NULL"),
                    ("warden_decision_remarks", "TEXT NULL"),
                    ("verified_by_warden_id", "INT NULL"),
                    ("verification_timestamp", "DATETIME NULL")
                ]
                for col_name, col_type in mysql_cols:
                    try:
                        conn.execute(db.text(f"ALTER TABLE complaints ADD COLUMN {col_name} {col_type}"))
                        print(f"  -> Added {col_name} to MySQL complaints table.")
                    except Exception as e:
                        # Column may already exist
                        pass
                conn.commit()
            print("[MIGRATION] MySQL column sync completed successfully.")

if __name__ == '__main__':
    run_migrations()
