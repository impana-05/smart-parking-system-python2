from werkzeug.security import generate_password_hash, check_password_hash
from database import get_user, update_failed_attempts, block_user, reset_failed_attempts

def hash_password(password):
    """Hash password"""
    return generate_password_hash(password)

def verify_password(hashed_password, password):
    """Verify password against hash"""
    return check_password_hash(hashed_password, password)

def authenticate_user(username, password):
    """Authenticate user and handle login security"""
    user = get_user(username)
    
    if not user:
        return None, "Invalid credentials"
    
    if user['is_blocked']:
        return None, "Account is blocked. Contact administrator"
    
    if not verify_password(user['password_hash'], password):
        # Increment failed attempts
        failed_attempts = user['failed_attempts'] + 1
        update_failed_attempts(username, failed_attempts)
        
        if failed_attempts >= 3:
            block_user(username)
            return None, "Account blocked after 3 failed attempts"
        
        return None, f"Invalid credentials. Attempts: {failed_attempts}/3"
    
    # Successful login - reset failed attempts
    reset_failed_attempts(username)
    return user, None

def get_user_role(user):
    """Get user role"""
    return user['role'] if user else None
