import random

def generate_response(emotion: str) -> str:
    """
    Generates a dynamic text response based on the detected emotion.
    
    Args:
        emotion (str): The detected emotion (happy, sad, angry, neutral, fear, surprise, sleepy).
        
    Returns:
        str: A randomly selected context-aware response string.
    """
    # Normalize the emotion input to lowercase
    emotion = emotion.strip().lower()
    
    responses = {
        "happy": [
            "You're in a great mood! Let's celebrate!",
            "It's so wonderful to see you smiling!",
            "Your good energy is contagious! What's making you so happy?"
        ],
        "sad": [
            "You seem a little down. Want me to play some relaxing music?",
            "I'm sorry you're feeling sad. Make sure to take breaks and take care of yourself.",
            "It looks like you're having a tough time. I'm here if you need a distraction."
        ],
        "angry": [
            "You seem stressed or upset. Maybe take a few deep breaths?",
            "Remember to step away from the keyboard if you need a moment. It helps!",
            "Frustration happens to the best of us. Let's take a quick timeout."
        ],
        "neutral": [
            "You seem very focused right now. Keep up the good work!",
            "Just another day! Let me know if you need any assistance.",
            "Staying calm and composed. I like the energy."
        ],
        "fear": [
            "You look a bit anxious. Remember that you are safe here.",
            "Take a deep breath. Everything is going to be alright.",
            "It's okay to feel nervous. Maybe grab a glass of water and stretch?"
        ],
        "surprise": [
            "Whoa! That must have been unexpected!",
            "Something definitely caught you off guard! Is everything okay?",
            "What a surprise! I wonder what just happened."
        ],
        "sleepy": [
            "You look tired. You should really grab a cup of coffee or take a nap!",
            "Your eyes seem heavy. A quick break might boost your energy levels.",
            "Drowsiness detected! Don't push yourself too hard; rest is important."
        ]
    }
    
    # Fallback if an unknown emotion is passed
    if emotion not in responses:
        return "I'm not quite sure how you're feeling right now, but I'm here to help!"
    
    # Return a randomly selected string from the matching list
    return random.choice(responses[emotion])

# Optional testing block
if __name__ == "__main__":
    emotions_to_test = ["happy", "sad", "sleepy", "unknown"]
    for e in emotions_to_test:
        print(f"[{e.upper()}]: {generate_response(e)}")
