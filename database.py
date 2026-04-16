"""
Database models and initialization for Smart Portfolio Selector
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = "portfolio_selector.db"


def init_database():
    """Initialize the database schema"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create matches table
    c.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_description TEXT NOT NULL,
            best_candidate TEXT NOT NULL,
            match_score REAL NOT NULL,
            matched_skills TEXT,
            jd_skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create saved candidates table
    c.execute('''
        CREATE TABLE IF NOT EXISTS saved_candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            skills TEXT NOT NULL,
            match_score REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create analytics table
    c.execute('''
        CREATE TABLE IF NOT EXISTS analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_matches INTEGER DEFAULT 0,
            avg_match_score REAL DEFAULT 0,
            total_candidates INTEGER DEFAULT 0,
            most_searched_skill TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create skill recommendations table
    c.execute('''
        CREATE TABLE IF NOT EXISTS skill_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT NOT NULL,
            missing_skill TEXT NOT NULL,
            importance_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def save_match(job_description: str, best_candidate: str, match_score: float, 
               matched_skills: List[str], jd_skills: List[str]) -> bool:
    """Save a match result to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO matches (job_description, best_candidate, match_score, matched_skills, jd_skills)
            VALUES (?, ?, ?, ?, ?)
        ''', (job_description, best_candidate, match_score, json.dumps(matched_skills), json.dumps(jd_skills)))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving match: {e}")
        return False


def save_candidate(name: str, skills: List[str], match_score: Optional[float] = None, 
                  notes: str = "") -> bool:
    """Save a candidate to favorites"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO saved_candidates (name, skills, match_score, notes)
            VALUES (?, ?, ?, ?)
        ''', (name, json.dumps(skills), match_score, notes))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving candidate: {e}")
        return False


def get_saved_candidates() -> List[Dict]:
    """Get all saved candidates"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM saved_candidates ORDER BY created_at DESC')
        rows = c.fetchall()
        conn.close()
        
        candidates = []
        for row in rows:
            candidates.append({
                'id': row[0],
                'name': row[1],
                'skills': json.loads(row[2]),
                'match_score': row[3],
                'notes': row[4],
                'created_at': row[5]
            })
        return candidates
    except Exception as e:
        print(f"Error retrieving candidates: {e}")
        return []


def get_match_history(limit: int = 10) -> List[Dict]:
    """Get recent match history"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM matches ORDER BY created_at DESC LIMIT ?', (limit,))
        rows = c.fetchall()
        conn.close()
        
        matches = []
        for row in rows:
            matches.append({
                'id': row[0],
                'job_description': row[1][:100] + "...",
                'best_candidate': row[2],
                'match_score': row[3],
                'matched_skills': json.loads(row[4]),
                'jd_skills': json.loads(row[5]),
                'created_at': row[6]
            })
        return matches
    except Exception as e:
        print(f"Error retrieving history: {e}")
        return []


def update_analytics(total_matches: int, avg_score: float, total_candidates: int, 
                     most_searched_skill: str) -> bool:
    """Update analytics data"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            DELETE FROM analytics
        ''')
        c.execute('''
            INSERT INTO analytics (total_matches, avg_match_score, total_candidates, most_searched_skill)
            VALUES (?, ?, ?, ?)
        ''', (total_matches, avg_score, total_candidates, most_searched_skill))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error updating analytics: {e}")
        return False


def get_analytics() -> Dict:
    """Get analytics data"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM analytics LIMIT 1')
        row = c.fetchone()
        conn.close()
        
        if row:
            return {
                'total_matches': row[1],
                'avg_match_score': row[2],
                'total_candidates': row[3],
                'most_searched_skill': row[4]
            }
        return {
            'total_matches': 0,
            'avg_match_score': 0,
            'total_candidates': 0,
            'most_searched_skill': 'N/A'
        }
    except Exception as e:
        print(f"Error retrieving analytics: {e}")
        return {}
