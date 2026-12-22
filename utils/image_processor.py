import cv2
import numpy as np
from sklearn.cluster import KMeans


def process_leaf_image(image):
    """Process image to extract leaf features"""

    # Convert to RGB if needed
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    elif image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)

    # Resize for processing
    processed = cv2.resize(image, (224, 224))

    # Extract leaf from background (simplified segmentation)
    hsv = cv2.cvtColor(processed, cv2.COLOR_RGB2HSV)

    # Define green color range for leaf detection
    lower_green = np.array([40, 40, 40])
    upper_green = np.array([80, 255, 255])

    # Create mask for leaf
    mask = cv2.inRange(hsv, lower_green, upper_green)

    # Apply morphological operations to clean mask
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    # Extract leaf region
    leaf_region = cv2.bitwise_and(processed, processed, mask=mask)

    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    features = {}

    if contours:
        # Get largest contour (main leaf)
        largest_contour = max(contours, key=cv2.contourArea)

        # Calculate shape features
        area = cv2.contourArea(largest_contour)
        perimeter = cv2.arcLength(largest_contour, True)

        # Get bounding rectangle
        x, y, w, h = cv2.boundingRect(largest_contour)
        aspect_ratio = w / h if h != 0 else 0

        # Get convex hull
        hull = cv2.convexHull(largest_contour)
        hull_area = cv2.contourArea(hull)
        solidity = area / hull_area if hull_area != 0 else 0

        # Equivalent diameter
        equi_diameter = np.sqrt(4 * area / np.pi)

        # Extract color features from leaf region
        leaf_pixels = processed[mask > 0]

        if len(leaf_pixels) > 0:
            # Mean color
            mean_color = np.mean(leaf_pixels, axis=0)

            # Color variance
            color_variance = np.var(leaf_pixels, axis=0)

            # Dominant colors using K-means
            if len(leaf_pixels) > 10:
                kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
                kmeans.fit(leaf_pixels)
                dominant_colors = kmeans.cluster_centers_
            else:
                dominant_colors = [mean_color]

            # Texture features (simplified)
            gray_leaf = cv2.cvtColor(leaf_region, cv2.COLOR_RGB2GRAY)
            gray_leaf = gray_leaf[mask > 0]

            if len(gray_leaf) > 0:
                texture_mean = np.mean(gray_leaf)
                texture_std = np.std(gray_leaf)
            else:
                texture_mean = 0
                texture_std = 0
        else:
            mean_color = [0, 0, 0]
            color_variance = [0, 0, 0]
            dominant_colors = [[0, 0, 0]]
            texture_mean = 0
            texture_std = 0

        features = {
            'size': area,
            'perimeter': perimeter,
            'shape_metrics': {
                'aspect_ratio': aspect_ratio,
                'solidity': solidity,
                'equi_diameter': equi_diameter
            },
            'color_mean': mean_color.tolist() if isinstance(mean_color, np.ndarray) else mean_color,
            'color_variance': color_variance.tolist() if isinstance(color_variance, np.ndarray) else color_variance,
            'dominant_colors': dominant_colors.tolist() if isinstance(dominant_colors, np.ndarray) else dominant_colors,
            'texture_mean': float(texture_mean),
            'texture_std': float(texture_std)
        }

    return processed, features


def extract_leaf_features(image):
    """Extract specific leaf features for disease detection"""
    processed, features = process_leaf_image(image)
    return features