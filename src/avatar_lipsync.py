import os
import random
import shutil
from typing import List, Dict, Any, Optional
from gradio_client import Client, handle_file
import time

class AvatarLipSyncProcessor:
    def __init__(self, gradio_url: str = "http://127.0.0.1:7860/"):
        """
        Initialize the Avatar Lip Sync Processor
        
        Args:
            gradio_url: URL of the Gradio lip-sync API
        """
        self.gradio_url = gradio_url
        self.avatar_folder = "avatar"
        self.client = None
        self.processing_delay = 2.0  # Delay between requests to prevent overloading
        
        # Check if avatar folder exists
        if not os.path.exists(self.avatar_folder):
            print(f"⚠️ Avatar folder '{self.avatar_folder}' not found. Creating it...")
            os.makedirs(self.avatar_folder, exist_ok=True)
            print(f"📁 Please add your avatar videos to the '{self.avatar_folder}' folder")
        
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the Gradio client"""
        try:
            self.client = Client(self.gradio_url)
            print(f"✅ Gradio lip-sync client connected to {self.gradio_url}")
        except Exception as e:
            print(f"❌ Failed to connect to Gradio API at {self.gradio_url}: {e}")
            print("💡 Make sure your lip-sync Gradio app is running")
            print("💡 Ensure your Gradio app is launched with show_error=True for better debugging")
            self.client = None
    
    def get_avatar_videos(self) -> List[str]:
        """
        Get list of available avatar videos from the avatar folder
        
        Returns:
            List of avatar video file paths
        """
        if not os.path.exists(self.avatar_folder):
            return []
        
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
        avatar_videos = []
        
        for file in os.listdir(self.avatar_folder):
            if any(file.lower().endswith(ext) for ext in video_extensions):
                avatar_videos.append(os.path.join(self.avatar_folder, file))
        
        return avatar_videos
    
    def select_random_scenes(self, storyboard_project: Dict[str, Any], num_scenes: int = 2) -> List[Dict[str, Any]]:
        """
        Select random scenes from the storyboard for lip-sync processing
        
        Args:
            storyboard_project: The complete storyboard project
            num_scenes: Number of scenes to select (default: 2)
            
        Returns:
            List of selected scene data
        """
        scenes = storyboard_project.get('storyboards', [])
        
        if len(scenes) < num_scenes:
            print(f"⚠️ Only {len(scenes)} scenes available, selecting all")
            return scenes
        
        # Randomly select scenes
        selected_scenes = random.sample(scenes, num_scenes)
        
        print(f"🎲 Randomly selected {len(selected_scenes)} scenes for lip-sync:")
        for i, scene in enumerate(selected_scenes, 1):
            scene_num = scene.get('scene_number', 'Unknown')
            subtitles = scene.get('subtitles', '')
            print(f"   Scene {i}: #{scene_num} - '{subtitles[:50]}...'")
        
        return selected_scenes
    
    def _validate_audio_file(self, audio_path: str) -> bool:
        """
        Validate that the audio file is real and not just dummy content
        
        Args:
            audio_path: Path to the audio file
            
        Returns:
            True if valid audio file, False otherwise
        """
        if not os.path.exists(audio_path):
            return False
        
        # Check file size (dummy files are usually very small)
        file_size = os.path.getsize(audio_path)
        if file_size < 1000:  # Less than 1KB is likely dummy
            print(f"⚠️ Audio file appears to be dummy/test content: {audio_path} ({file_size} bytes)")
            return False
        
        # Check file extension
        if not audio_path.lower().endswith(('.mp3', '.wav', '.m4a', '.aac', '.ogg')):
            print(f"⚠️ Unsupported audio format: {audio_path}")
            return False
        
        return True
    
    def process_lipsync(self, audio_path: str, avatar_video_path: str, output_path: str) -> bool:
        """
        Process lip-sync using Gradio API with rate limiting and error handling
        
        Args:
            audio_path: Path to the audio file
            avatar_video_path: Path to the avatar video
            output_path: Path where the lip-synced video will be saved
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            print("❌ Gradio client not available")
            return False
        
        if not os.path.exists(audio_path):
            print(f"❌ Audio file not found: {audio_path}")
            return False
        
        if not os.path.exists(avatar_video_path):
            print(f"❌ Avatar video not found: {avatar_video_path}")
            return False
        
        # Validate audio file quality
        if not self._validate_audio_file(audio_path):
            print(f"❌ Invalid or dummy audio file: {audio_path}")
            return False
        
        try:
            print(f"🎭 Processing lip-sync...")
            print(f"   Audio: {os.path.basename(audio_path)} ({os.path.getsize(audio_path):,} bytes)")
            print(f"   Avatar: {os.path.basename(avatar_video_path)} ({os.path.getsize(avatar_video_path):,} bytes)")
            print(f"   Output: {os.path.basename(output_path)}")
            print(f"⏱️ Processing with {self.processing_delay}s rate limit...")
            
            # Convert Windows paths to absolute paths for Gradio
            audio_path_abs = os.path.abspath(audio_path)
            avatar_path_abs = os.path.abspath(avatar_video_path)
            output_path_abs = os.path.abspath(output_path)
            
            print(f"🔧 Using absolute paths:")
            print(f"   Audio: {audio_path_abs}")
            print(f"   Avatar: {avatar_path_abs}")
            
            # Rate limiting to prevent overloading
            time.sleep(self.processing_delay)
            
            # Call Gradio API with absolute paths
            result = self.client.predict(
                audio_path=handle_file(audio_path_abs),
                video_path={"video": handle_file(avatar_path_abs)},
                bbox_shift=0,
                extra_margin=10,
                parsing_mode="jaw",
                left_cheek_width=90,
                right_cheek_width=90,
                api_name="/inference"
            )
            
            print(f"🤖 Gradio API response type: {type(result)}")
            print(f"📄 Response content: {result}")
            
            # Handle the result - Gradio returns a tuple with dict containing video path
            video_path = None
            
            if result and isinstance(result, tuple) and len(result) > 0:
                # Handle tuple response (most common)
                first_element = result[0]
                if isinstance(first_element, dict) and 'video' in first_element:
                    video_path = first_element['video']
                    print(f"🎬 Extracted video path from tuple: {video_path}")
                elif isinstance(first_element, str):
                    video_path = first_element
                    print(f"🎬 Using first element as video path: {video_path}")
            elif result and isinstance(result, dict) and 'video' in result:
                # Handle direct dict response
                video_path = result['video']
                print(f"🎬 Extracted video path from dict: {video_path}")
            elif result and isinstance(result, str):
                # Handle direct string response
                video_path = result
                print(f"🎬 Using direct string as video path: {video_path}")
            
            # Copy the generated video to our output location
            if video_path and os.path.exists(video_path):
                shutil.copy2(video_path, output_path_abs)
                output_size = os.path.getsize(output_path_abs)
                print(f"✅ Lip-sync completed successfully!")
                print(f"📹 Output: {output_path_abs}")
                print(f"📊 Size: {output_size:,} bytes")
                return True
            elif video_path:
                print(f"❌ Generated video not found at: {video_path}")
                print(f"🔍 Checking if file exists: {os.path.exists(video_path)}")
                return False
            else:
                print(f"⚠️ Could not extract video path from response")
                print(f"📄 Response type: {type(result)}")
                print(f"📄 Response content: {result}")
                return False
                
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Lip-sync processing failed: {error_msg}")
            
            # Provide specific guidance based on error type
            if "show_error=True" in error_msg:
                print("💡 Your Gradio app needs to be launched with show_error=True for detailed error messages")
                print("💡 Example: demo.launch(show_error=True)")
            elif "timeout" in error_msg.lower():
                print("💡 Request timed out - your lip-sync model might be taking too long")
                print(f"💡 Consider increasing processing delay (current: {self.processing_delay}s)")
            elif "connection" in error_msg.lower():
                print("💡 Connection lost to Gradio API - check if the app is still running")
            elif "winerror 123" in error_msg.lower():
                print("💡 Windows file path issue - check file paths and permissions")
                print(f"💡 Audio path: {audio_path}")
                print(f"💡 Avatar path: {avatar_video_path}")
            else:
                print("💡 This might be due to:")
                print("   - Invalid audio format (needs real MP3/WAV, not dummy data)")
                print("   - Avatar video format incompatibility")
                print("   - Gradio model processing error")
                print("   - Insufficient system resources")
            
            return False
    
    def process_selected_scenes(self, storyboard_project: Dict[str, Any], story_dir: str) -> Dict[str, Any]:
        """
        Process randomly selected scenes with lip-sync (with rate limiting)
        
        Args:
            storyboard_project: The complete storyboard project
            story_dir: Directory containing the project files
            
        Returns:
            Updated storyboard project with lip-sync videos
        """
        if not self.client:
            print("⚠️ Gradio client not available, skipping lip-sync processing")
            return storyboard_project
        
        # Get available avatar videos
        avatar_videos = self.get_avatar_videos()
        if not avatar_videos:
            print(f"⚠️ No avatar videos found in '{self.avatar_folder}' folder")
            print("💡 Please add avatar videos (.mp4, .avi, .mov, etc.) to enable lip-sync")
            return storyboard_project
        
        print(f"📹 Found {len(avatar_videos)} avatar videos:")
        for avatar in avatar_videos:
            file_size = os.path.getsize(avatar)
            print(f"   - {os.path.basename(avatar)} ({file_size:,} bytes)")
        
        # Select random scenes
        selected_scenes = self.select_random_scenes(storyboard_project, num_scenes=2)
        
        if not selected_scenes:
            print("⚠️ No scenes available for lip-sync processing")
            return storyboard_project
        
        print(f"\n🎭 Processing {len(selected_scenes)} scenes with rate limiting...")
        print(f"⏱️ Rate limit: {self.processing_delay}s between requests to prevent PC overload")
        
        # Process each selected scene with rate limiting
        processed_count = 0
        for i, scene in enumerate(selected_scenes):
            scene_number = scene.get('scene_number', f'unknown_{i}')
            audio_path = scene.get('audio')
            
            print(f"\n🎬 Processing scene {i+1}/{len(selected_scenes)}: #{scene_number}")
            
            if not audio_path or not os.path.exists(audio_path):
                print(f"⚠️ Audio file not found for scene {scene_number}: {audio_path}")
                continue
            
            # Select a random avatar video
            avatar_video = random.choice(avatar_videos)
            
            # Create output path for lip-synced video
            lipsync_output = os.path.join(story_dir, f"lipsync_scene_{scene_number}.mp4")
            
            # Process lip-sync with error handling
            if self.process_lipsync(audio_path, avatar_video, lipsync_output):
                # Update the scene to use the lip-synced video
                scene['original_video'] = scene.get('video')  # Backup original
                scene['video'] = lipsync_output
                scene['is_lipsync'] = True
                processed_count += 1
                print(f"✅ Scene {scene_number} now uses lip-synced avatar video")
            else:
                print(f"❌ Failed to process lip-sync for scene {scene_number}")
                print("🔄 Scene will continue using original stock footage")
        
        print(f"\n📊 Lip-sync processing summary:")
        print(f"   Selected scenes: {len(selected_scenes)}")
        print(f"   Successfully processed: {processed_count}")
        print(f"   Failed scenes: {len(selected_scenes) - processed_count}")
        print(f"   Avatar videos available: {len(avatar_videos)}")
        print(f"   Rate limiting: {self.processing_delay}s between requests")
        
        if processed_count > 0:
            print(f"🎉 Successfully integrated {processed_count} lip-synced avatar scenes!")
        else:
            print("ℹ️ No scenes were processed with lip-sync - videos will use stock footage only")
        
        return storyboard_project


def add_avatar_lipsync_to_project(storyboard_project: Dict[str, Any], story_dir: str) -> Dict[str, Any]:
    """
    Main function to add avatar lip-sync to a video project
    
    Args:
        storyboard_project: The complete storyboard project
        story_dir: Directory containing the project files
        
    Returns:
        Updated storyboard project with lip-sync videos
    """
    
    print("\n🎭 Adding Avatar Lip-Sync to Video Project")
    print("=" * 50)
    
    processor = AvatarLipSyncProcessor()
    return processor.process_selected_scenes(storyboard_project, story_dir) 