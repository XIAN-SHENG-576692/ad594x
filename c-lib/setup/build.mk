# Standalone build for a concrete source tree.
AR ?= ar
BUILD ?= build
CFLAGS ?= -O2
C99_FLAGS ?= -std=c99 -Wall -Wextra -Werror -Wconversion -pedantic
LDLIBS += -lm

SOURCES := $(wildcard src/*.c)
HEADERS := $(wildcard include/*.h)
OBJECTS := $(patsubst src/%.c,$(BUILD)/%.o,$(SOURCES))
TEST_SOURCES := $(wildcard tests/*test_numeric.c tests/*test_override.c)
TESTS := $(patsubst tests/%.c,$(BUILD)/%,$(TEST_SOURCES))
ARCHIVE := $(BUILD)/libad594x.a

.PHONY: all test standalone-headers
all: $(ARCHIVE)

$(BUILD):
	mkdir -p "$@"

$(BUILD)/%.o: src/%.c $(HEADERS) | $(BUILD)
	$(CC) $(CPPFLAGS) -Iinclude $(CFLAGS) $(C99_FLAGS) -c "$<" -o "$@"

$(ARCHIVE): $(OBJECTS)
	$(AR) rcs "$@" $^

$(BUILD)/%: tests/%.c $(ARCHIVE) $(wildcard tests/*.h) | $(BUILD)
	$(CC) $(CPPFLAGS) -Iinclude -Itests $(CFLAGS) $(C99_FLAGS) $(LDFLAGS) "$<" $(ARCHIVE) $(LDLIBS) -o "$@"

standalone-headers:
	@set -e; for header in $(HEADERS); do \
	    name=$${header#include/}; \
	    printf '#include "%s"\n#include "%s"\n' "$$name" "$$name" | \
	        $(CC) $(CPPFLAGS) -Iinclude $(CFLAGS) $(C99_FLAGS) -fsyntax-only -x c -; \
	done

test: $(TESTS) standalone-headers
	@test -n "$(TESTS)"
	@set -e; for test in $(TESTS); do "$$test"; done
