import numpy as np
from PIL import Image
import cv2


def preprocess_teachable_image(image):
    """Preprocess image for Teachable Machine model"""
    # Resize to 224x224
    if isinstance(image, np.ndarray):
        image = cv2.resize(image, (224, 224))
    else:
        image = image.resize((224, 224))
        image = np.array(image)

    # Convert to RGB if needed
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    elif image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)

    # Normalize to [-1, 1] as expected by Teachable Machine
    image = np.asarray(image, dtype=np.float32)
    image = (image / 127.5) - 1

    # Add batch dimension
    image = np.expand_dims(image, axis=0)

    return image


def extract_leaf_features(image):
    """Extract features from leaf image for analysis"""
    if isinstance(image, Image.Image):
        image = np.array(image)

    # Convert to RGB if needed
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)

    # Extract color features
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

    # Mean color
    mean_rgb = np.mean(image, axis=(0, 1))
    mean_hsv = np.mean(hsv, axis=(0, 1))

    # Color variance
    var_rgb = np.var(image, axis=(0, 1))

    # Texture features
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    features = {
        'mean_rgb': mean_rgb.tolist(),
        'mean_hsv': mean_hsv.tolist(),
        'rgb_variance': var_rgb.tolist(),
        'brightness': float(np.mean(gray)),
        'contrast': float(np.std(gray))
    }

    return features