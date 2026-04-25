import os
import math
import base64
import argparse
from pathlib import Path

ZIP_PASSWORD = "P@ssw0rd"
TEMP_ZIP_NAME = "temp_transfer.zip"
CHUNK_SIZE_BYTES = 100 * 1024  # 100KB chunks
CHUNK_MARKER = "CLIPXFER"

def main():
    parser = argparse.ArgumentParser(description="Clipboard Transfer Sender")
    parser.add_argument("-f", "--file", required=True, help="File or directory to transfer")
    args = parser.parse_args()
    source_path = Path(args.file)

    if not source_path.exists():
        print(f"Error: Path '{source_path}' does not exist.")
        return

    # Create a SINGLE zip file (This fixes the 7-Zip reconstruction bug)
    print(f"Zipping '{source_path}'...")
    try:
        os.system(f"zip -P {ZIP_PASSWORD} -r ./{TEMP_ZIP_NAME} {source_path}")
    
    except Exception as e:
        print(f"Failed to create zip file: {e}")
        exit()

    # Read the full zip archive into memory
    with open(TEMP_ZIP_NAME, 'rb') as f:
        file_data = f.read()

    total_chunks = math.ceil(len(file_data) / CHUNK_SIZE_BYTES)

    # Slice and serve chunks
    for i in range(total_chunks):
        # Extract the byte slice for this chunk
        chunk_data = file_data[i * CHUNK_SIZE_BYTES : (i + 1) * CHUNK_SIZE_BYTES]
        b64_str = base64.b64encode(chunk_data).decode('utf-8')
        
        current_chunk_id = i + 1
        
        # Header Format: MARKER@CURRENT@TOTAL@BASE64
        header = f"{CHUNK_MARKER}@{current_chunk_id}@{total_chunks}@"
        output = f"{header}{b64_str}"

        os.system("clear")
        print("---------------------------")
        print(output)
        print(f"--- PART {current_chunk_id}/{total_chunks} ---")

        if current_chunk_id < total_chunks:
            input("\nTriple-click the text block above to copy, then press Enter for the next part...")
        else:
            print("\nFinal part displayed. Waiting for user to acknowledge...")
            input("Press Enter to clean up and exit...")
    
    # Clean up the temporary zip file
    if os.path.exists(TEMP_ZIP_NAME):
        os.remove(TEMP_ZIP_NAME)
    
    print("\nTransfer complete on sender side.")

if __name__ == "__main__":
    main()