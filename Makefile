HOME ?= $(shell printf '%s' "$$HOME")

ifeq ($(strip $(HOME)),)
$(error HOME is empty; set HOME before running make install or make uninstall)
endif

KITTY_CONFIG_DIR := $(HOME)/.config/kitty
KITTY_KITTEN_PATH := $(KITTY_CONFIG_DIR)/vssh.py


install: vssh.py
	mkdir -p "$(KITTY_CONFIG_DIR)"
	install -m 755 vssh.py "$(KITTY_KITTEN_PATH)"

uninstall:
	rm -f "$(KITTY_KITTEN_PATH)"
