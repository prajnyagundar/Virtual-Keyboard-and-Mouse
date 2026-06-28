import sqlite3
import hashlib
import os
from datetime import datetime
from security_manager import security_manager

DB_NAME = 'users.db'

def init_db():
    """Initializes the database and creates the users table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create users table with enhanced security fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_login DATETIME,
            failed_attempts INTEGER DEFAULT 0,
            account_locked BOOLEAN DEFAULT 0,
            lockout_until DATETIME
        )
    ''')
    
    # Create sessions table for tracking user sessions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            end_time DATETIME,
            duration_seconds INTEGER DEFAULT 0,
            ip_address TEXT,
            user_agent TEXT,
            FOREIGN KEY (username) REFERENCES users (username)
        )
    ''')
    
    # Create keystrokes table for tracking typing activity
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS keystrokes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            session_id INTEGER,
            keystroke_count INTEGER DEFAULT 0,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users (username),
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    # Create clicks table for tracking mouse clicks
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clicks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            session_id INTEGER,
            click_type TEXT DEFAULT 'left',  -- left, right, scroll
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users (username),
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    # Create user_stats table for aggregated statistics
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            total_sessions INTEGER DEFAULT 0,
            total_keystrokes INTEGER DEFAULT 0,
            total_clicks INTEGER DEFAULT 0,
            total_time_seconds INTEGER DEFAULT 0,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users (username)
        )
    ''')
    
    # Create security_events table for logging
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            event_type TEXT NOT NULL,
            event_details TEXT,
            ip_address TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' initialized successfully with security features.")


def register_user(username, password):
    """Registers a new user with enhanced security validation."""
    # Validate input
    username = security_manager.sanitize_input(username)
    
    # Validate username
    is_valid, message = security_manager.validate_username(username)
    if not is_valid:
        security_manager.log_security_event("REGISTRATION_FAILED", username, f"Invalid username: {message}")
        return False, message
    
    # Validate password strength
    is_strong, message = security_manager.validate_password_strength(password)
    if not is_strong:
        security_manager.log_security_event("REGISTRATION_FAILED", username, f"Weak password: {message}")
        return False, message
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Hash password with salt
        password_hash, salt = security_manager.hash_password(password)
        
        cursor.execute("""
            INSERT INTO users (username, password_hash, salt) 
            VALUES (?, ?, ?)
        """, (username, password_hash, salt))
        
        # Initialize user stats
        cursor.execute("INSERT INTO user_stats (username) VALUES (?)", (username,))
        
        # Log successful registration
        security_manager.log_security_event("REGISTRATION_SUCCESS", username, "User registered successfully")
        
        conn.commit()
        conn.close()
        return True, "Registration successful"
        
    except sqlite3.IntegrityError:
        conn.close()
        security_manager.log_security_event("REGISTRATION_FAILED", username, "Username already exists")
        return False, "Username already exists"
    except Exception as e:
        conn.close()
        security_manager.log_security_event("REGISTRATION_ERROR", username, f"Database error: {str(e)}")
        return False, "Registration failed due to system error"


def authenticate_user(username, password):
    """Authenticates a user with enhanced security checks."""
    # Check for account lockout
    can_login, message = security_manager.check_login_attempts(username)
    if not can_login:
        security_manager.log_security_event("LOGIN_BLOCKED", username, message)
        return False, message
    
    # Validate input
    username = security_manager.sanitize_input(username)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Get user data
        cursor.execute("""
            SELECT password_hash, salt, account_locked, lockout_until 
            FROM users WHERE username = ?
        """, (username,))
        
        result = cursor.fetchone()
        if not result:
            security_manager.record_failed_attempt(username)
            security_manager.log_security_event("LOGIN_FAILED", username, "User not found")
            conn.close()
            return False, "Invalid username or password"
        
        stored_hash, salt, account_locked, lockout_until = result
        
        # Check if account is locked
        if account_locked and lockout_until:
            lockout_time = datetime.fromisoformat(lockout_until)
            if datetime.now() < lockout_time:
                remaining_time = int((lockout_time - datetime.now()).total_seconds())
                security_manager.log_security_event("LOGIN_BLOCKED", username, f"Account locked until {lockout_until}")
                conn.close()
                return False, f"Account locked. Try again in {remaining_time} seconds"
            else:
                # Unlock account if lockout period has expired
                cursor.execute("""
                    UPDATE users SET account_locked = 0, failed_attempts = 0, lockout_until = NULL 
                    WHERE username = ?
                """, (username,))
        
        # Verify password
        if security_manager.verify_password(password, stored_hash, salt):
            # Successful login
            security_manager.clear_failed_attempts(username)
            
            # Reset failed attempts in database
            cursor.execute("""
                UPDATE users SET failed_attempts = 0, last_login = CURRENT_TIMESTAMP 
                WHERE username = ?
            """, (username,))
            
            # Create session
            session_token = security_manager.create_session(username)
            
            # Store session in database
            cursor.execute("""
                INSERT INTO sessions (username, session_token, ip_address, user_agent) 
                VALUES (?, ?, ?, ?)
            """, (username, session_token, security_manager.get_client_ip(), security_manager.get_user_agent()))
            
            security_manager.log_security_event("LOGIN_SUCCESS", username, "User logged in successfully")
            conn.commit()
            conn.close()
            return True, session_token
        else:
            # Failed login
            security_manager.record_failed_attempt(username)
            
            # Update failed attempts in database
            cursor.execute("""
                UPDATE users SET failed_attempts = failed_attempts + 1 
                WHERE username = ?
            """, (username,))
            
            # Check if account should be locked
            cursor.execute("SELECT failed_attempts FROM users WHERE username = ?", (username,))
            failed_count = cursor.fetchone()[0]
            
            if failed_count >= security_manager.max_login_attempts:
                lockout_until = datetime.now().timestamp() + security_manager.lockout_duration
                cursor.execute("""
                    UPDATE users SET account_locked = 1, lockout_until = ? 
                    WHERE username = ?
                """, (datetime.fromtimestamp(lockout_until).isoformat(), username))
            
            security_manager.log_security_event("LOGIN_FAILED", username, "Invalid password")
            conn.commit()
            conn.close()
            return False, "Invalid username or password"
            
    except Exception as e:
        conn.close()
        security_manager.log_security_event("LOGIN_ERROR", username, f"Authentication error: {str(e)}")
        return False, "Authentication failed due to system error"


def validate_session(session_token):
    """Validate session token"""
    return security_manager.validate_session(session_token)


def logout_user(session_token):
    """Logout user and destroy session"""
    if session_token:
        username = security_manager.active_sessions.get(session_token, {}).get('username')
        if username:
            security_manager.log_security_event("LOGOUT", username, "User logged out")
        
        security_manager.destroy_session(session_token)
        
        # Update session in database
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE sessions SET end_time = CURRENT_TIMESTAMP 
            WHERE session_token = ?
        """, (session_token,))
        conn.commit()
        conn.close()


def start_user_session(username):
    """Start a new session for the user"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Create session token
        session_token = security_manager.create_session(username)
        
        cursor.execute("""
            INSERT INTO sessions (username, session_token, ip_address, user_agent) 
            VALUES (?, ?, ?, ?)
        """, (username, session_token, security_manager.get_client_ip(), security_manager.get_user_agent()))
        
        session_id = cursor.lastrowid
        
        # Update total sessions count
        cursor.execute("""
            UPDATE user_stats 
            SET total_sessions = total_sessions + 1,
                last_updated = CURRENT_TIMESTAMP
            WHERE username = ?
        """, (username,))
        
        conn.commit()
        conn.close()
        return session_id
    except Exception as e:
        print(f"Error starting session: {e}")
        conn.close()
        return None


def end_user_session(session_id):
    """End a user session and calculate duration"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Get session start time
        cursor.execute("SELECT username, start_time FROM sessions WHERE id = ?", (session_id,))
        session_data = cursor.fetchone()
        
        if session_data:
            username, start_time = session_data
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.now()
            duration = int((end_dt - start_dt).total_seconds())
            
            # Update session with end time and duration
            cursor.execute("""
                UPDATE sessions 
                SET end_time = CURRENT_TIMESTAMP, duration_seconds = ?
                WHERE id = ?
            """, (duration, session_id))
            
            # Update total time in user stats
            cursor.execute("""
                UPDATE user_stats 
                SET total_time_seconds = total_time_seconds + ?,
                    last_updated = CURRENT_TIMESTAMP
                WHERE username = ?
            """, (duration, username))
            
            conn.commit()
            conn.close()
            return True
    except Exception as e:
        print(f"Error ending session: {e}")
        conn.close()
        return False


def record_keystroke(username, session_id=None):
    """Record a keystroke for the user"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # If no session_id provided, get the current active session
        if session_id is None:
            cursor.execute("""
                SELECT id FROM sessions 
                WHERE username = ? AND end_time IS NULL 
                ORDER BY start_time DESC LIMIT 1
            """, (username,))
            result = cursor.fetchone()
            session_id = result[0] if result else None
        
        if session_id:
            cursor.execute("""
                INSERT INTO keystrokes (username, session_id, keystroke_count) 
                VALUES (?, ?, 1)
            """, (username, session_id))
        
        # Update total keystrokes in user stats
        cursor.execute("""
            UPDATE user_stats 
            SET total_keystrokes = total_keystrokes + 1,
                last_updated = CURRENT_TIMESTAMP
            WHERE username = ?
        """, (username,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error recording keystroke: {e}")
        conn.close()
        return False


def record_click(username, click_type='left', session_id=None):
    """Record a mouse click for the user"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # If no session_id provided, get the current active session
        if session_id is None:
            cursor.execute("""
                SELECT id FROM sessions 
                WHERE username = ? AND end_time IS NULL 
                ORDER BY start_time DESC LIMIT 1
            """, (username,))
            result = cursor.fetchone()
            session_id = result[0] if result else None
        
        if session_id:
            cursor.execute("""
                INSERT INTO clicks (username, session_id, click_type) 
                VALUES (?, ?, ?)
            """, (username, session_id, click_type))
        
        # Update total clicks in user stats
        cursor.execute("""
            UPDATE user_stats 
            SET total_clicks = total_clicks + 1,
                last_updated = CURRENT_TIMESTAMP
            WHERE username = ?
        """, (username,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error recording click: {e}")
        conn.close()
        return False


def get_user_statistics(username):
    """Get comprehensive user statistics"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Get basic stats
        cursor.execute("""
            SELECT total_sessions, total_keystrokes, total_clicks, total_time_seconds
            FROM user_stats WHERE username = ?
        """, (username,))
        
        stats = cursor.fetchone()
        if stats:
            total_sessions, total_keystrokes, total_clicks, total_time_seconds = stats
        else:
            total_sessions = total_keystrokes = total_clicks = total_time_seconds = 0
        
        # Get current session info
        cursor.execute("""
            SELECT id, start_time FROM sessions 
            WHERE username = ? AND end_time IS NULL 
            ORDER BY start_time DESC LIMIT 1
        """, (username,))
        
        current_session = cursor.fetchone()
        current_session_id = current_session[0] if current_session else None
        session_start_time = current_session[1] if current_session else None
        
        # Calculate session duration if active
        session_duration = 0
        if session_start_time:
            start_dt = datetime.fromisoformat(session_start_time.replace('Z', '+00:00'))
            current_dt = datetime.now()
            session_duration = int((current_dt - start_dt).total_seconds())
        
        # Calculate rating based on activity (simple algorithm)
        rating = 0.0
        if total_sessions > 0:
            # Base rating on sessions, keystrokes, and time
            session_score = min(total_sessions / 10, 1.0)  # Max 1 point for 10+ sessions
            keystroke_score = min(total_keystrokes / 1000, 2.0)  # Max 2 points for 1000+ keystrokes
            time_score = min(total_time_seconds / 3600, 2.0)  # Max 2 points for 1+ hour total time
            rating = min((session_score + keystroke_score + time_score) / 5.0 * 5.0, 5.0)
        
        conn.close()
        
        return {
            'sessions': total_sessions,
            'keystrokes': total_keystrokes,
            'clicks': total_clicks,
            'rating': round(rating, 1),
            'total_time_seconds': total_time_seconds,
            'current_session_id': current_session_id,
            'session_duration': session_duration
        }
        
    except Exception as e:
        print(f"Error getting user statistics: {e}")
        conn.close()
        return {
            'sessions': 0,
            'keystrokes': 0,
            'clicks': 0,
            'rating': 0.0,
            'total_time_seconds': 0,
            'current_session_id': None,
            'session_duration': 0
        }


def get_session_keystrokes(username, session_id):
    """Get keystrokes for a specific session"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM keystrokes 
            WHERE username = ? AND session_id = ?
        """, (username, session_id))
        
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except Exception as e:
        print(f"Error getting session keystrokes: {e}")
        conn.close()
        return 0


def get_session_clicks(username, session_id):
    """Get clicks for a specific session"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM clicks 
            WHERE username = ? AND session_id = ?
        """, (username, session_id))
        
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except Exception as e:
        print(f"Error getting session clicks: {e}")
        conn.close()
        return 0


def get_security_events(username=None, limit=50):
    """Get security events for monitoring"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        if username:
            cursor.execute("""
                SELECT event_type, event_details, timestamp 
                FROM security_events 
                WHERE username = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (username, limit))
        else:
            cursor.execute("""
                SELECT username, event_type, event_details, timestamp 
                FROM security_events 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
        
        events = cursor.fetchall()
        conn.close()
        return events
    except Exception as e:
        print(f"Error getting security events: {e}")
        conn.close()
        return []


if __name__ == '__main__':
    init_db()
