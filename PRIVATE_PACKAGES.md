# Private Packages Support

This playbook supports private packages with token-based authentication for temporary licenses.

## Features

- **Public packages**: Accessible without authentication
- **Private packages**: Protected by token authentication
- **Temporary licenses**: Tokens expire after a configurable duration (default: 1 year)
- **Per-package access control**: Each token can grant access to specific packages

## Configuration

Enable private packages in your variables file (e.g., `roles/aptly_repo/vars/myapp.yml`):

```yaml
private_packages_enabled: true
private_component: "private"
tokens_db_path: "/var/lib/apt-repo/tokens.json"
tokens_api_port: 8080
```

## Repository Structure

- **Public packages**: Place `.deb` files in `/opt/packages/{app-name}/`
- **Private packages**: Place `.deb` files in `/opt/packages/{app-name}/private/`

## Token Management

### Creating Tokens

Generate a token for a user with access to specific packages:

```bash
# Create token valid for 1 year (default)
sudo token-manager create username package1 package2

# Create token valid for custom duration (e.g., 6 months = 180 days)
sudo token-manager create username package1 package2 --duration 180
```

The command will output:
- The generated token
- Username
- Packages list
- Expiration date

### Listing Tokens

```bash
# List all tokens
sudo token-manager list

# List tokens for specific user
sudo token-manager list --username username
```

### Verifying Tokens

```bash
# Verify token
sudo token-manager verify <token>

# Verify token access to specific package
sudo token-manager verify <token> --package package1
```

### Revoking Tokens

```bash
sudo token-manager revoke <token>
```

### Cleanup Expired Tokens

Expired tokens are automatically cleaned up by a cron job running daily at 2 AM. You can also manually clean them:

```bash
sudo token-manager cleanup
```

## Client Setup

### Public Repository

```bash
curl -sSL https://your-domain.com/install-repo.sh | sudo bash -s app-name
```

### Private Repository with Token

```bash
# Get your token from the repository administrator
TOKEN="your-token-here"

# Install private repository
curl -sSL https://your-domain.com/install-repo.sh | sudo bash -s app-name "$TOKEN"
```

Or manually:

```bash
# Add GPG key
curl -fsSL https://your-domain.com/public.key | sudo apt-key add -

# Add private repository with token
echo "deb https://your-domain.com?token=${TOKEN} stable private" | sudo tee /etc/apt/sources.list.d/app-name-private.list

# Update apt cache
sudo apt update

# Install private package
sudo apt install package1
```

## How It Works

1. **Token Storage**: Tokens are stored in JSON format at `/var/lib/apt-repo/tokens.json`
2. **Token API**: A Python HTTP API runs on port 8080 (configurable) to verify tokens
3. **Nginx Integration**: Nginx uses `auth_request` module to check tokens via the API
4. **Token Format**: Tokens are URL-safe random strings (32 characters)
5. **Access Control**: Each token can grant access to specific packages
6. **Expiration**: Tokens automatically expire after the configured duration

## Security Considerations

- Tokens are stored in plain text JSON - ensure file permissions are restricted
- Token API listens only on localhost (127.0.0.1)
- HTTPS is recommended for production use
- Tokens should be kept secret and not shared
- Regularly review and revoke unused tokens

## Troubleshooting

### Token not working

1. Check if token exists: `sudo token-manager list`
2. Verify token: `sudo token-manager verify <token>`
3. Check token expiration date
4. Ensure token API is running: `sudo systemctl status token-auth-api`
5. Check nginx logs: `sudo tail -f /var/log/nginx/error.log`

### Token API not starting

1. Check Python version: `python3 --version` (requires Python 3.6+)
2. Check service logs: `sudo journalctl -u token-auth-api`
3. Verify file permissions: `/usr/local/bin/token-auth-api` should be executable
4. Check if port is in use: `sudo netstat -tlnp | grep 8080`

## API Endpoints

The token API exposes the following endpoints:

- `GET /verify?token=<token>` - Verify token (returns 200 if valid, 403 if invalid)
- `GET /verify?token=<token>&package=<package>` - Verify token access to specific package
- `GET /health` - Health check endpoint

These endpoints are only accessible from localhost (via nginx auth_request).

