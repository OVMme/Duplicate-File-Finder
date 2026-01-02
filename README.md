# Duplicate File Finder

Duplicate File Finder is a command-line Python tool that scans one or more directories recursively and identifies duplicate files based on their contents. It uses a multistep hashing strategy to efficiently detect exact duplicates and supports optional exporting of results to a text file or deletion of redundant files.

---

## Features

* 📁 Scans directories recursively for duplicate files
* ⚡ Uses SHA-256 hashing (with optional partial chunking) to detect exact content matches
* 🧠 Groups files by size, then by partial hash, then full hash to minimize I/O
* 🧵 Multithreaded hashing for fast performance on large datasets
* 📄 Optionally export results to a text file
* 🗑️ Optionally delete all but one file in each duplicate group

---

## Installation

Make sure you have Python 3.6 or later installed. Clone or download the repository, then run:

```bash
chmod +x duplicate_finder.py
```

---

## Usage

```bash
python duplicate_finder.py [OPTIONS] <directories>
```

### Positional Arguments

* `<directories>`: One or more paths to directories you want to scan for duplicates.

### Options

* `-c, --chunk-size <int>`: Bytes to read for partial hashing (default: 1024)
* `-t, --threads <int>`: Number of threads to use for hashing (default: 4)
* `-e, --export <file>`: Export the duplicate groups to a text file
* `-d, --delete`: Delete all but one file in each group of duplicates

### Examples

Scan a folder and display duplicate groups:

```bash
python duplicate_finder.py ~/Downloads
```

Scan and export results to a text file:

```bash
python duplicate_finder.py ~/Photos -e duplicates.txt
```

Scan and remove duplicates (keeping one copy per group):

```bash
python duplicate_finder.py ~/Music -d
```

---

## How It Works

1. **Group by File Size**: Files with unique sizes are ignored (they can't be duplicates).
2. **Partial Hashing**: For remaining files, the first N bytes (default 1024) are hashed.
3. **Full Hashing**: Files with the same size and partial hash are fully hashed (SHA-256).
4. **Duplicate Detection**: Files with identical full hashes are reported as duplicates.

This layered approach avoids unnecessary file reads, making the process fast and efficient.

---

## Safety

* Files that cannot be accessed (e.g., due to permission issues) are skipped with warnings.
* Deletion only occurs when the `--delete` flag is explicitly passed.


---

## License

MIT License