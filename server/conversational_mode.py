import os
import sys
import speech_recognition as sr
import google.generativeai as genai
from dotenv import load_dotenv

from assistant_voice import speak
from music_recommendation import MusicPlayer

# Load environment variables from .env file
load_dotenv()

# ==========================================
# IMPORTANT: PASTE YOUR GEMINI API KEY IN .env
# Get it free from: https://aistudio.google.com/app/apikey
# ==========================================

def run_conversational_assistant():
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    if not GEMINI_API_KEY:
        print("\n" + "="*50)
        print("ERROR: You must define GEMINI_API_KEY in your .env file!")
        print("1. Go to: https://aistudio.google.com/app/apikey")
        print("2. Create a free API key")
        print("3. Paste it inside `server/.env` like so: GEMINI_API_KEY=your_key_here")
        print("="*50 + "\n")
        sys.exit(1)

    genai.configure(api_key=GEMINI_API_KEY)
    
    # Use gemini-flash-latest for fast conversational responses
    model = genai.GenerativeModel('gemini-flash-latest',
        system_instruction="You are Emo, an empathetic, supportive, and friendly AI assistant. Keep your responses conversational, concise, and helpful. You are acting as a voice assistant so avoid using formatting like markdown or long structured lists. Talk as if you are human.")
    
    chat = model.start_chat(history=[])
    
    music_player = MusicPlayer()
    recognizer = sr.Recognizer()
    try:
        microphone = sr.Microphone()
    except Exception:
        print("Microphone not found.")
        sys.exit(1)

    print("\n" + "="*50)
    print("EMOSENSE CONVERSATIONAL MODE ACTIVATED")
    print("Speak naturally. Say 'Goodbye' or 'Exit' to stop.")
    print("="*50)
    
    speak("Hello! I am your AI companion, Emo. I am here to listen. How are you feeling right now?")
    
    with microphone as source:
        print("Calibrating microphone...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        
    while True:
        try:
            print("\n[Listening...]")
            with microphone as source:
                # wait for speech up to 10s, record phrase up to 15s
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
                
            print("Processing voice...")
            user_text = recognizer.recognize_google(audio).lower()
            print(f"You: {user_text}")
            
            # Intercept exit triggers
            if user_text in ["stop chatting", "exit", "quit", "goodbye", "goodnight", "bye"]:
                speak("Goodbye! Take care of yourself. I will be here when you need me.")
                break
                
            # Intercept Music Commands natively 
            if "play " in user_text or user_text.startswith("play"):
                parts = user_text.split("play ", 1)
                song_name = parts[1].strip() if len(parts) > 1 else user_text.replace("play", "").strip()
                if song_name in ["", "music", "a song", "song", "some music", "play music"]:
                    speak("Playing some neutral background music for you.")
                    music_player.play_music_for_emotion("neutral")
                else:
                    speak(f"Attempting to search and play {song_name} on YouTube.")
                    music_player.play_specific_song(song_name)
                continue
                
            # Let Gemini act as the brain for conversation
            response = chat.send_message(user_text)
            ai_reply = response.text.replace("*", "") # Strip markdown for clean speech
            print(f"Emo: {ai_reply}")
            speak(ai_reply)
            
        except sr.WaitTimeoutError:
            pass # No speech detected, wait and retry silently
        except sr.UnknownValueError:
            print("[Didn't catch that...]")
        except KeyboardInterrupt:
            speak("Goodbye!")
            break
        except Exception as e:
            print(f"[Error]: {e}")

if __name__ == "__main__":
    run_conversational_assistant()
