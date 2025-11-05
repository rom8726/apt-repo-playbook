#!/bin/bash
# Script to install APT repository on client machines

set -e

REPO_NAME="${1:-floxyctl}"
REPO_DOMAIN="${REPO_DOMAIN:-roman2.chudov.fvds.ru}"
REPO_DISTRIBUTION="${REPO_DISTRIBUTION:-stable}"
REPO_COMPONENT="${REPO_COMPONENT:-${REPO_NAME}}"

# Determine protocol (HTTP or HTTPS)
PROTOCOL="https"
if curl -s --head "https://${REPO_DOMAIN}" | head -n 1 | grep -q "200 OK"; then
    PROTOCOL="https"
fi

REPO_URL="${PROTOCOL}://${REPO_DOMAIN}"
GPG_KEY_URL="${REPO_URL}/public.key"
SOURCES_LIST="/etc/apt/sources.list.d/${REPO_NAME}.list"

echo "Setting up APT repository: ${REPO_NAME}"
echo "URL: ${REPO_URL}"
echo ""

# Check if we are root
if [ "$EUID" -ne 0 ]; then 
    echo "Error: root privileges required (use sudo)"
    exit 1
fi

# Add GPG key
echo "Adding GPG key..."
if curl -fsSL "${GPG_KEY_URL}" | apt-key add -; then
    echo "GPG key added successfully"
else
    echo "Warning: failed to add GPG key automatically"
    echo "   Try manually: curl -fsSL ${GPG_KEY_URL} | apt-key add -"
fi

# Add repository
echo ""
echo "Adding repository to sources.list..."
echo "deb ${REPO_URL} ${REPO_DISTRIBUTION} ${REPO_COMPONENT}" | tee "${SOURCES_LIST}"
echo "Repository added to ${SOURCES_LIST}"

# Update apt cache
echo ""
echo "Updating apt cache..."
if apt-get update -o Acquire::http::AllowInsecure=true > /dev/null 2>&1; then
    echo "Apt cache updated successfully"
else
    echo "Warning: failed to update apt cache"
    echo "   Try manually: sudo apt update"
fi

echo ""
echo "Repository ${REPO_NAME} configured successfully!"
echo ""
echo "You can now install packages:"
echo "  sudo apt install <package-name>"
echo ""
echo "To update package list:"
echo "  sudo apt update"
