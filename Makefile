CXX ?= g++
FLAGS = -std=c++17 -O2 -Wall -Wextra -Wpedantic
SOURCES = src/main.cpp src/planner.cpp src/verifier.cpp src/runtime.cpp src/benchmark.cpp src/robust.cpp
.PHONY: all qnx test clean
all: build/moirai
build/moirai: $(SOURCES) src/model.hpp
	mkdir -p build
	$(CXX) $(FLAGS) $(SOURCES) -o $@ -pthread
# Override QNX_VARIANT after checking q++ -V for your installed compiler.
QNX_VARIANT ?= gcc_ntox86_64
QNX_CXX ?= q++
qnx:
	mkdir -p build/qnx
	$(QNX_CXX) -V$(QNX_VARIANT) $(FLAGS) $(SOURCES) -o build/qnx/moirai -pthread
test: all
	python3 -m unittest discover -s tests -v
clean:
	rm -rf build
