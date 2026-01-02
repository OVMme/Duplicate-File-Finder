#!/usr/bin/env python3
"""
duplicate_finder.py - Find and optionally export or delete duplicate files by content.
"""
import os
import sys
import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed

def hash_file_start(filepath, chunk_size):
    try:
        with open(filepath, 'rb') as f:
            data = f.read(chunk_size)
        hasher = hashlib.sha256()
        hasher.update(data)
        return hasher.digest()
    except Exception as e:
        print(f"Warning: Could not read file '{filepath}' for partial hash ({e}). Skipping.", file=sys.stderr)
        return None

def hash_file_full(filepath):
    try:
        hasher = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hasher.update(chunk)
        return hasher.digest()
    except Exception as e:
        print(f"Warning: Could not read file '{filepath}' for full hash ({e}). Skipping.", file=sys.stderr)
        return None

def find_duplicates(directories, chunk_size, num_threads):
    files_by_size = {}
    for directory in directories:
        for root, _, filenames in os.walk(directory):
            for filename in filenames:
                filepath = os.path.join(root, filename)
                try:
                    filepath = os.path.realpath(filepath)
                    file_size = os.path.getsize(filepath)
                except Exception:
                    continue
                files_by_size.setdefault(file_size, []).append(filepath)

    candidate_sizes = [size for size, files in files_by_size.items() if len(files) > 1]
    if not candidate_sizes:
        return []

    files_by_partial = {}
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_file = {}
        for size in candidate_sizes:
            for filepath in files_by_size[size]:
                future = executor.submit(hash_file_start, filepath, chunk_size)
                future_to_file[future] = (size, filepath)
        for future in as_completed(future_to_file):
            size, filepath = future_to_file[future]
            partial_hash = future.result()
            if partial_hash is None:
                continue
            files_by_partial.setdefault((size, partial_hash), []).append(filepath)

    candidate_partial_keys = [key for key, files in files_by_partial.items() if len(files) > 1]
    if not candidate_partial_keys:
        return []

    files_by_full = {}
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_file = {}
        for key in candidate_partial_keys:
            for filepath in files_by_partial[key]:
                future = executor.submit(hash_file_full, filepath)
                future_to_file[future] = filepath
        for future in as_completed(future_to_file):
            filepath = future_to_file[future]
            full_hash = future.result()
            if full_hash is None:
                continue
            files_by_full.setdefault(full_hash, []).append(filepath)

    return [files for files in files_by_full.values() if len(files) > 1]

def export_to_file(duplicate_groups, output_file):
    with open(output_file, 'w') as f:
        for i, group in enumerate(duplicate_groups, start=1):
            f.write(f"Group {i} (duplicates):\n")
            for filepath in group:
                f.write(f"  {filepath}\n")
            f.write("\n")

def delete_duplicates(duplicate_groups):
    for group in duplicate_groups:
        keep = group[0]
        for filepath in group[1:]:
            try:
                os.remove(filepath)
                print(f"Deleted: {filepath}")
            except Exception as e:
                print(f"Error deleting {filepath}: {e}", file=sys.stderr)

def main():
    parser = argparse.ArgumentParser(description="Find and optionally export/delete duplicate files.")
    parser.add_argument("directories", nargs="+", help="Directories to scan")
    parser.add_argument("-c", "--chunk-size", type=int, default=1024,
                        help="Bytes to read for partial hashing (default: 1024)")
    parser.add_argument("-t", "--threads", type=int, default=4,
                        help="Number of threads for hashing (default: 4)")
    parser.add_argument("-e", "--export", metavar="FILE", help="Export duplicate groups to text file")
    parser.add_argument("-d", "--delete", action="store_true", help="Delete duplicate files, keeping one per group")
    args = parser.parse_args()

    duplicates = find_duplicates(args.directories, args.chunk_size, args.threads)

    if not duplicates:
        print("No duplicates found.")
        return

    print("Duplicate files found:")
    for i, group in enumerate(duplicates, start=1):
        print(f"\nGroup {i}:")
        for filepath in group:
            print(f"  {filepath}")

    if args.export:
        export_to_file(duplicates, args.export)
        print(f"\nResults exported to {args.export}")

    if args.delete:
        delete_duplicates(duplicates)
        print("\nDuplicate files deleted (one per group retained).")

if __name__ == "__main__":
    main()
