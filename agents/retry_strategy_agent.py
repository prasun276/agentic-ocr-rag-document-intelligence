from PIL import Image
import pytesseract
from ocr.confidence import ocr_with_confidence, confidence_decision
from ocr.preprocessed_ocr import preprocess_image, upscale_image
from utils.logger import logger

# One strategy per retry, tried in order
STRATEGIES = [
    ("adaptive_threshold", preprocess_image),
    ("upscale", upscale_image),
]

def retry_strategy_agent(state):
    """
    Re-run OCR on an enhanced copy of the image and score that result.
    """

    name, enhance = STRATEGIES[state["retry_count"]]
    image = Image.fromarray(enhance(state["input_path"]))
    result = ocr_with_confidence(image)
    decision = confidence_decision(result)

    logger.info(
        f"Retry {state['retry_count'] + 1} ({name}): "
        f"confidence={result['avg_confidence']}, decision={decision}"
    )

    return {
        # image_to_string keeps line breaks, which the chunker relies on
        "raw_text": pytesseract.image_to_string(image).strip(),
        "confidence": result["avg_confidence"],
        "decision": decision,
        "retry_count": state["retry_count"] + 1,
    }
