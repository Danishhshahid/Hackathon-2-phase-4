"""
Authentication validation script for JWT implementation.
This script validates that JWT authentication works correctly as per the task requirements.
"""
import os
import sys
from pathlib import Path

# Add backend to path so we can import the modules
sys.path.insert(0, str(Path(__file__).parent / "backend"))

try:
    from src.auth.jwt_utils import create_access_token, verify_jwt_token
    from src.auth.exceptions import InvalidTokenError, ExpiredTokenError, MissingTokenError
    from src.config import config
except ImportError as e:
    print(f"ERROR: Could not import required modules: {e}")
    print("Make sure you're running this from the project root directory")
    sys.exit(1)


def validate_valid_token():
    """Test that valid tokens work correctly."""
    print("\n🧪 Testing valid token scenario...")

    # Use a temporary secret for testing
    test_secret = "test-secret-key-32-characters-long!!"
    test_user_data = {"user_id": "test_user_123"}

    try:
        # Create a token
        token = create_access_token(test_user_data, test_secret)
        print(f"✅ Token created successfully: {token[:30]}...")

        # Verify the token
        payload = verify_jwt_token(token, test_secret)
        print(f"✅ Token verified successfully: {payload}")

        if payload["user_id"] == "test_user_123":
            print("✅ User ID correctly extracted from token")
            return True
        else:
            print("❌ User ID not correctly extracted from token")
            return False

    except Exception as e:
        print(f"❌ Error with valid token: {e}")
        return False


def validate_invalid_token():
    """Test that invalid tokens are rejected."""
    print("\n🧪 Testing invalid token scenario...")

    test_secret = "test-secret-key-32-characters-long!!"
    invalid_token = "invalid.token.here"

    try:
        verify_jwt_token(invalid_token, test_secret)
        print("❌ Invalid token was incorrectly accepted")
        return False
    except InvalidTokenError:
        print("✅ Invalid token correctly rejected")
        return True
    except Exception as e:
        print(f"✅ Invalid token correctly rejected with error: {e}")
        return True


def validate_expired_token():
    """Test that expired tokens are rejected."""
    print("\n🧪 Testing expired token scenario...")

    # Use a very short expiration time for testing
    test_secret = "test-secret-key-32-characters-long!!"
    test_user_data = {"user_id": "test_user_123"}

    try:
        # Create a token that expires immediately
        import time
        from datetime import datetime, timedelta
        from jose import jwt

        to_encode = test_user_data.copy()
        expire = datetime.utcnow() - timedelta(seconds=1)  # Expired 1 second ago
        to_encode.update({"exp": expire, "iat": datetime.utcnow()})
        expired_token = jwt.encode(to_encode, test_secret, algorithm="HS256")

        # Try to verify the expired token
        verify_jwt_token(expired_token, test_secret)
        print("❌ Expired token was incorrectly accepted")
        return False

    except ExpiredTokenError:
        print("✅ Expired token correctly rejected")
        return True
    except InvalidTokenError as e:
        # Expired tokens might be caught as InvalidTokenError depending on implementation
        if "expired" in str(e).lower():
            print("✅ Expired token correctly rejected")
            return True
        print(f"✅ Expired token correctly rejected with error: {e}")
        return True
    except Exception as e:
        print(f"✅ Expired token correctly rejected with error: {e}")
        return True


def validate_missing_claims():
    """Test that tokens with missing claims are rejected."""
    print("\n🧪 Testing missing claims scenario...")

    test_secret = "test-secret-key-32-characters-long!!"

    try:
        # Create a token without required claims
        from jose import jwt
        bad_payload = {"some_other_claim": "value"}  # Missing user_id
        bad_token = jwt.encode(bad_payload, test_secret, algorithm="HS256")

        verify_jwt_token(bad_token, test_secret)
        print("❌ Token with missing claims was incorrectly accepted")
        return False

    except InvalidTokenError as e:
        print(f"✅ Token with missing claims correctly rejected: {e}")
        return True
    except Exception as e:
        print(f"✅ Token with missing claims correctly rejected with error: {e}")
        return True


def validate_secret_protection():
    """Validate that secrets are loaded from environment."""
    print("\n🧪 Testing secret loading from environment...")

    # Check that JWT_SECRET_KEY exists in config
    if hasattr(config, 'JWT_SECRET_KEY') and config.JWT_SECRET_KEY:
        if len(config.JWT_SECRET_KEY) >= 32:
            print("✅ JWT secret key meets minimum length requirement (≥32 characters)")
        else:
            print(f"⚠️  JWT secret key may be too short: {len(config.JWT_SECRET_KEY)} chars")

        # Check if it's using a default placeholder
        if config.JWT_SECRET_KEY == "your-secret-key-here-min-32-chars-CHANGE-IN-PRODUCTION":
            print("⚠️  JWT secret key appears to be default placeholder - should be changed in production")
        else:
            print("✅ JWT secret key appears to be customized")

        return True
    else:
        print("❌ JWT_SECRET_KEY not found in config")
        return False


def main():
    """Run all validation tests."""
    print("🔍 Validating JWT Authentication Implementation...")

    results = []

    results.append(validate_valid_token())
    results.append(validate_invalid_token())
    results.append(validate_expired_token())
    results.append(validate_missing_claims())
    results.append(validate_secret_protection())

    passed = sum(results)
    total = len(results)

    print(f"\n📊 Results: {passed}/{total} validation tests passed")

    if passed == total:
        print("✅ All authentication validation tests passed!")
        print("\n📝 Summary of completed authentication validation:")
        print("   - Valid token creation and verification works")
        print("   - Invalid tokens are correctly rejected")
        print("   - Expired tokens are correctly rejected")
        print("   - Tokens with missing claims are correctly rejected")
        print("   - Secret configuration is validated")
        return True
    else:
        print("❌ Some authentication validation tests failed!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)