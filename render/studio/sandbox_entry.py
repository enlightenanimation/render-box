import importlib, sys
sys.exit(importlib.import_module("studio.cli").main(sys.argv[1:]))
