import os
import hashlib
import shutil
from collections import defaultdict

def hash_file(filepath, blocksize=65536):
    """
    Calculates the MD5 hash of a file in chunks for memory efficiency.
    """
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as afile:
            buf = afile.read(blocksize)
            while len(buf) > 0:
                hasher.update(buf)
                buf = afile.read(blocksize)
        return hasher.hexdigest()
    except IOError as e:
        # Handle cases where file is inaccessible (e.g., permissions, symlink errors)
        print(f"Warning: Could not read file {filepath}. Error: {e}")
        return None

def get_path_encoded_filename(source_path, base_folder):
    """Creates a safe filename from the relative path."""
    relative_path = os.path.relpath(source_path, base_folder)
    # Replace path separators (like / or \) with an underscore (_)
    # Example: 'project/docs/file.txt' -> 'project_docs_file.txt'
    return relative_path.replace(os.sep, '_')

def separate_originals_and_duplicates_conditional(start_folder, original_folder_name="Original_Files", duplicate_folder_name="Identified_Duplicates"):
    """
    Scans a folder and its subfolders for duplicate files.
    - Copies the first instance (the 'original') to 'Original_Files' ONLY IF a duplicate exists.
    - Copies all subsequent instances (the 'duplicates') to 'Identified_Duplicates'.
    - Files that have no duplicates are left in the source structure.
    - All copied files are renamed to include their relative source path.
    """

    if not os.path.isdir(start_folder):
        print(f"Error: The starting folder '{start_folder}' does not exist.")
        return

    files_by_hash = defaultdict(list)
    print(f"Scanning '{start_folder}' for files...")

    # --- Step 1: Scan and Hash ---
    for root, _, files in os.walk(start_folder):
        for filename in files:
            filepath = os.path.join(root, filename)

            if not os.path.isfile(filepath):
                continue

            file_hash = hash_file(filepath)

            if file_hash:
                files_by_hash[file_hash].append(filepath)

    # --- Step 2: Setup Destination Folders ---
    abs_start_folder = os.path.abspath(start_folder)
    original_dest_folder = os.path.join(abs_start_folder, original_folder_name)
    duplicate_dest_folder = os.path.join(abs_start_folder, duplicate_folder_name)
    
    os.makedirs(original_dest_folder, exist_ok=True)
    os.makedirs(duplicate_dest_folder, exist_ok=True)

    original_count = 0
    duplicate_count = 0
    unique_files_left_behind = 0

    print("\nSeparating and copying files...")

    # --- Step 3: Copy Files with Conditional Check ---
    for file_list in files_by_hash.values():
        
        # Files that are truly unique (only one instance) are skipped for copying
        if len(file_list) <= 1:
            unique_files_left_behind += 1
            continue

        # If we reach here, a duplicate WAS found (len > 1)
        original_path = file_list[0]
        duplicate_paths = file_list[1:]

        # --- Copy the Original File (first instance) ---
        original_unique_name = get_path_encoded_filename(original_path, abs_start_folder)
        original_dest_path = os.path.join(original_dest_folder, original_unique_name)
            
        try:
            shutil.copy2(original_path, original_dest_path)
            original_count += 1
        except Exception as e:
            print(f"Could not copy ORIGINAL file {original_path}. Error: {e}")
            
        # --- Copy the Duplicate Files ---
        for path in duplicate_paths:
            
            unique_name = get_path_encoded_filename(path, abs_start_folder)
            dest_path = os.path.join(duplicate_dest_folder, unique_name)

            try:
                shutil.copy2(path, dest_path)
                duplicate_count += 1
            except Exception as e:
                print(f"Could not copy DUPLICATE file {path}. Error: {e}")

    print("\n--- Summary ---")
    print(f"Total Unique Files (Originals from duplicated sets) copied: {original_count}")
    print(f"Total Duplicate Instances copied: {duplicate_count}")
    print(f"Files with NO duplicates found (left in place): {unique_files_left_behind}")
    print("-" * 40)
    print(f"Originals are in: '{original_dest_folder}' (Files named by source path)")
    print(f"Duplicates are in: '{duplicate_dest_folder}' (Files named by source path)")

# --- Execution Block ---

# 1. Define the starting directory path
# IMPORTANT: Replace the path below with your actual folder path.
START_DIRECTORY = '/Users/pshenoy/Prashant/Personal' 

if __name__ == "__main__":
    separate_originals_and_duplicates_conditional(START_DIRECTORY)








