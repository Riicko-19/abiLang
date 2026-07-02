# AbiLang 🔥

> **The Gen-Z slang programming language.**  
> No cap, it's a whole vibe.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Version](https://img.shields.io/badge/AbiLang-v1.0-brightgreen.svg)]()

AbiLang is a custom interpreted programming language where **every keyword is Gen-Z slang**.  
It features a hand-written Lexer, recursive-descent Parser, and tree-walk Interpreter — all implemented in pure Python.

```
FLEX "Hello, World!"
```

---

## ✨ Features

| Feature | Keyword(s) | Description |
|---|---|---|
| **Variables** | `COOK` | Declare and assign variables |
| **Print** | `FLEX` | Output a value to the terminal |
| **Input** | `CHAT()` | Read a line from the user |
| **If / Else-if / Else** | `BET` / `HOLDUP` / `NAH` / `FRFR` | Conditional branching |
| **While loop** | `LOCKIN` / `GG` | Loop while a condition is true |
| **Functions** | `CHEF` / `SERVE` / `DONE` | Define and call functions |
| **Booleans** | `W` / `L` | True / False literals |
| **Arithmetic** | `+ - * /` | Standard math operations |
| **Comparisons** | `== != > < >= <=` | Relational operators |
| **Comments** | `SUS` | Single-line comments |
| **Error system** | `FAH` | All errors are prefixed with `FAH:` |

---

## 📁 Project Structure

```
abilang/              ← Core language package
  __init__.py         ← Version info
  errors.py           ← FahError — unified error type
  lexer.py            ← Tokeniser (source → Token list)
  ast_nodes.py        ← AST node dataclasses
  parser.py           ← Recursive-descent parser (tokens → AST)
  interpreter.py      ← Tree-walk interpreter (AST → output)

examples/             ← Example .abi programs
  hello.abi
  loops.abi
  conditionals.abi
  functions.abi
  factorial.abi
  chatbot.abi

tests/
  test_abilang.py     ← Full test suite (unittest + pytest)

main.py               ← CLI entry point (file runner + REPL)
setup.py              ← pip install / `abi` command registration
abi.spec              ← PyInstaller config for abi.exe
```

---

## 🚀 Installation

### Option 1 — Run directly with Python (no install)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/abilang.git
cd abilang

# Run a script
python main.py examples/hello.abi

# Start the REPL
python main.py
```

> **Requires Python 3.10 or newer.**

---

### Option 2 — Install as a command (`abi`)

```bash
pip install -e .

# Now you can run:
abi examples/hello.abi
abi --version
abi            # starts the REPL
```

---

### Option 3 — Standalone executable (`abi.exe`)

No Python required. See [Packaging](#-packaging-abiexe) below.

---

## 💻 Usage

### Run a script

```bash
python main.py examples/hello.abi
# or after pip install:
abi examples/hello.abi
```

### Interactive REPL

```bash
python main.py
# or:
abi
```

```
  ___   __    _   _
 / _ \ |  | |_| | |     AbiLang v1.0.0
|  _  || _ | _  | |__   The Gen-Z programming language.
|_| |_||___||_| |____|  Type 'exit' or Ctrl-C to quit.

>> COOK x = 10
>> FLEX x
10
>> COOK x = x * 2
>> FLEX x
20
>> exit
GG — peace out! 👋
```

> Variables declared in the REPL **persist across commands**.

### Version flag

```bash
abi --version
# AbiLang v1.0.0
```

---

## 📖 Syntax Guide

### Variables — `COOK`

```
COOK name = "AbiLang"
COOK score = 100
COOK isW = W
```

### Print — `FLEX`

```
FLEX "Hello, World!"
FLEX score
FLEX score * 2
```

### Input — `CHAT()`

```
COOK name = CHAT("What's your name? ")
FLEX name
```

### Conditionals — `BET / HOLDUP / NAH / FRFR`

```
BET score >= 90
    FLEX "Grade A — you ate!"
HOLDUP score >= 75
    FLEX "Grade B — solid"
NAH
    FLEX "Keep grinding"
FRFR
```

### Loops — `LOCKIN / GG`

```
COOK i = 1
LOCKIN i <= 10
    FLEX i
    COOK i = i + 1
GG
```

### Functions — `CHEF / SERVE / DONE`

```
CHEF greet(name)
    FLEX "Hello,"
    FLEX name
DONE

greet("World")
```

```
CHEF add(a, b)
    SERVE a + b
DONE

FLEX add(3, 4)
SUS → prints 7
```

### Booleans — `W` (true) / `L` (false)

```
COOK active = W
BET active == W
    FLEX "It's giving!"
FRFR
```

### Comments — `SUS`

```
SUS This entire line is a comment
COOK x = 5 SUS inline comment too
```

### Error System — `FAH`

All AbiLang errors are prefixed with `FAH:` so you always know it's a language error (not a raw Python traceback):

```
FAH: Undefined variable 'y'.
FAH: Expected ')' but got EOF on line 3.
FAH: Division by zero.
```

---

## 📂 Example Programs

### `hello.abi`
```
FLEX "Hello, World!"
FLEX "Welcome to AbiLang v1.0"
```

### `loops.abi`
```
COOK i = 1
LOCKIN i <= 5
    FLEX i
    COOK i = i + 1
GG
```
Output: `1 2 3 4 5`

### `conditionals.abi`
```
COOK score = 85

BET score >= 90
    FLEX "Grade: A"
HOLDUP score >= 75
    FLEX "Grade: B"
NAH
    FLEX "Grade: F"
FRFR
```
Output: `Grade: B`

### `factorial.abi`
```
CHEF factorial(n)
    BET n <= 1
        SERVE 1
    FRFR
    SERVE n * factorial(n - 1)
DONE

COOK i = 1
LOCKIN i <= 5
    FLEX factorial(i)
    COOK i = i + 1
GG
```
Output: `1 2 6 24 120`

### `chatbot.abi`
```
COOK name = CHAT("What's your name? ")
FLEX "Ayy,"
FLEX name
FLEX "nice to meet you, no cap!"
```

---

## 🧪 Running Tests

```bash
# Using pytest (recommended)
pip install pytest
python -m pytest tests/ -v

# Using unittest
python -m unittest tests/test_abilang.py -v
```

---

## 📦 Packaging `abi.exe`

Build a **single standalone executable** — no Python installation required on the target machine.

```bash
# Install PyInstaller
pip install pyinstaller

# Build using the provided spec file
pyinstaller abi.spec

# The executable will be at:
dist/abi.exe          # Windows
dist/abi              # Linux / macOS
```

**Usage after build:**

```bash
dist\abi.exe examples/hello.abi
dist\abi.exe --version
dist\abi.exe            # REPL
```

---

## 📋 v1.0 Release Checklist

- [x] Lexer — tokenises all keywords, operators, literals
- [x] Parser — recursive-descent, full grammar coverage
- [x] Interpreter — tree-walk, scope stack, function calls
- [x] FAH error system — clean, user-facing errors
- [x] CLI — `--version` flag, file validation, friendly errors
- [x] REPL — persistent state, banner, graceful exit
- [x] Example programs (6 files)
- [x] Full test suite (`pytest tests/ -v`)
- [x] README (this file)
- [x] MIT License
- [x] `.gitignore`
- [x] `setup.py` — `pip install -e .` → `abi` command
- [x] `abi.spec` — PyInstaller config for `abi.exe`

---

## 🏷️ GitHub Info

**Recommended repository name:** `abilang`

**Description:**
> AbiLang — A Gen-Z slang interpreted programming language built in Python. Features a hand-written lexer, parser, AST, and interpreter.

**Topics / Tags:**
`programming-language` · `interpreter` · `python` · `esoteric-language` · `gen-z` · `lexer` · `parser` · `ast` · `repl` · `abilang`

---

## 🤝 Contributing

This is a v1.0 release — the language feature set is intentionally frozen.  
Bug reports and documentation improvements are welcome via GitHub Issues.

---

## 📄 License

[MIT](LICENSE) © 2026 Abiji
