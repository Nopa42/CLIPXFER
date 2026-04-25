import time
import base64
import pyperclip

TRANSFER_FILE_NAME = "received_transfer.zip"
MARKER = "CLIPXFER"

def main():
    last_clip_content = ""
    received_chunks = {}
    total_chunks = None

    print("Listening for clipboard data...")

    while True:
        time.sleep(0.1)
        clip_content = pyperclip.paste().strip()
        
        # Skip if clipboard is empty or hasn't changed
        if not clip_content or last_clip_content == clip_content:
            continue

        # Look for header
        if clip_content.startswith(f"{MARKER}@"):
            try:
                # Split the header into: Marker, Current, Total, Base64Data
                parts = clip_content.split("@", 3)
                if len(parts) != 4:
                    continue
                    
                _, current_chunk, expected_total, b64_data = parts
                current_chunk = int(current_chunk)
                expected_total = int(expected_total)
                
                # Set or verify the total chunks expected
                if total_chunks is None:
                    total_chunks = expected_total
                    print(f"Incoming transfer detected: {total_chunks} parts total.")
                
                elif total_chunks != expected_total:
                    print("Warning: Total chunks changed. Did you restart the sender?")
                    received_chunks = {} # Reset transfer
                    total_chunks = expected_total

                # Only process if we haven't seen this chunk yet
                if current_chunk not in received_chunks:
                    binary_part = base64.b64decode(b64_data)
                    received_chunks[current_chunk] = binary_part
                    print(f"Part received: {current_chunk}/{total_chunks}")
                    last_clip_content = clip_content

                # Check if transfer is complete
                if len(received_chunks) == total_chunks:
                    print("\nAll chunks received! Reconstructing file...")
                    break
                    
            except ValueError as e:
                print(f"Error parsing chunk header: {e}")
            except Exception as e:
                print(f"Error decoding chunk: {e}")

    if received_chunks and len(received_chunks) == total_chunks:
        try:
            with open(TRANSFER_FILE_NAME, 'wb') as file:
                
                # Iterate in order from 1 to Total, writing to file
                for i in range(1, total_chunks + 1):
                    file.write(received_chunks[i])
            print(f"Successfully reconstructed: {TRANSFER_FILE_NAME}")
       
        except Exception as e:
            print(f"Failed to save file: {e}")
    else:
        print("Transfer incomplete. Missing chunks.")

if __name__ == "__main__":
    main()