import cv2
import threading
import time
from collections import deque
import numpy as np
from deepface import DeepFace
from response_module import generate_response

# Import our new modules
from assistant_voice import speak
from speech_recognition_module import SpeechCommandListener
from music_recommendation import MusicPlayer

# Configuration
SMOOTHING_WINDOW = 5 # Number of frames for emotion smoothing
SLEEPY_THRESHOLD = 30 # Number of consecutive neutral/sad frames to be marked as Sleepy
PROCESS_INTERVAL = 3  # Run DeepFace every N frames to save CPU and maintain FPS

def most_frequent(lst):
    return max(set(lst), key=lst.count) if lst else "Neutral"

def get_light_color(emotion):
    """Maps an emotion to a BGR color for OpenCV window simulation."""
    emotion = emotion.lower()
    colors = {
        "sad": (255, 200, 150),       # Soft Blue
        "happy": (0, 255, 255),       # Bright Yellow
        "neutral": (180, 210, 255),   # Warm Orange/Peach
        "sleepy": (50, 50, 100),      # Dim Warm Light / Dark Blue
        "angry": (100, 100, 255),     # Red / Calm Blue depending on design. Let's use Red for angry.
        "fear": (200, 150, 200),      # Purplish 
        "surprise": (255, 255, 0)     # Cyan
    }
    return colors.get(emotion, (255, 255, 255)) # Default white

class EmotionDetector:
    def __init__(self):
        # Try multiple camera indices (0 is default, 1 is often external/continuity camera)
        self.cap = None
        for i in [0, 1]:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    self.cap = cap
                    break
            cap.release()
            
        if self.cap is None:
            raise Exception("ERROR: OpenCV could not grab frames. Please fully restart Antigravity (Cmd+Q) to apply camera permissions!")

        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        self.current_emotion = "Starting..."
        self.current_confidence = 0.0
        self.emotion_history = deque(maxlen=SMOOTHING_WINDOW)
        self.recent_dominant_emotions = deque(maxlen=SLEEPY_THRESHOLD) # Track for Sleepy state
        
        # Companion response state
        self.last_spoken_emotion = "Starting..."
        self.current_response = ""
        self.ai_muted = False
        
        self.is_analyzing = False
        self.frame_count = 0
        self.start_time = time.time()
        
        # Initialize our AI features
        self.music_player = MusicPlayer()
        self.speech_listener = SpeechCommandListener(command_callback=self.handle_voice_command)
        
        # Light Simulation state
        self.light_window_name = "Smart Light Simulator"
        cv2.namedWindow(self.light_window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.light_window_name, 400, 400)
        
    def handle_voice_command(self, command):
        """Callback for when a voice command is recognized."""
        if "play " in command or command.startswith("play"):
            # extract everything after the first 'play '
            parts = command.split("play ", 1)
            song_name = parts[1].strip() if len(parts) > 1 else command.replace("play", "").strip()
            
            # Mute the AI while music is playing
            self.ai_muted = True
            
            # If the command is generic, fallback to emotion based
            if song_name in ["", "music", "a song", "song", "some music", "play music"]:
                mood = self.current_emotion if self.current_emotion != "Starting..." else "neutral"
                speak(f"Sure, playing music for your {mood} mood. I will stay silent now.")
                self.music_player.play_music_for_emotion(mood)
            else:
                speak(f"Attempting to search and play {song_name} on YouTube. I will stay silent now.")
                self.music_player.play_specific_song(song_name)
        elif "change light" in command or "lights" in command:
            speak("I am currently simulating lights based on your mood automatically!")
        elif "stop" in command:
            speak("If you wish to stop the music, please close the browser tab. I cannot close it automatically.")
        elif "hello emo" in command or "unmute" in command or "resume" in command or "talk to me" in command:
            self.ai_muted = False
            speak("Hello! I am back and listening to your emotions.")
        
    def analyze_emotion(self, face_img):
        """ Runs DeepFace analysis in a background thread """
        try:
            self.is_analyzing = True
            # Analyze requires RGB, OpenCV uses BGR
            rgb_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
            result = DeepFace.analyze(rgb_img, actions=['emotion'], enforce_detection=False, silent=True)
            
            if isinstance(result, list):
                result = result[0]
            
            emotion = result['dominant_emotion'].capitalize()
            confidence = result['emotion'][result['dominant_emotion'].lower()]
            
            self.emotion_history.append(emotion)
            smoothed_emotion = most_frequent(list(self.emotion_history))
            
            self.recent_dominant_emotions.append(smoothed_emotion)
            
            # Sleepy Logic: if the history is mostly neutral/sad
            sleepy_trigger = all(e in ["Neutral", "Sad"] for e in list(self.recent_dominant_emotions))
            if len(self.recent_dominant_emotions) == SLEEPY_THRESHOLD and sleepy_trigger:
                self.current_emotion = "Sleepy"
            else:
                self.current_emotion = smoothed_emotion
                
            self.current_confidence = confidence
            
            # Generate new quote and speak if emotion stabilized to a new state
            if self.current_emotion != self.last_spoken_emotion and self.current_emotion != "Starting...":
                self.last_spoken_emotion = self.current_emotion
                self.current_response = generate_response(self.current_emotion)
                
                # Speak the response only if not muted!
                if not self.ai_muted:
                    speak(self.current_response)
                
        except Exception as e:
            pass
        finally:
            self.is_analyzing = False

    def get_light_panel(self):
        """Generate the image for the smart light simulator window"""
        color = get_light_color(self.current_emotion)
        
        # Create a solid color image block
        light_img = np.zeros((400, 400, 3), dtype=np.uint8)
        light_img[:] = color
        
        # Put some text on it to make it look like a smart light panel
        cv2.putText(light_img, "SMART LIGHT", (120, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,0), 2)
        cv2.putText(light_img, f"Current Mood: {self.current_emotion}", (80, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,0), 2)
        
        return light_img

    def run(self):
        print("Starting EmoSense Video Capture. Press 'q' or ESC to exit.")
        print("Initializing microphone listener...")
        self.speech_listener.start_listening()
        
        # Welcome message
        speak("Emo sense is starting. I am ready to detect your emotion and assist you.")
        
        prev_frame_time = 0

        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to grab frame")
                break
                
            frame = cv2.flip(frame, 1) # Mirror effect
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                margin_y = int(h * 0.1)
                margin_x = int(w * 0.1)
                y1 = max(0, y - margin_y)
                y2 = min(frame.shape[0], y + h + margin_y)
                x1 = max(0, x - margin_x)
                x2 = min(frame.shape[1], x + w + margin_x)
                
                face_crop = frame[y1:y2, x1:x2]
                
                if not self.is_analyzing and self.frame_count % PROCESS_INTERVAL == 0 and face_crop.size > 0:
                    threading.Thread(target=self.analyze_emotion, args=(face_crop.copy(),), daemon=True).start()
                
                if self.current_emotion == "Sleepy":
                    color = (0, 0, 255)
                elif self.current_emotion in ["Happy", "Surprise"]:
                    color = (0, 255, 0)
                elif self.current_emotion in ["Sad", "Angry", "Fear"]:
                    color = (0, 165, 255)
                else:
                    color = (255, 255, 255)

                label = f"{self.current_emotion} ({self.current_confidence:.1f}%)"
                cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2, cv2.LINE_AA)
            
            if len(faces) == 0:
                self.emotion_history.clear()
            
            new_frame_time = time.time()
            fps = 1 / (new_frame_time - prev_frame_time) if (new_frame_time - prev_frame_time) > 0 else 0
            prev_frame_time = new_frame_time
            
            cv2.putText(frame, f"FPS: {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(frame, "Say 'Play Music' to play a song", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

            if self.current_response:
                (text_w, text_h), _ = cv2.getTextSize(self.current_response, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                y_pos = frame.shape[0] - 20
                cv2.rectangle(frame, (10, y_pos - text_h - 10), (10 + text_w + 10, y_pos + 10), (0, 0, 0), -1)
                cv2.putText(frame, self.current_response, (15, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

            # Update Simulation Panel
            light_panel = self.get_light_panel()
            cv2.imshow(self.light_window_name, light_panel)

            # Update main Panel
            cv2.imshow('EmoSense - Real-Time Emotion Detection', frame)
            self.frame_count += 1
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:
                break

        # Stop listening before exit
        self.speech_listener.stop_listening()
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    detector = EmotionDetector()
    detector.run()
