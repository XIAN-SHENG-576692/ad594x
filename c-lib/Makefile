PYTHON ?= python3

.PHONY: all generate test debug prefix-test package
all: generate
	$(MAKE) -C generated/concrete -f ../../setup/build.mk

generate:
	$(PYTHON) tools/generate.py

test: generate
	$(MAKE) -C generated/concrete -f ../../setup/build.mk test

debug: generate
	$(MAKE) -C generated/concrete -f ../../setup/build.mk test BUILD=debug CFLAGS="-O0 -g3 -fsanitize=undefined -fsanitize-undefined-trap-on-error"

prefix-test: generate
	$(PYTHON) tools/generate.py --prefix-template
	$(PYTHON) tools/materialize.py generated/prefix-template generated/rematerialized --prefix ad594x
	cmp ../LICENSE generated/rematerialized/LICENSE
	diff -r generated/concrete/include generated/rematerialized/include
	diff -r generated/concrete/src generated/rematerialized/src
	diff -r generated/concrete/tests generated/rematerialized/tests
	$(PYTHON) tools/materialize.py generated/prefix-template generated/custom --prefix sensor
	$(PYTHON) tools/generate.py --prefix sensor --output generated/custom-direct
	diff -r generated/custom-direct/include generated/custom/include
	diff -r generated/custom-direct/src generated/custom/src
	diff -r generated/custom-direct/tests generated/custom/tests
	$(MAKE) -C generated/custom -f ../../setup/build.mk test
	$(PYTHON) tools/materialize.py generated/prefix-template generated/unprefixed --prefix ""
	$(MAKE) -C generated/unprefixed -f ../../setup/build.mk test

package: prefix-test
	mkdir -p generated/releases
	cp setup/build.mk generated/concrete/Makefile
	cp docs/library.md generated/concrete/README.md
	cp tools/materialize.py generated/prefix-template/
	cp setup/build.mk generated/prefix-template/Makefile
	cp docs/library.md generated/prefix-template/README.md
	tar -czf generated/releases/ad594x-concrete.tar.gz -C generated/concrete include src tests Makefile README.md LICENSE
	tar -czf generated/releases/ad594x-prefix-template.tar.gz -C generated/prefix-template include src tests Makefile README.md LICENSE materialize.py
