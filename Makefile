# SPDX-License-Identifier: GPL-2.0-or-later
.DEFAULT_GOAL := all
.PHONY: all install test deb

prefix ?= /usr

all:
	bash -n usr/sbin/armsom-overlay
	python3 -B -c 'import ast, pathlib; p = pathlib.Path("usr/lib/armsom-overlay/overlay.py"); ast.parse(p.read_bytes(), filename=str(p))'

install:
	install -Dm755 usr/sbin/armsom-overlay "$(DESTDIR)$(prefix)/sbin/armsom-overlay"
	install -Dm644 usr/lib/armsom-overlay/overlay.py "$(DESTDIR)$(prefix)/lib/armsom-overlay/overlay.py"

test:
	python3 -B -m unittest discover -s tests -p 'test_*.py'

deb:
	./build-deb.sh
