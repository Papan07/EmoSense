import pyttsx3
import threading
import queue
import time
import sys
import subprocess

class AssistantVoice:
    def __init__(self):
        self.speech_queue = queue.Queue()
        self.thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.thread.start()

    def _speech_worker(self):
        # Using pyttsx3 on macOS inside a background thread can sometimes crash due to NSSpeechSynthesizer 
        # requiring the main thread run loop. If you experience crashes, switch to the native `say` command.
        is_mac = sys.platform == 'darwin'
        
        if not is_mac:
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            
        while True:
            text = self.speech_queue.get()
            if text is None:
                break
                
            try:
                if is_mac:
                    # Native Mac TTS for stability in background threads (Default voice)
                    subprocess.run(['say', text])
                else:
                    engine.say(text)
                    engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
                
            self.speech_queue.task_done()

    def speak(self, text):
        """Adds text to the speech queue to be spoken in the background."""
        if text:
            # Clear previous queue items to prevent babbling too many queued responses
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                    self.speech_queue.task_done()
                except queue.Empty:
                    break
                    
            self.speech_queue.put(text)

# Global instance for easy importing
voice = AssistantVoice()

def speak(text):
    voice.speak(text)


if __name__ == "__main__":
    speak("Hello, I am your EmoSense AI assistant. How are you feeling today?")
    time.sleep(3)
