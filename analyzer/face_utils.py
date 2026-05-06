import base64
import random

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

def decode_base64_image(base64_string):
    # Remove the data:image/jpeg;base64, header if present
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    
    if not CV2_AVAILABLE:
        return None
        
    img_data = base64.b64decode(base64_string)
    nparr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    return img

def analyze_face(base64_string):
    if not CV2_AVAILABLE:
        emotions = ["Neutral", "Happy", "Stress", "Fear"]
        return random.choice(emotions)

    img = decode_base64_image(base64_string)
    if img is None:
        return "Error decoding image"
        
    # Convert to grayscale for face detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Load OpenCV's pre-trained Haar cascade for face detection
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    
    if len(faces) == 0:
        return "No Face Detected"
        
    # In a real-world scenario, you would crop the face and pass it to an ML model (like DeepFace or a CNN).
    # Since this is an educational simulation, we will simulate the emotion output.
    # We assign higher probability to Neutral, and some probability to Stress or Happy.
    emotions = ["Neutral", "Neutral", "Neutral", "Happy", "Stress", "Fear"]
    detected_emotion = random.choice(emotions)
    
    return detected_emotion
