@echo off
python -m unittest discover -s tests -p "test_*.py"
if %errorlevel% neq 0 exit /b %errorlevel%

python src/assembler.py examples/spec_test.uvm build_spec.bin --test
del /f build_spec.bin

python src/assembler.py examples/task_vector.uvm build_task.bin
python src/interpreter.py build_task.bin dump_task.json 0 30
type dump_task.json
del /f build_task.bin dump_task.json
