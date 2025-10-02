import os
from dotenv import load_dotenv
from utils import load_config
from elevenlabs import ElevenLabs

load_dotenv()

def generate_audio_elevenlabs(text, output_file, voice_id=None):
    """Generate audio using ElevenLabs TTS with timestamps"""
    
    # Get API key from environment
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ElevenLabs API key not found in environment variables")
        return False
    
    # Use provided voice_id or default
    if not voice_id:
        voice_id = os.getenv("ELEVENLABS_VOICE_ID", "SAz9YHcvj6GT2YYXdXww")
    
    try:
        # Initialize ElevenLabs client
        client = ElevenLabs(api_key=api_key)
        
        print(f"🎤 Generating audio with ElevenLabs (Voice ID: {voice_id})...")
        print(f"📝 Text: {text[:100]}{'...' if len(text) > 100 else ''}")
        
        # Generate audio with timestamps
        response = client.text_to_speech.convert_with_timestamps(
            voice_id=voice_id,
            text=text,
        )
        
        # Save the audio content using the correct attribute
        with open(output_file, "wb") as audio_file:
            if hasattr(response, 'audio_base_64'):
                print("✅ Using audio_base_64 attribute")
                import base64
                audio_data = base64.b64decode(response.audio_base_64)
                audio_file.write(audio_data)
            else:
                print("❌ No audio_base_64 attribute found")
                return False
        
        print(f"✅ ElevenLabs audio saved to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ ElevenLabs audio generation failed: {str(e)}")
        return False

def generate_audio_openai(client, text, output_file, voice_name):
    """Generate audio using OpenAI TTS (fallback)"""
    config = load_config()
    speech_rate = config['tts']['speech_rate']

    try:
        print(f"🎤 Generating audio with OpenAI TTS (Voice: {voice_name})...")
        
        result = client.audio.speech.create(
            model="tts-1",
            voice=voice_name,
            input=text,
            speed=speech_rate,
            response_format="mp3"
        )

        # Save the audio content to the output file
        with open(output_file, "wb") as audio_file:
            audio_file.write(result.content)

        print(f"✅ OpenAI audio saved to: {output_file}")
        return True

    except Exception as e:
        print(f"❌ OpenAI audio generation failed: {str(e)}")
        return False

def generate_audio(client, text, output_file, voice_name):
    """
    Main audio generation function with ElevenLabs as primary and OpenAI as fallback
    """
    
    # First try ElevenLabs
    if generate_audio_elevenlabs(text, output_file):
        return True
    
    # Fallback to OpenAI if ElevenLabs fails
    print("🔄 Falling back to OpenAI TTS...")
    return generate_audio_openai(client, text, output_file, voice_name)
