# Brief: numworks-calculator

Toolkit to build and deploy games and native apps for NumWorks calculators (N0100, N0110, N0120): MicroPython games,
C apps, and the `numworks` CLI for probing, DFU flashing and deploying over USB.

## Map
```text
numworks-calculator/
├── numworks/                 CLI package: cli.py, deploy.py, dfu.py, device.py, probe.py, storage.py
├── games/                    MicroPython games (snake.py, floom.py) and their README
├── c_apps/                   native .nwa apps: sample_app/, maties/ (each with its own Makefile)
├── tools/test_allocs.py      AST check for allocations in a game loop
├── tools/minify.py           shrinks scripts to fit the storage buffer
├── tests/                    test_games.py, test_storage.py
├── docs/                     c-apps-sdk.md, dfu-protocol.md, memory-model.md, micropython-gotchas.md
├── FINDINGS.md               measured memory limits and DFU quirks
├── HARDWARE.md               models and USB modes
└── 50-numworks-calculator.rules  udev rule, installed by setup-udev.sh
```

## Check
`PYTHONPATH=. pytest`

## Do not edit
1. Nothing is generated. Facts in `FINDINGS.md` change only after a measurement on a real calculator.

## Rules
1. Game loops must not allocate; run `tools/test_allocs.py` on a changed game.
2. Probe read-only before any write; never leave a calculator half-flashed (skill `linux-usb-hardware-dev`).
