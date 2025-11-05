# Default target
.DEFAULT_GOAL := help

ANSIBLE_PLAYBOOK ?= ansible-playbook
INVENTORY ?= inventory.yml
PLAYBOOK ?= playbook.yml
APP ?= default

# Base vars file
VARS_DIR := roles/aptly_repo/vars
VARS_FILE := $(VARS_DIR)/$(APP).yml

ANSIBLE_LINT ?= ansible-lint

# Help command
help:
	@echo ""
	@echo "Usage:"
	@echo "  make deploy APP=mycli       - Deploy APT repo for 'mycli'"
	@echo "  make deploy APP=anothercli  - Deploy APT repo for 'anothercli'"
	@echo "  make deploy                 - Deploy using default vars (main.yml)"
	@echo "  make ping                   - Check connectivity to hosts"
	@echo "  make lint                   - Run ansible-lint on playbook"
	@echo ""

# Run ansible ping
ping:
	$(ANSIBLE_PLAYBOOK) -i $(INVENTORY) $(PLAYBOOK) --tags ping

# Deploy repository
deploy:
	@if [ -f "$(VARS_FILE)" ]; then \
		echo "-> Using vars file: $(VARS_FILE)"; \
		$(ANSIBLE_PLAYBOOK) -i $(INVENTORY) $(PLAYBOOK) -e "@$(VARS_FILE)"; \
	else \
		echo "Vars file $(VARS_FILE) not found, using default vars."; \
		$(ANSIBLE_PLAYBOOK) -i $(INVENTORY) $(PLAYBOOK); \
	fi

# Run ansible-lint
lint:
	@echo "Running ansible-lint..."
	$(ANSIBLE_LINT) $(PLAYBOOK) roles/

# Clean up .deb uploads (optional)
clean:
	@echo "Cleaning uploaded packages..."
	ansible -i $(INVENTORY) all -b -m file -a "path=/opt/packages state=absent"
	ansible -i $(INVENTORY) all -b -m file -a "path=/opt/packages state=directory mode=0755"
