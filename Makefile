HOME := $(shell echo $$HOME)


install: vssh.py
	install -m 755 vssh.py $(HOME)/.config/kitty/vssh.py

uninstall:
	rm -f $(HOME)/.config/kitty/vssh.py