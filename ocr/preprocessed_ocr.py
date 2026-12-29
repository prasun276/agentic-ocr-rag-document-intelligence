import cv2
import pytesseract
from PIL import Image
from config.settings import TESSERACT_PATH

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def preprocess_image(image_path: str):
    img = cv2.imread(image_path)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Increase contrast (Adaptive Threshold)
    processed = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10
    )

    return processed

def upscale_image(image_path: str):
    """Grayscale and 2x upscale, which helps with small or low-resolution text."""
    gray = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    return cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

def extract_text_with_preprocessing(image_path: str):
    processed = preprocess_image(image_path)

    # Save temp file (debugging)
    temp_path = "temp_processed.png"
    cv2.imwrite(temp_path, processed)

    image = Image.open(temp_path)
    text = pytesseract.image_to_string(image, lang="eng")

    return text.strip()


