SOURCES := $(sort $(wildcard en/*.md))
NAME := build/anarchoagorism
META := --metadata title="Anarcho-Agorism" --metadata author="Urza" --metadata lang=en-US
# --file-scope keeps footnote numbers from colliding between chapters
FLAGS := $(META) --file-scope --toc --toc-depth=2

.PHONY: all epub pdf web check clean

# Without inputs, pandoc would sit waiting on stdin.
ifneq ($(filter all epub pdf web,$(or $(MAKECMDGOALS),all)),)
ifeq ($(SOURCES),)
$(error No en/*.md files to build yet)
endif
endif

all: epub pdf web

epub: $(NAME).epub
pdf: $(NAME).pdf

$(NAME).epub: $(SOURCES) | build
	pandoc $(FLAGS) --split-level=1 -o $@ $(SOURCES)

$(NAME).pdf: $(SOURCES) | build
	pandoc $(FLAGS) --pdf-engine=typst -o $@ $(SOURCES)

web: $(SOURCES) | build
	rm -rf build/web
	pandoc $(FLAGS) --standalone -t chunkedhtml --split-level=1 -o build/web $(SOURCES)

check:
	python3 scripts/check.py

build:
	mkdir -p build

clean:
	rm -rf build
