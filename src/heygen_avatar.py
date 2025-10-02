import os
import time
import requests
import random
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

class HeyGenAvatarProcessor:
    def __init__(self):
        """
        Initialize the HeyGen Avatar Processor
        """
        self.api_key = os.getenv("HEYGEN_API_KEY")
        self.base_url = "https://api.heygen.com"
        self.avatar_folder = "avatar"
        self.processing_delay = 5.0  # Delay between requests to prevent rate limiting
        
        if not self.api_key:
            print("❌ HEYGEN_API_KEY not found in environment variables")
            print("💡 Please add your HeyGen API key to the .env file")
            return
        
        print(f"✅ HeyGen API initialized with key: {self.api_key[:8]}...")
        
        # Check if avatar folder exists for fallback
        if not os.path.exists(self.avatar_folder):
            print(f"📁 Creating avatar folder '{self.avatar_folder}' for fallback videos...")
            os.makedirs(self.avatar_folder, exist_ok=True)
    
    def get_available_avatars(self) -> List[Dict[str, Any]]:
        """
        Get list of available avatars from HeyGen API
        
        Returns:
            List of avatar data
        """
        if not self.api_key:
            return []
        
        try:
            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key
            }
            
            response = requests.get(f"{self.base_url}/v2/avatars", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                avatars = data.get('data', {}).get('avatars', [])
                print(f"✅ Found {len(avatars)} available HeyGen avatars")
                
                # Show first few avatars for reference
                for i, avatar in enumerate(avatars[:5]):
                    avatar_id = avatar.get('avatar_id', 'Unknown')
                    name = avatar.get('name', 'Unnamed')
                    print(f"   {i+1}. {name} (ID: {avatar_id})")
                
                if len(avatars) > 5:
                    print(f"   ... and {len(avatars) - 5} more avatars")
                
                return avatars
            else:
                print(f"❌ Failed to fetch avatars: {response.status_code}")
                print(f"Response: {response.text}")
                return []
                
        except Exception as e:
            print(f"❌ Error fetching avatars: {e}")
            return []
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """
        Get list of available voices from HeyGen API
        
        Returns:
            List of voice data
        """
        if not self.api_key:
            return []
        
        try:
            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key
            }
            
            response = requests.get(f"{self.base_url}/v2/voices", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                voices = data.get('data', {}).get('voices', [])
                print(f"✅ Found {len(voices)} available HeyGen voices")
                
                # Show first few voices for reference
                for i, voice in enumerate(voices[:5]):
                    voice_id = voice.get('voice_id', 'Unknown')
                    name = voice.get('name', 'Unnamed')
                    language = voice.get('language', 'Unknown')
                    print(f"   {i+1}. {name} ({language}) - ID: {voice_id}")
                
                if len(voices) > 5:
                    print(f"   ... and {len(voices) - 5} more voices")
                
                return voices
            else:
                print(f"❌ Failed to fetch voices: {response.status_code}")
                print(f"Response: {response.text}")
                return []
                
        except Exception as e:
            print(f"❌ Error fetching voices: {e}")
            return []
    
    def create_avatar_video(self, text: str, avatar_id: str = None, voice_id: str = None, 
                          output_path: str = None, title: str = None) -> Optional[str]:
        """
        Create an avatar video using HeyGen API
        
        Args:
            text: Text for the avatar to speak
            avatar_id: ID of the avatar to use (if None, uses default)
            voice_id: ID of the voice to use (if None, uses default)
            output_path: Path where the video will be saved
            title: Title for the video
            
        Returns:
            Video ID if successful, None otherwise
        """
        if not self.api_key:
            print("❌ HeyGen API key not available")
            return None
        
        if not text or not text.strip():
            print("❌ No text provided for avatar video")
            return None
        
        # Use default avatar and voice if not specified
        if not avatar_id:
            # Default avatar ID - using one from the available list
            avatar_id = "Abigail_expressive_2024112501"  # Available avatar from our test
        
        if not voice_id:
            # Default voice ID - using one from the available list
            voice_id = "73c0b6a2e29d4d38aca41454bf58c955"  # Cerise - Cheerful (English)
        
        try:
            headers = {
                "accept": "application/json",
                "content-type": "application/json",
                "x-api-key": self.api_key
            }
            
            # Prepare the request payload
            payload = {
                "caption": False,  # We'll handle subtitles separately
                "dimension": {
                    "width": 720,   # 9:16 aspect ratio
                    "height": 1280
                },
                "video_inputs": [
                    {
                        "character": {
                            "type": "avatar",
                            "avatar_id": avatar_id,
                            "scale": 1.0,
                            "avatar_style": "normal",
                            "offset": {"x": 0.0, "y": 0.0}
                        },
                        "voice": {
                            "type": "text",
                            "voice_id": voice_id,
                            "input_text": text,
                            "speed": 1.0,
                            "pitch": 0
                        },
                        "background": {
                            "type": "color",
                            "value": "#f6f6fc"  # Light background
                        }
                    }
                ]
            }
            
            if title:
                payload["title"] = title
            
            print(f"🎬 Creating HeyGen avatar video...")
            print(f"   Text: '{text[:100]}{'...' if len(text) > 100 else ''}'")
            print(f"   Avatar ID: {avatar_id}")
            print(f"   Voice ID: {voice_id}")
            
            response = requests.post(f"{self.base_url}/v2/video/generate", 
                                   json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                video_id = data.get('data', {}).get('video_id')
                
                if video_id:
                    print(f"✅ Avatar video creation started - Video ID: {video_id}")
                    return video_id
                else:
                    print(f"❌ No video ID returned: {data}")
                    return None
            else:
                print(f"❌ Failed to create avatar video: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating avatar video: {e}")
            return None
    
    def check_video_status(self, video_id: str) -> Dict[str, Any]:
        """
        Check the status of a video generation
        
        Args:
            video_id: ID of the video to check
            
        Returns:
            Status information dictionary
        """
        if not self.api_key or not video_id:
            return {}
        
        try:
            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key
            }
            
            # Try the correct endpoint format based on HeyGen docs
            response = requests.get(f"{self.base_url}/v1/video_status.get", 
                                  headers=headers, 
                                  params={"video_id": video_id})
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Failed to check video status: {response.status_code}")
                return {}
                
        except Exception as e:
            print(f"❌ Error checking video status: {e}")
            return {}
    
    def wait_for_video_completion(self, video_id: str, max_wait_time: int = 300) -> Optional[str]:
        """
        Wait for video generation to complete and return download URL
        
        Args:
            video_id: ID of the video to wait for
            max_wait_time: Maximum time to wait in seconds (default: 5 minutes)
            
        Returns:
            Download URL if successful, None otherwise
        """
        if not video_id:
            return None
        
        print(f"⏳ Waiting for video generation to complete...")
        print(f"   Video ID: {video_id}")
        print(f"   Max wait time: {max_wait_time} seconds")
        
        start_time = time.time()
        check_interval = 10  # Check every 10 seconds
        
        while time.time() - start_time < max_wait_time:
            status_data = self.check_video_status(video_id)
            
            if not status_data:
                print("❌ Failed to get video status")
                return None
            
            status = status_data.get('data', {}).get('status', 'unknown')
            
            if status == 'completed':
                video_url = status_data.get('data', {}).get('video_url')
                if video_url:
                    print(f"✅ Video generation completed!")
                    print(f"   Download URL: {video_url}")
                    return video_url
                else:
                    print("❌ Video completed but no download URL found")
                    return None
            elif status == 'failed':
                error = status_data.get('data', {}).get('error', 'Unknown error')
                print(f"❌ Video generation failed: {error}")
                return None
            elif status in ['pending', 'processing']:
                elapsed = int(time.time() - start_time)
                print(f"⏳ Status: {status} (elapsed: {elapsed}s)")
                time.sleep(check_interval)
            else:
                print(f"⚠️ Unknown status: {status}")
                time.sleep(check_interval)
        
        print(f"⏰ Video generation timed out after {max_wait_time} seconds")
        return None
    
    def download_video(self, video_url: str, output_path: str) -> bool:
        """
        Download the generated video from HeyGen
        
        Args:
            video_url: URL of the video to download
            output_path: Local path to save the video
            
        Returns:
            True if successful, False otherwise
        """
        if not video_url or not output_path:
            return False
        
        try:
            print(f"📥 Downloading video...")
            print(f"   From: {video_url}")
            print(f"   To: {output_path}")
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            response = requests.get(video_url, stream=True)
            
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size = os.path.getsize(output_path)
                print(f"✅ Video downloaded successfully!")
                print(f"   Size: {file_size:,} bytes")
                return True
            else:
                print(f"❌ Failed to download video: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error downloading video: {e}")
            return False
    
    def process_avatar_scene(self, text: str, output_path: str, scene_number: int = None,
                           avatar_id: str = None, voice_id: str = None) -> bool:
        """
        Complete process to create an avatar video scene
        
        Args:
            text: Text for the avatar to speak
            output_path: Path where the video will be saved
            scene_number: Scene number for reference
            avatar_id: ID of the avatar to use
            voice_id: ID of the voice to use
            
        Returns:
            True if successful, False otherwise
        """
        if not text or not text.strip():
            print("❌ No text provided for avatar scene")
            return False
        
        scene_ref = f"Scene {scene_number}" if scene_number else "Avatar scene"
        title = f"Avatar Scene {scene_number}" if scene_number else "Avatar Video"
        
        print(f"\n🎭 Processing {scene_ref} with HeyGen...")
        print(f"   Text length: {len(text)} characters")
        
        # Step 1: Create video
        video_id = self.create_avatar_video(text, avatar_id, voice_id, output_path, title)
        
        if not video_id:
            print(f"❌ Failed to create avatar video for {scene_ref}")
            return False
        
        # Step 2: Wait for completion
        video_url = self.wait_for_video_completion(video_id)
        
        if not video_url:
            print(f"❌ Failed to generate avatar video for {scene_ref}")
            return False
        
        # Step 3: Download video
        if self.download_video(video_url, output_path):
            print(f"✅ {scene_ref} avatar video created successfully!")
            return True
        else:
            print(f"❌ Failed to download avatar video for {scene_ref}")
            return False
    
    def select_random_scenes(self, storyboard_project: Dict[str, Any], num_scenes: int = None) -> List[Dict[str, Any]]:
        """
        Select scenes from the storyboard for avatar processing
        
        Args:
            storyboard_project: The complete storyboard project
            num_scenes: Number of scenes to select (if None, selects all scenes)
            
        Returns:
            List of selected scene data
        """
        scenes = storyboard_project.get('storyboards', [])
        
        # If num_scenes is None, use all scenes for HeyGen
        if num_scenes is None:
            print(f"🎭 Using ALL {len(scenes)} scenes for HeyGen avatar videos")
            return scenes
        
        if len(scenes) < num_scenes:
            print(f"⚠️ Only {len(scenes)} scenes available, selecting all")
            return scenes
        
        # Randomly select scenes
        selected_scenes = random.sample(scenes, num_scenes)
        
        print(f"🎲 Randomly selected {len(selected_scenes)} scenes for HeyGen avatar:")
        for i, scene in enumerate(selected_scenes, 1):
            scene_num = scene.get('scene_number', 'Unknown')
            subtitles = scene.get('subtitles', '')
            print(f"   Scene {i}: #{scene_num} - '{subtitles[:50]}...'")
        
        return selected_scenes
    
    def process_selected_scenes(self, storyboard_project: Dict[str, Any], story_dir: str, 
                              avatar_id: str = None, voice_id: str = None, num_scenes: int = None) -> Dict[str, Any]:
        """
        Process scenes with HeyGen avatar videos
        
        Args:
            storyboard_project: The complete storyboard project
            story_dir: Directory containing the project files
            avatar_id: ID of the avatar to use
            voice_id: ID of the voice to use
            num_scenes: Number of scenes to process (None = all scenes)
            
        Returns:
            Updated storyboard project with HeyGen avatar videos
        """
        if not self.api_key:
            print("⚠️ HeyGen API key not available, skipping avatar processing")
            return storyboard_project
        
        # Select scenes (all scenes if num_scenes is None)
        selected_scenes = self.select_random_scenes(storyboard_project, num_scenes=num_scenes)
        
        if not selected_scenes:
            print("⚠️ No scenes available for avatar processing")
            return storyboard_project
        
        print(f"\n🎭 Processing {len(selected_scenes)} scenes with HeyGen avatars...")
        print(f"⏱️ Rate limit: {self.processing_delay}s between requests")
        
        # Process each selected scene
        processed_count = 0
        for i, scene in enumerate(selected_scenes):
            scene_number = scene.get('scene_number', f'unknown_{i}')
            subtitles = scene.get('subtitles', '')
            
            print(f"\n🎬 Processing scene {i+1}/{len(selected_scenes)}: #{scene_number}")
            
            if not subtitles or not subtitles.strip():
                print(f"⚠️ No subtitles found for scene {scene_number}")
                continue
            
            # Create output path for avatar video
            avatar_output = os.path.join(story_dir, f"heygen_avatar_scene_{scene_number}.mp4")
            
            # Process avatar scene
            if self.process_avatar_scene(subtitles, avatar_output, scene_number, avatar_id, voice_id):
                # Update the scene to use the avatar video
                scene['original_video'] = scene.get('video')  # Backup original
                scene['video'] = avatar_output
                scene['is_avatar'] = True
                scene['is_heygen'] = True
                scene['use_avatar_video'] = True
                processed_count += 1
                print(f"✅ Scene {scene_number} now uses HeyGen avatar video")
            else:
                print(f"❌ Failed to process HeyGen avatar for scene {scene_number}")
                print("🔄 Scene will continue using original stock footage")
            
            # Rate limiting
            if i < len(selected_scenes) - 1:  # Don't wait after the last scene
                print(f"⏱️ Waiting {self.processing_delay}s before next scene...")
                time.sleep(self.processing_delay)
        
        print(f"\n📊 HeyGen avatar processing summary:")
        print(f"   Selected scenes: {len(selected_scenes)}")
        print(f"   Successfully processed: {processed_count}")
        print(f"   Failed scenes: {len(selected_scenes) - processed_count}")
        print(f"   Rate limiting: {self.processing_delay}s between requests")
        
        if processed_count > 0:
            print(f"🎉 Successfully integrated {processed_count} HeyGen avatar scenes!")
        else:
            print("ℹ️ No scenes were processed with HeyGen - videos will use stock footage only")
        
        return storyboard_project


def add_heygen_avatar_to_project(storyboard_project: Dict[str, Any], story_dir: str, 
                                avatar_id: str = None, voice_id: str = None) -> Dict[str, Any]:
    """
    Main function to add HeyGen avatar videos to a video project
    
    Args:
        storyboard_project: The complete storyboard project
        story_dir: Directory containing the project files
        avatar_id: ID of the avatar to use (optional)
        voice_id: ID of the voice to use (optional)
        
    Returns:
        Updated storyboard project with HeyGen avatar videos
    """
    
    print("\n🎭 Adding HeyGen Avatar Videos to Project")
    print("=" * 50)
    
    processor = HeyGenAvatarProcessor()
    return processor.process_selected_scenes(storyboard_project, story_dir, avatar_id, voice_id)
