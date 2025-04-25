import cv2
import pytesseract
import numpy as np


def preprocess_image(image):
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = np.ones((1, 1), np.uint8)
    binary = cv2.erode(binary, kernel, iterations=1)
    binary = cv2.dilate(binary, kernel, iterations=1)
    return binary


def extract_text_from_frame(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    # _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    text = pytesseract.image_to_string(binary)
    return text.strip()


def detect_text_in_image(image_path):
    image = cv2.imread(image_path)
    
    if image is None:
        print(f"Error: Could not read image {image_path}")
        return {"text": "", "confidence": 0, "blocks": []}
    
    # Preprocess the image
    processed_image = preprocess_image(image)
    
    # Extract text with detailed data
    text_data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT)
    
    # Extract text and calculate average confidence
    text_blocks = []
    confidences = []
    
    for i in range(len(text_data['text'])):
        if int(text_data['conf'][i]) > 0:  # Filter out low confidence text
            text = text_data['text'][i].strip()
            conf = float(text_data['conf'][i])
            
            if text:
                text_blocks.append({
                    'text': text,
                    'confidence': conf,
                    'left': text_data['left'][i],
                    'top': text_data['top'][i],
                    'width': text_data['width'][i],
                    'height': text_data['height'][i]
                })
                confidences.append(conf)
    full_text = pytesseract.image_to_string(processed_image)

    avg_confidence = np.mean(confidences) if confidences else 0
    
    result = {
        "text": full_text.strip(),
        "confidence": avg_confidence,
        "blocks": text_blocks,
        "has_text": len(full_text.strip()) > 0
    }
    
    return result