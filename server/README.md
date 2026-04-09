# Real-Time Emotion Detection system

A Python-based Real-Time Face Emotion Detection system built for EmoSense.

This system leverages OpenCV for real-time video capture and lightweight face tracking (using Haar cascades), coupled with DeepFace for sophisticated facial expression analysis.

## Features
- Real-time continuous analysis of emotions: Happy, Sad, Angry, Neutral, Fear, Surprise.
- A custom "Sleepy" derivation logic that detects prolonged periods of neutral/sad emotions.
- Bounding box rendering surrounding detected faces.
- Accurate confidence scores per emotion.
- Emotion smoothing (prevents label flickering by employing a rolling memory window).
- Low latency - DeepFace processing is handled asynchronously over a defined process interval, maintaining high Frame Rates (FPS) for the local video feed.

## Prerequisites
- Python 3.8+
- Webcam

## Installation

We highly recommend using a virtual environment.

1. Navigate to this directory in your terminal:
   ```bash
   cd /Users/papannamasudra/Desktop/PROJECTS/EmoSense/server
   ```

2. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the emotion detector script:
```bash
python emotion_detector.py
```

- Allow the script to access your webcam if prompted.
- DeepFace will automatically download the necessary weighting models (e.g., `facial_expression_model_weights.h5`) the first time it is run. This might take a short while depending on your internet connection.
- Press `q` or `ESC` continuously to exit the running script (ensure the video window is focused).
