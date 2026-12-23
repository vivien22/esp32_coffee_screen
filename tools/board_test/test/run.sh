#!/bin/sh
# Host test of the safety rules (needs g++): ./test/run.sh
set -e
cd "$(dirname "$0")"
mkdir -p build
g++ -std=c++11 -Wall -Wextra -Werror -I../src test_safety.cpp ../src/safety_core.cpp -o build/test_safety
./build/test_safety
