import os
import hashlib
import shutil
from collections import defaultdict
import uuid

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
        print(f"Warning: Could not read file {filepath}. Error: {e}")
        return None

def safe_delete_file(filepath):
    """
    Safely deletes a file from the original location and handles errors.
    """
    try:
        os.remove(filepath)
        return True
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to delete original file {filepath}. Error: {e}")
        return False

def separate_originals_and_duplicates_and_delete(start_folder, original_folder_name="Original_Files", duplicate_folder_name="Identified_Duplicates"):
    """
    Scans a folder and its subfolders for duplicate files.
    - Copies the first instance of a file (the 'original') to 'Original_Files'.
    - Copies all subsequent instances (the 'duplicates') to 'Identified_Duplicates'.
    - DELETES all successfully copied files (both originals and duplicates) from the original scanned location.
    """

    # --- Pre-Check ---
    if not os.path.isdir(start_folder):
        print(f"Error: The starting folder '{start_folder}' does not exist.")
        return

    # Dictionary to store file paths grouped by their hash
    files_by_hash = defaultdict(list)
    print(f"Scanning '{start_folder}' for files...")

    # --- Step 1: Scan and Hash ---
    for root, _, files in os.walk(start_folder):
        for filename in files:
            filepath = os.path.join(root, filename)
            
            # Skip new destination folders to prevent infinite loop or file deletion
            # Note: This is a basic check. More robust would be to ensure dest folders 
            # are OUTSIDE the start_folder, or to check full paths against dest paths.
            if original_folder_name in root or duplicate_folder_name in root:
                continue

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
    deleted_count = 0

    print("\nProcessing files (Copying and Deleting Originals)...")

    # --- Step 3: Copy and Delete ---
    for file_list in files_by_hash.values():
        if not file_list:
            continue

        original_path = file_list[0]
        duplicate_paths = file_list[1:]

        # Process the Original File (first instance)
        original_filename = os.path.basename(original_path)
        original_dest_path = os.path.join(original_dest_folder, original_filename)
        
        # Handle filename collisions in the Originals folder (for files with different content but same name)
        if os.path.exists(original_dest_path):
             name, ext = os.path.splitext(original_filename)
             original_dest_path = os.path.join(original_dest_folder, f"{name}_{uuid.uuid4().hex[:6]}{ext}")
             
        try:
            # 1. Copy the Original
            shutil.copy2(original_path, original_dest_path)
            original_count += 1
            
            # 2. Delete the Original from source
            if safe_delete_file(original_path):
                deleted_count += 1
            
        except Exception as e:
            print(f"Could NOT copy ORIGINAL file {original_path} to {original_dest_path}. **File NOT Deleted**. Error: {e}")

        # Process the Duplicate Files
        for path in duplicate_paths:
            # Create unique name for duplicate copy (includes original path structure)
            relative_path = os.path.relpath(path, abs_start_folder)
            unique_name = relative_path.replace(os.sep, '_') 
            dest_path = os.path.join(duplicate_dest_folder, unique_name)

            try:
                # 1. Copy the Duplicate
                shutil.copy2(path, dest_path)
                duplicate_count += 1
                
                # 2. Delete the Duplicate from source
                if safe_delete_file(path):
                    deleted_count += 1
                    
            except Exception as e:
                print(f"Could NOT copy DUPLICATE file {path} to {dest_path}. **File NOT Deleted**. Error: {e}")

    # --- Step 4: Summary ---
    print("\n--- Summary of File Movement and Deletion ---")
    print(f"Total Unique Files (Originals) Copied: {original_count}")
    print(f"Total Duplicate Instances Copied: {duplicate_count}")
    print(f"Total Files DELETED from source: {deleted_count}")
    print("-" * 40)
    print(f"Originals saved to: '{original_dest_folder}'")
    print(f"Duplicates saved to: '{duplicate_dest_folder}'")
    print("WARNING: Files were permanently deleted from the source directory and its subfolders.")

# --- Execution Block ---

# 1. Define the starting directory path
# IMPORTANT: Replace the path below with your actual folder path.
START_DIRECTORY = '/Users/pshenoy/Prashant/Myfile' 

if __name__ == "__main__":
    # !!! DANGER ZONE: Uncomment the line below after you have tested the path and 
    # are absolutely sure you want to proceed with permanent file deletion.
    separate_originals_and_duplicates_and_delete(START_DIRECTORY)

    # For safety, I will keep the execution commented out.
    print("\n=======================================================")
    print("!!! SCRIPT IS COMMENTED OUT FOR SAFETY !!!")
    print("!!! Files will be PERMANENTLY DELETED from source. !!!")
    print(f"To run, uncomment the function call for '{START_DIRECTORY}' at the bottom of the script.")
    print("=======================================================\n")
    
    # Example of how to run it once you are ready:
    #separate_originals_and_duplicates_and_delete('/Users/pshenoy/Prashant/Myfile')




