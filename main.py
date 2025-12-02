import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ================= CONFIGURATION =================
# 1. Paste your Gemini API Key here
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Please check your .env file.")

# 2. Model Name
# Defaults to gemini-2.0-flash if not specified in .env
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# 3. Folder names
INPUT_FOLDER = "input_pdfs"
OUTPUT_FOLDER = "output_txts"

# 3. The Prompt to send to Gemini

DEFAULT_PROMPT = """
Please look at this document. 
Extract the student's handwritten answers exactly as written. 
Also extract the checkmark ratings they selected in the rubric table.
Format the output clearly.
"""

PROMPT = os.getenv("GEMINI_PROMPT", DEFAULT_PROMPT)
# =================================================

def process_pdfs():
    # 1. Initialize the new Client (v2 SDK style)
    client = genai.Client(api_key=API_KEY)
    
    # Ensure directories exist
    if not os.path.exists(INPUT_FOLDER):
        os.makedirs(INPUT_FOLDER)
        print(f"Created folder '{INPUT_FOLDER}'. Please put your PDFs there and run again.")
        return

    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    # Get list of PDF files
    files = [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith('.pdf')]
    
    if not files:
        print(f"No PDF files found in '{INPUT_FOLDER}'.")
        return

    print(f"Found {len(files)} PDFs to process with the new Google Gen AI SDK...")

    for i, filename in enumerate(files):
        pdf_path = os.path.join(INPUT_FOLDER, filename)
        output_filename = filename.replace('.pdf', '.txt')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        print(f"[{i+1}/{len(files)}] Processing '{filename}'...")

        uploaded_file = None
        try:
            # 2. Upload the file using the Client
            # The new SDK uses client.files.upload
            with open(pdf_path, "rb") as f:
                uploaded_file = client.files.upload(
                    file=f,
                    config=types.UploadFileConfig(mime_type="application/pdf")
                )
            
            # Wait for file to be processed (important for large PDFs)
            while uploaded_file.state.name == "PROCESSING":
                print("   -> File processing...")
                time.sleep(2)
                uploaded_file = client.files.get(name=uploaded_file.name)

            if uploaded_file.state.name == "FAILED":
                raise Exception("File processing failed on Google's side.")

            # 3. Generate Content
            # Note: We pass the file resource directly in the contents
            response = client.models.generate_content(
                model=MODEL_NAME, 
                contents=[
                    types.Content(
                        parts=[
                            types.Part.from_uri(
                                file_uri=uploaded_file.uri,
                                mime_type=uploaded_file.mime_type
                            ),
                            types.Part.from_text(text=PROMPT)
                        ]
                    )
                ]
            )
            
            # 4. Save to file
            if response.text:
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(response.text)
                print(f"   -> Saved to '{output_filename}'")
            else:
                print(f"   -> Warning: No text generated for {filename}")
            
            # 5. Cleanup
            # Deleting the file using the client
            client.files.delete(name=uploaded_file.name)

        except Exception as e:
            print(f"   -> ERROR processing {filename}: {e}")

        # Sleep briefly to avoid rate limits
        time.sleep(2)

    print("\nDone! All files processed.")

if __name__ == "__main__":
    process_pdfs()