import sqlite3
import os
import bcrypt
from datetime import datetime

class UserDatabase:
    def __init__(self, db_path="project_root/data/users.db"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(base_dir, "..", ".."))

        # Build the absolute path to the DB
        absolute_db_path = os.path.join(project_root, db_path)
        os.makedirs(os.path.dirname(absolute_db_path), exist_ok=True)
        self.conn = sqlite3.connect(absolute_db_path)
        self.cursor = self.conn.cursor()
        self._create_user_table()
        self.create_metrics_table()


    def _create_user_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                gender TEXT,
                height FLOAT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def register_user(self, first_name, last_name, date_of_birth, gender, height, username, password):
        if self.user_exists(username):
            return False, "Username already exists"

        # Validate date format
        try:
            datetime.strptime(date_of_birth, '%Y-%m-%d')
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD."

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        try:
            self.cursor.execute('''
                INSERT INTO users (first_name, last_name, date_of_birth, gender, height, username, password)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (first_name, last_name, date_of_birth, gender, height, username, hashed_password))
            self.conn.commit()
            return True, "User registered successfully"
        except Exception as e:
            return False, f"Error: {e}"

    def login_user(self, username, password):
        self.cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = self.cursor.fetchone()
        if user:
            stored_hash = user[7]
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                return user
        return None

    def user_exists(self, username):
        self.cursor.execute('SELECT 1 FROM users WHERE username = ?', (username,))
        return self.cursor.fetchone() is not None
    
    def update_user_by_id(self, user_id, first_name, last_name, date_of_birth, gender, height, username, password):
        # Check if user ID exists
        self.cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not self.cursor.fetchone():
            return False, "User ID does not exist"

        # Check if the username is used by another user
        self.cursor.execute('SELECT id FROM users WHERE username = ? AND id != ?', (username, user_id))
        if self.cursor.fetchone():
            return False, "Username is already taken by another user"

        # Validate date format
        try:
            datetime.strptime(date_of_birth, '%Y-%m-%d')
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD."

        # Hash the new password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        try:
            self.cursor.execute('''
                UPDATE users
                SET first_name = ?, last_name = ?, date_of_birth = ?, gender = ?, height = ?, username = ?, password = ?
                WHERE id = ?
            ''', (first_name, last_name, date_of_birth, gender, height, username, hashed_password, user_id))
            self.conn.commit()
            return True, "User updated successfully"
        except sqlite3.IntegrityError as e:
            return False, f"Integrity error: {e}"
        except Exception as e:
            return False, f"Error: {e}"

    def create_metrics_table(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TIMESTAMP NOT NULL,
                fvc REAL,    -- Forced Vital Capacity
                fev1 REAL,   -- Forced Expiratory Volume in 1 second
                ic REAL,    
                vc REAL, 
                frc REAL,
                tv REAL,
                UNIQUE(user_id, date), -- ensure one entry per user per date
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        self.conn.commit()

    def get_metrics_for_today(self, user_id):
        self.cursor.execute("""
        SELECT *
        FROM metrics
        WHERE user_id = ?
          AND date = DATE('now');
        """, (user_id,))
        return self.cursor.fetchone()
    
    def get_latest_tv_for_user(self, user_id):
        self.cursor.execute("""
        SELECT user_id, date, tv
        FROM metrics
        WHERE user_id = ?
          order by date DESC   
        LIMIT 1  ;
        """, (user_id,))
        return self.cursor.fetchall()

    def count_all_trainings_of_user(self, user_id):
        self.cursor.execute("""
        SELECT COUNT(*)
        FROM metrics
        WHERE user_id = ?
          AND date = DATE('now')
        """, (user_id,))
        return int(self.cursor.fetchone()[0])
    
    def insert_new_training_data(self, user_id, fvc=None, fev1=None, ic=None, vc=None, frc=None, tv=None):
        self.cursor.execute("""
            INSERT INTO metrics (user_id, date, fvc, fev1, ic, vc, frc, tv)
            VALUES (?, DATETIME('now'), ?, ?, ?, ?, ?, ?)
        """, (user_id, fvc, fev1, ic, vc, frc, tv))
        self.conn.commit()
    

    def get_all_metrics(self, user_id):

        # self.cursor.execute('SELECT * FROM users WHERE username = ?', ("ak",))
        # user = self.cursor.fetchone()
        
        self.cursor.execute("""
        SELECT date, tv, fvc, fev1
        FROM metrics
        WHERE user_id = ?
        ORDER BY date DESC
            LIMIT 10
        """, (user_id,))
        result = self.cursor.fetchall()
        return result
     

    def save_or_update_metrics(self, user_id, fvc=None, fev1=None, ic=None, vc=None, frc=None, tv=None):
        self.cursor.execute("""
            INSERT INTO metrics (user_id, date, fvc, fev1, ic, vc, frc, tv)
            VALUES (?, DATE('now'), ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, date) DO UPDATE SET
                fvc  = excluded.fvc,
                fev1 = excluded.fev1,
                ic   = excluded.ic,
                vc   = excluded.vc,
                frc  = excluded.frc,
                tv   = excluded.tv;
        """, (user_id, fvc, fev1, ic, vc, frc, tv))
        
        self.conn.commit()



    def close(self):
        self.conn.close()
