## Team Members

- Smit Vaghani (@Smitt1803)
- Vidhi Gadge (@vidhigadge)

# 📝 Video Text Extractor

A Streamlit-based application that allows users to upload a video file, extract frames at fixed time intervals, perform Optical Character Recognition (OCR) on those frames using Tesseract, and display or download the extracted text.

---

## Features

- Upload `.mp4`, `.avi`, `.mov`, or `.mkv` video files.
- Extracts frames every X seconds (customizable via UI slider).
- Uses **Tesseract OCR** to detect and extract text from frames.
- Displays a preview of extracted frames in a gallery format.
- Lists all detected texts in a table.
- Allows CSV download of all extracted text results.
- Highlights frames containing text using expandable sections.

---

## Project Structure

All logic is currently implemented in a **single Streamlit script**:

- `app.py` (or any other name you give): Contains
  - Streamlit UI
  - Frame extraction
  - Image preprocessing
  - Text recognition using `pytesseract`
  - Results display and download

---

## Dependencies

Install the required libraries before running the app:

- with poetry

```bash
poetry install
```

- with venv

```bash

python -m venv venv

./venv/script/activate

pip install streamlit opencv-python pytesseract pandas numpy pillow

```

## ⚙ Additional Requirements

- Tesseract OCR must be installed on your system.
  - Windows users: You may need to set the path explicitly:

```bash
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

- Linux/macOS: Make sure tesseract is accessible in PATH.

---

## How to Run

- with poetry

```bash
cd app

poetry run python main.py

poetry run streamlit run app.py

```

- with venv

```bash
cd app

python main.py

streamlit run app.py
```

- Then open the link provided in the terminal in your browser (usually http://localhost:8501).

---

## ⚙ Usage

1. Upload a video file via the file uploader.

2. Set how frequently frames should be extracted (in seconds).

3. Click "Process Video" to start frame extraction and OCR.

4. View extracted frames and detected text in the UI.

5. Download the results as a .csv file if needed.

---

## Screenshots

![App Screenshot][def]

![App Screenshot][def2]

![App Screenshot][def3]

![App Screenshot][def4]

![App Screenshot][def5]

[def]: ./captures/ocr1.png
[def2]: ./captures/ocr2.png
[def3]: ./captures/ocr3.png
[def4]: ./captures/ocr4.png
[def5]: ./captures/ocr5.png
