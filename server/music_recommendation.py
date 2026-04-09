import webbrowser
import threading

class MusicPlayer:
    def __init__(self):
        # Mapping emotions to a representative YouTube music search or playlist URL
        self.emotion_to_music = {
            "happy": "https://www.youtube.com/results?search_query=upbeat+happy+energetic+pop+music",
            "sad": "https://www.youtube.com/results?search_query=relaxing+lofi+chill+beats",
            "angry": "https://www.youtube.com/results?search_query=calm+peaceful+healing+ambient+music",
            "neutral": "https://www.youtube.com/results?search_query=focus+instrumental+background+music",
            "fear": "https://www.youtube.com/results?search_query=soothing+safe+soft+piano+music",
            "surprise": "https://www.youtube.com/results?search_query=exciting+electronic+dance+music",
            "sleepy": "https://www.youtube.com/results?search_query=soft+ambient+sleep+music"
        }
        
    def play_music_for_emotion(self, emotion: str):
        """
        Opens a web browser with a music search tailored to the emotion.
        We run this in a thread so it doesn't freeze the main loop while opening the browser.
        """
        emotion = emotion.strip().lower()
        url = self.emotion_to_music.get(emotion, self.emotion_to_music["neutral"])
        
        print(f"\n[Music Recommendation] Playing music for {emotion.capitalize()} mood...")
        
        # Open in background thread
        threading.Thread(target=self._open_url, args=(url,), daemon=True).start()
        
    def play_specific_song(self, song_name: str):
        """
        Uses pywhatkit to automatically search and play a specific song on YouTube.
        """
        print(f"\n[Music Player] Attempting to play '{song_name}' on YouTube...")
        try:
            import pywhatkit
            # Playonyt automatically opens and plays the first result
            threading.Thread(target=pywhatkit.playonyt, args=(song_name,), daemon=True).start()
        except ImportError:
            print("[Warning] pywhatkit not found. Falling back to simple browser search.")
            search_url = f"https://www.youtube.com/results?search_query={song_name.replace(' ', '+')}"
            threading.Thread(target=self._open_url, args=(search_url,), daemon=True).start()
        except Exception as e:
            print(f"Failed to play specific song: {e}")

    def _open_url(self, url):
        try:
            webbrowser.open(url)
        except Exception as e:
            print(f"Failed to open browser: {e}")

if __name__ == "__main__":
    player = MusicPlayer()
    player.play_music_for_emotion("sad")
