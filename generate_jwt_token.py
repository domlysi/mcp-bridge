#!/usr/bin/env python3
"""
Generate a valid JWT token for Context Forge admin access
"""

import json
from datetime import datetime, timedelta

import jwt

# Configuration from docker-compose.yml
SECRET_KEY = "my-test-key"
ALGORITHM = "HS256"
ISSUER = "mcpgateway"
AUDIENCE = "mcpgateway-api"


def generate_admin_token():
    """Generate a JWT token for admin access"""

    # Create payload with admin claims
    payload = {
        "sub": "admin@example.com",  # subject (user ID)
        "email": "admin@example.com",
        "iss": ISSUER,  # issuer
        "aud": AUDIENCE,  # audience
        "iat": datetime.utcnow(),  # issued at
        "exp": datetime.utcnow() + timedelta(hours=24),  # expires in 24 hours
        "role": "admin",  # admin role
        "is_admin": True,
        "is_platform_admin": True,
    }

    # Generate the token
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


if __name__ == "__main__":
    token = generate_admin_token()
    print("Generated JWT Token:")
    print(token)
    print("\nYou can use this token as a Bearer token:")
    print(f"Authorization: Bearer {token}")

    # Verify the token can be decoded
    try:
        decoded = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM], audience=AUDIENCE, issuer=ISSUER
        )
        print("\nToken validation successful!")
        print("Decoded payload:")
        print(json.dumps(decoded, indent=2, default=str))
    except Exception as e:
        print(f"\nToken validation failed: {e}")
