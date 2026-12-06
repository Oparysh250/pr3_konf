#!/usr/bin/env bash
set -e

echo "Running unit tests..."
python3 -m unittest discover -s tests -p "test_*.py"

echo "Running specification test..."
python3 src/assembler.py examples/spec_test.uvm build_spec.bin --test
rm -f build_spec.bin

echo "Running main variant task (vector length 7 != 9)..."
python3 src/assembler.py examples/task_vector.uvm build_task.bin
python3 src/interpreter.py build_task.bin dump_task.json 0 30
cat dump_task.json
rm -f build_task.bin dump_task.json
