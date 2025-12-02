# Exam Handwriting Extractor

This tool uses Google's Gemini models (e.g., `gemini-3-pro-preview`) to extract handwritten answers and rubric ratings from exam PDF files.

## Prerequisites

- Python 3.8+
- A Google Cloud Project with the Gemini API enabled
- An API Key for Gemini

## Installation

1.  Clone this repository (if applicable) or download the source code.
2.  Install the required Python packages:

    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  Create a `.env` file in the root directory of the project. You can use the provided `.env.example` as a template:

    ```bash
    cp .env.example .env
    ```

2.  Open the `.env` file and add your Gemini API key:

    ```env
    GEMINI_API_KEY=your_actual_api_key_here
    ```

3.  (Optional) Specify the Gemini model to use. If not set, it defaults to `gemini-2.0-flash`. To use Gemini 3:

    ```env
    GEMINI_MODEL=gemini-3-pro-preview
    ```

4.  (Optional) Customize the extraction prompt.

    ```env
    GEMINI_PROMPT="Your custom prompt here"
    ```

## Usage

1.  Place your PDF files in the `input_pdfs` folder. If the folder doesn't exist, run the script once to create it.
2.  Run the main script:

    ```bash
    python main.py
    ```

3.  The script will upload each PDF to Gemini, process it, and save the extracted text to the `output_txts` folder.

## Output

The extracted text files will be named identically to the input PDFs but with a `.txt` extension.
