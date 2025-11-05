# APT Repository Playbook

Ansible playbook for deploying a self-hosted APT repository using aptly and nginx with Let's Encrypt SSL support.

## Quick Start

1. Configure your inventory in `inventory.yml`
2. Create or modify variables file in `roles/aptly_repo/vars/`
3. Deploy the repository:
   ```bash
   make deploy APP=your-app-name
   ```

## Prerequisites

- Ansible >= 2.9
- Target server running Debian/Ubuntu
- SSH access to the target server
- Domain name pointing to the server (for Let's Encrypt)

## Configuration

### Variables

Create a variables file in `roles/aptly_repo/vars/` (e.g., `myapp.yml`):

```yaml
aptly_repo_name: "myapp-repo"
aptly_repo_comment: "Repository for myapp"
aptly_distribution: "stable"
aptly_component: "main"
aptly_architectures: "amd64"
aptly_gpg_name: "MyApp Repo Key"
aptly_gpg_email: "admin@example.com"
nginx_root: "/var/www/aptly/public"
aptly_packages_dir: "/opt/packages/myapp"
nginx_domain: "apt.example.com"
```

### Deployment

```bash
# Deploy with specific variables file
make deploy APP=myapp

# Or run directly
ansible-playbook -i inventory.yml playbook.yml -e "@roles/aptly_repo/vars/myapp.yml"
```

## Adding Packages

1. Place `.deb` files in `roles/aptly_repo/files/`
2. Run the playbook - packages will be automatically added and published

Alternatively, upload packages to `/opt/packages/{app-name}/` on the server and run the playbook.

## Client Setup

After deployment, clients can add the repository:

```bash
# Automatic setup
curl -sSL http://your-domain.com/install-repo.sh | sudo bash -s your-app-name

# Manual setup
curl -fsSL http://your-domain.com/public.key | sudo apt-key add -
echo "deb http://your-domain.com stable main" | sudo tee /etc/apt/sources.list.d/your-app.list
sudo apt update
sudo apt install your-package
```

## Features

- Automatic GPG key generation
- Let's Encrypt SSL certificate support
- Automatic repository publishing and updates
- Support for zst compression in .deb packages
- Nginx web server configuration
- Automatic certificate renewal

## Makefile Commands

- `make deploy APP=app-name` - Deploy repository
- `make lint` - Run ansible-lint
- `make ping` - Test connectivity
- `make clean` - Clean up packages directory

## Structure

```
.
├── playbook.yml              # Main playbook
├── inventory.yml             # Server inventory
├── roles/
│   └── aptly_repo/
│       ├── tasks/main.yml    # Main tasks
│       ├── vars/             # Variable files
│       ├── templates/        # Nginx templates
│       └── handlers/         # Handlers
└── install-repo.sh           # Client setup script
```

