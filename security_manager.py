import hashlib
import os
import secrets
import re
import time
import logging
from datetime import datetime, timedelta
import sqlite3
from typing import Optional, Dict, List

class SecurityManager:
    def __init__(self):
        self.max_login_attempts = 5
        self.lockout_duration = 300  # 5 minutes
        self.session_timeout = 3600  # 1 hour
        self.failed_attempts = {}
        self.active_sessions = {}
        
        # Setup security logging
        self.setup_security_logging()
        
    def setup_security_logging(self):
        """Setup security event logging"""
        logging.basicConfig(
            filename='security.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('security')
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple:
        """Hash password with salt using PBKDF2"""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Use PBKDF2 with 100,000 iterations
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        return hash_obj.hex(), salt
    
    def verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password against stored hash"""
        try:
            computed_hash, _ = self.hash_password(password, salt)
            return secrets.compare_digest(computed_hash, stored_hash)
        except Exception as e:
            self.logger.error(f"Password verification error: {e}")
            return False
    
    def validate_password_strength(self, password: str) -> tuple[bool, str]:
        """Validate password strength requirements"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        
        return True, "Password meets strength requirements"
    
    def validate_username(self, username: str) -> tuple[bool, str]:
        """Validate username requirements"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        
        if len(username) > 20:
            return False, "Username must be less than 20 characters"
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        return True, "Username is valid"
    
    def check_login_attempts(self, username: str) -> tuple[bool, str]:
        """Check if user is locked out due to failed attempts"""
        if username in self.failed_attempts:
            attempts, last_attempt = self.failed_attempts[username]
            
            # Check if lockout period has expired
            if time.time() - last_attempt > self.lockout_duration:
                del self.failed_attempts[username]
                return True, "Login allowed"
            
            # Check if max attempts exceeded
            if attempts >= self.max_login_attempts:
                remaining_time = int(self.lockout_duration - (time.time() - last_attempt))
                return False, f"Account locked. Try again in {remaining_time} seconds"
        
        return True, "Login allowed"
    
    def record_failed_attempt(self, username: str):
        """Record a failed login attempt"""
        if username in self.failed_attempts:
            attempts, _ = self.failed_attempts[username]
            self.failed_attempts[username] = (attempts + 1, time.time())
        else:
            self.failed_attempts[username] = (1, time.time())
        
        self.logger.warning(f"Failed login attempt for user: {username}")
    
    def clear_failed_attempts(self, username: str):
        """Clear failed attempts for successful login"""
        if username in self.failed_attempts:
            del self.failed_attempts[username]
    
    def create_session(self, username: str) -> str:
        """Create a new secure session"""
        session_token = secrets.token_urlsafe(32)
        session_data = {
            'username': username,
            'created_at': datetime.now(),
            'last_activity': datetime.now(),
            'ip_address': self.get_client_ip(),
            'user_agent': self.get_user_agent()
        }
        
        self.active_sessions[session_token] = session_data
        self.logger.info(f"Session created for user: {username}")
        return session_token
    
    def validate_session(self, session_token: str) -> tuple[bool, Optional[str]]:
        """Validate session token and check timeout"""
        if session_token not in self.active_sessions:
            return False, None
        
        session_data = self.active_sessions[session_token]
        last_activity = session_data['last_activity']
        
        # Check session timeout
        if datetime.now() - last_activity > timedelta(seconds=self.session_timeout):
            self.destroy_session(session_token)
            return False, None
        
        # Update last activity
        session_data['last_activity'] = datetime.now()
        return True, session_data['username']
    
    def destroy_session(self, session_token: str):
        """Destroy a session"""
        if session_token in self.active_sessions:
            username = self.active_sessions[session_token]['username']
            del self.active_sessions[session_token]
            self.logger.info(f"Session destroyed for user: {username}")
    
    def get_client_ip(self) -> str:
        """Get client IP address (placeholder for web implementation)"""
        return "127.0.0.1"  # Localhost for desktop app
    
    def get_user_agent(self) -> str:
        """Get user agent (placeholder for web implementation)"""
        return "Virtual-Interaction-Suite-Desktop"
    
    def sanitize_input(self, input_str: str) -> str:
        """Sanitize user input to prevent injection attacks"""
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>"\']', '', input_str)
        # Limit length
        return sanitized[:100]
    
    def validate_file_path(self, file_path: str) -> bool:
        """Validate file path to prevent path traversal attacks"""
        # Check for path traversal attempts
        if '..' in file_path or '//' in file_path:
            return False
        
        # Ensure path is within allowed directory
        allowed_dir = os.getcwd()
        abs_path = os.path.abspath(file_path)
        return abs_path.startswith(allowed_dir)
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data (basic implementation)"""
        # In a production environment, use proper encryption libraries
        # This is a simple XOR encryption for demonstration
        key = b'SECRET_KEY_123'
        encrypted = bytes(a ^ b for a, b in zip(data.encode(), key * (len(data) // len(key) + 1)))
        return encrypted.hex()
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            key = b'SECRET_KEY_123'
            encrypted_bytes = bytes.fromhex(encrypted_data)
            decrypted = bytes(a ^ b for a, b in zip(encrypted_bytes, key * (len(encrypted_bytes) // len(key) + 1)))
            return decrypted.decode()
        except Exception as e:
            self.logger.error(f"Decryption error: {e}")
            return ""
    
    def log_security_event(self, event_type: str, username: str, details: str = ""):
        """Log security events"""
        self.logger.info(f"SECURITY_EVENT: {event_type} - User: {username} - Details: {details}")
    
    def get_security_report(self) -> Dict:
        """Generate security report"""
        return {
            'active_sessions': len(self.active_sessions),
            'failed_attempts': len(self.failed_attempts),
            'locked_accounts': [user for user, (attempts, _) in self.failed_attempts.items() if attempts >= self.max_login_attempts],
            'last_events': self.get_recent_security_events()
        }
    
    def get_recent_security_events(self, limit: int = 10) -> List[str]:
        """Get recent security events from log"""
        try:
            with open('security.log', 'r') as f:
                lines = f.readlines()
                return lines[-limit:] if lines else []
        except FileNotFoundError:
            return []

# Global security manager instance
security_manager = SecurityManager() 