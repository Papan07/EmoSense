import speech_recognition as sr
import threading

class SpeechCommandListener:
    def __init__(self, command_callback=None):
        self.command_callback = command_callback
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.stop_listening_fn = None
        
        try:
            self.microphone = sr.Microphone()
        except Exception as e:
            print(f"WARNING: Mic init failed (is PyAudio installed?). Voice commands disabled. {e}")

    def _listen_callback(self, recognizer, audio):
        try:
            # We use recognize_google for out-of-the-box functionality without needing local models
            command = recognizer.recognize_google(audio).lower()
            print(f"\n[Voice Command Detected]: '{command}'")
            
            if self.command_callback:
                self.command_callback(command)
                
        except sr.UnknownValueError:
            # Speech was unintelligible
            pass
        except sr.RequestError as e:
            print(f"Could not request results from Speech Recognition service; {e}")
            
    def start_listening(self):
        if not self.microphone:
            return
            
        print("Calibrating microphone for ambient noise... Please wait.")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
        print("Microphone listening in background for commands...")
        # listen_in_background spawns a thread to continuously listen
        self.stop_listening_fn = self.recognizer.listen_in_background(self.microphone, self._listen_callback)
        
    def stop_listening(self):
        if self.stop_listening_fn:
            self.stop_listening_fn(wait_for_stop=False)
            print("Stopped listening to microphone.")

if __name__ == "__main__":
    import time
    def handle_command(cmd):
        print(f"Action triggered for: {cmd}")
        
    listener = SpeechCommandListener(handle_command)
    listener.start_listening()
    
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        listener.stop_listening()
