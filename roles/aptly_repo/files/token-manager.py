#!/usr/bin/env python3
"""
Token Manager for Private APT Repository Access
Manages temporary licenses/tokens for accessing private packages
"""

import json
import os
import sys
import secrets
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import hashlib

TOKEN_LENGTH = 32
DEFAULT_DURATION_DAYS = 365


class TokenManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.tokens = self._load_tokens()

    def _load_tokens(self) -> Dict:
        """Load tokens from JSON file"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"tokens": {}, "users": {}}
        return {"tokens": {}, "users": {}}

    def _save_tokens(self):
        """Save tokens to JSON file"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, 'w') as f:
            json.dump(self.tokens, f, indent=2)

    def _generate_token(self) -> str:
        """Generate a secure random token"""
        return secrets.token_urlsafe(TOKEN_LENGTH)

    def create_token(
        self,
        username: str,
        packages: List[str],
        duration_days: int = DEFAULT_DURATION_DAYS
    ) -> str:
        """Create a new token for user with access to specific packages"""
        token = self._generate_token()
        expires_at = (datetime.utcnow() + timedelta(days=duration_days)).isoformat() + 'Z'
        
        token_data = {
            "username": username,
            "packages": packages,
            "expires_at": expires_at,
            "created_at": datetime.utcnow().isoformat() + 'Z',
            "active": True
        }
        
        self.tokens["tokens"][token] = token_data
        
        # Track user tokens
        if username not in self.tokens["users"]:
            self.tokens["users"][username] = []
        self.tokens["users"][username].append(token)
        
        self._save_tokens()
        return token

    def verify_token(self, token: str, package: Optional[str] = None) -> bool:
        """Verify if token is valid and has access to package"""
        if token not in self.tokens["tokens"]:
            return False
        
        token_data = self.tokens["tokens"][token]
        
        # Check if token is active
        if not token_data.get("active", True):
            return False
        
        # Check expiration
        expires_at = datetime.fromisoformat(token_data["expires_at"].replace('Z', '+00:00'))
        if datetime.utcnow() > expires_at.replace(tzinfo=None):
            return False
        
        # Check package access if specified
        if package:
            if package not in token_data["packages"]:
                return False
        
        return True

    def revoke_token(self, token: str) -> bool:
        """Revoke a token"""
        if token in self.tokens["tokens"]:
            self.tokens["tokens"][token]["active"] = False
            self._save_tokens()
            return True
        return False

    def list_tokens(self, username: Optional[str] = None) -> List[Dict]:
        """List all tokens or tokens for a specific user"""
        result = []
        for token, data in self.tokens["tokens"].items():
            if username and data["username"] != username:
                continue
            result.append({
                "token": token,
                **data
            })
        return result

    def cleanup_expired(self) -> int:
        """Remove expired tokens"""
        now = datetime.utcnow()
        expired = []
        
        for token, data in self.tokens["tokens"].items():
            expires_at = datetime.fromisoformat(data["expires_at"].replace('Z', '+00:00'))
            if now > expires_at.replace(tzinfo=None):
                expired.append(token)
        
        for token in expired:
            del self.tokens["tokens"][token]
        
        if expired:
            self._save_tokens()
        
        return len(expired)


def main():
    parser = argparse.ArgumentParser(description='Manage tokens for private APT repository')
    parser.add_argument('--db', default='/var/lib/apt-repo/tokens.json', help='Path to tokens database')
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Create token
    create_parser = subparsers.add_parser('create', help='Create a new token')
    create_parser.add_argument('username', help='Username')
    create_parser.add_argument('packages', nargs='+', help='Package names')
    create_parser.add_argument('--duration', type=int, default=DEFAULT_DURATION_DAYS, help='Duration in days')
    
    # Verify token
    verify_parser = subparsers.add_parser('verify', help='Verify a token')
    verify_parser.add_argument('token', help='Token to verify')
    verify_parser.add_argument('--package', help='Package to check access for')
    
    # Revoke token
    revoke_parser = subparsers.add_parser('revoke', help='Revoke a token')
    revoke_parser.add_argument('token', help='Token to revoke')
    
    # List tokens
    list_parser = subparsers.add_parser('list', help='List tokens')
    list_parser.add_argument('--username', help='Filter by username')
    
    # Cleanup
    cleanup_parser = subparsers.add_parser('cleanup', help='Remove expired tokens')
    
    args = parser.parse_args()
    
    manager = TokenManager(args.db)
    
    if args.command == 'create':
        token = manager.create_token(args.username, args.packages, args.duration)
        print(f"Token created: {token}")
        print(f"Username: {args.username}")
        print(f"Packages: {', '.join(args.packages)}")
        print(f"Expires: {manager.tokens['tokens'][token]['expires_at']}")
        sys.exit(0)
    
    elif args.command == 'verify':
        result = manager.verify_token(args.token, args.package)
        if result:
            print("Token is valid")
            sys.exit(0)
        else:
            print("Token is invalid or expired", file=sys.stderr)
            sys.exit(1)
    
    elif args.command == 'revoke':
        if manager.revoke_token(args.token):
            print("Token revoked")
            sys.exit(0)
        else:
            print("Token not found", file=sys.stderr)
            sys.exit(1)
    
    elif args.command == 'list':
        tokens = manager.list_tokens(args.username)
        if tokens:
            for token_data in tokens:
                print(f"Token: {token_data['token']}")
                print(f"  Username: {token_data['username']}")
                print(f"  Packages: {', '.join(token_data['packages'])}")
                print(f"  Expires: {token_data['expires_at']}")
                print(f"  Active: {token_data.get('active', True)}")
                print()
        else:
            print("No tokens found")
        sys.exit(0)
    
    elif args.command == 'cleanup':
        count = manager.cleanup_expired()
        print(f"Removed {count} expired tokens")
        sys.exit(0)
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()

