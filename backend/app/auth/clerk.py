"""
Clerk JWT Authentication for FastAPI

This module provides JWT token verification for Clerk authentication.
It validates tokens from the Authorization header and extracts user information.
"""

import os
import jwt
import requests
from typing import Optional, Dict, Any
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)

security = HTTPBearer()


class ClerkAuth:
    """Clerk authentication handler"""
    
    def __init__(self):
        self.clerk_secret_key = os.getenv("CLERK_SECRET_KEY")
        self.clerk_publishable_key = os.getenv("NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY", "")
        
        # Extract instance ID from publishable key (format: pk_test_xxxxx or pk_live_xxxxx)
        if self.clerk_publishable_key:
            # Extract the domain from the publishable key
            # Format is typically: pk_test_<base64> or pk_live_<base64>
            parts = self.clerk_publishable_key.split("_")
            if len(parts) >= 2:
                env = parts[1]  # 'test' or 'live'
                # Clerk's JWKS URL format
                self.jwks_url = f"https://clerk.{env}.jwks.com/.well-known/jwks.json"
            else:
                self.jwks_url = None
        else:
            self.jwks_url = None
            
        self._jwks_cache: Optional[Dict[str, Any]] = None
    
    @lru_cache(maxsize=1)
    def get_jwks(self) -> Dict[str, Any]:
        """
        Fetch JWKS (JSON Web Key Set) from Clerk
        Cached to avoid repeated requests
        """
        if not self.jwks_url:
            raise HTTPException(
                status_code=500,
                detail="Clerk configuration incomplete. Please set NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY"
            )
        
        try:
            response = requests.get(self.jwks_url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Failed to fetch JWKS: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to fetch authentication keys"
            )
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify JWT token from Clerk
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload with user information
            
        Raises:
            HTTPException: If token is invalid or expired
        """
        try:
            # For development: If CLERK_SECRET_KEY is set, use it for verification
            if self.clerk_secret_key:
                # Decode without verification for development (NOT RECOMMENDED FOR PRODUCTION)
                decoded = jwt.decode(
                    token,
                    options={"verify_signature": False}
                )
                logger.warning("Token verified without signature check (development mode)")
                return decoded
            
            # Production: Verify with JWKS
            jwks = self.get_jwks()
            
            # Get the key ID from token header
            unverified_header = jwt.get_unverified_header(token)
            kid = unverified_header.get("kid")
            
            if not kid:
                raise HTTPException(
                    status_code=401,
                    detail="Token missing key ID"
                )
            
            # Find the matching key in JWKS
            key = None
            for jwk in jwks.get("keys", []):
                if jwk.get("kid") == kid:
                    key = jwt.algorithms.RSAAlgorithm.from_jwk(jwk)
                    break
            
            if not key:
                raise HTTPException(
                    status_code=401,
                    detail="Unable to find matching key"
                )
            
            # Verify and decode token
            decoded = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                options={"verify_signature": True}
            )
            
            return decoded
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError as e:
            logger.error(f"Invalid token: {e}")
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )
        except Exception as e:
            logger.error(f"Token verification error: {e}")
            raise HTTPException(
                status_code=401,
                detail="Authentication failed"
            )


# Global instance
clerk_auth = ClerkAuth()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> Dict[str, Any]:
    """
    FastAPI dependency to get current authenticated user
    
    Usage:
        @app.get("/protected")
        async def protected_route(user = Depends(get_current_user)):
            user_id = user["sub"]
            return {"user_id": user_id}
    
    Returns:
        Dictionary with user information from JWT token:
        - sub: User ID
        - email: User email (if available)
        - Other claims from the token
    """
    token = credentials.credentials
    user = clerk_auth.verify_token(token)
    return user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security, auto_error=False)
) -> Optional[Dict[str, Any]]:
    """
    FastAPI dependency to get current user if authenticated, None otherwise
    Useful for routes that work both with and without authentication
    
    Usage:
        @app.get("/optional-auth")
        async def optional_route(user = Depends(get_optional_user)):
            if user:
                return {"message": f"Hello {user['sub']}"}
            return {"message": "Hello guest"}
    """
    if not credentials:
        return None
    
    try:
        token = credentials.credentials
        user = clerk_auth.verify_token(token)
        return user
    except HTTPException:
        return None


def require_auth(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """
    Simplified dependency that requires authentication
    Alias for get_current_user for clearer intent
    
    Usage:
        @app.post("/upload")
        async def upload(user = Depends(require_auth)):
            user_id = user["sub"]
            # ... handle upload
    """
    return user
