import os
import requests
import time
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
import re
from openai import OpenAI

load_dotenv()

class PexelsVideoGenerator:
    def __init__(self):
        self.api_key = os.getenv("PEXELS_API_KEY")
        if not self.api_key:
            raise ValueError("PEXELS_API_KEY not found in environment variables")
        
        self.base_url = "https://api.pexels.com/videos"
        self.headers = {
            "Authorization": self.api_key
        }
        
        # Initialize OpenAI client for GPT-4 Vision
        try:
            self.openai_client = OpenAI(
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            )
            self.vision_enabled = True
            print("🤖 GPT-4 Vision enabled for intelligent video selection")
        except Exception as e:
            print(f"⚠️ GPT-4 Vision not available: {e}")
            self.openai_client = None
            self.vision_enabled = False
    
    def search_videos(self, query: str, orientation: str = "portrait", size: str = "medium", per_page: int = 15) -> Optional[Dict]:
        """
        Search for videos on Pexels
        
        Args:
            query: Search query (e.g., "ocean", "business meeting", "nature")
            orientation: "portrait", "landscape", or "square" 
            size: "small" (HD), "medium" (Full HD), or "large" (4K)
            per_page: Number of results (max 80)
        """
        
        url = f"{self.base_url}/search"
        params = {
            "query": query,
            "orientation": orientation,
            "size": size,
            "per_page": per_page,
            "page": 1
        }
        
        try:
            print(f"🔍 Searching Pexels for: '{query}' (orientation: {orientation})")
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            print(f"✅ Found {len(data.get('videos', []))} videos")
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Pexels API error: {e}")
            return None
    
    def get_video_preview_image(self, video_data: Dict) -> Optional[str]:
        """
        Get the preview image URL for a video to use with GPT-4 Vision
        """
        return video_data.get('image', '')
    
    def evaluate_videos_with_gpt4_vision(self, videos: List[Dict], scene_description: str, scene_subtitles: str) -> Optional[Dict]:
        """
        Use GPT-4 Vision to evaluate and select the best video for the scene
        """
        
        if not self.vision_enabled or not videos:
            return None
        
        print(f"🤖 Using GPT-4 Vision to evaluate {len(videos)} videos...")
        
        # Prepare video options with preview images
        video_options = []
        for i, video in enumerate(videos[:5], 1):  # Limit to top 5 for efficiency
            preview_image = self.get_video_preview_image(video)
            if preview_image:
                video_options.append({
                    "index": i,
                    "video_data": video,
                    "preview_url": preview_image,
                    "duration": video.get('duration', 0),
                    "width": video.get('width', 0),
                    "height": video.get('height', 0)
                })
        
        if not video_options:
            print("⚠️ No preview images available for GPT-4 Vision evaluation")
            return videos[0] if videos else None
        
        # Create the vision prompt
        prompt = f"""You are an expert video curator selecting the perfect stock footage for a video scene. 

Scene Context:
- Description: {scene_description}
- Subtitles/Narration: {scene_subtitles}

I will show you {len(video_options)} video preview images. Please analyze each preview and select the video that BEST matches the scene requirements.

Consider these factors:
1. Visual relevance to the scene description
2. Mood and atmosphere matching the content
3. Composition and visual quality
4. Appropriateness for the narration/subtitles
5. Professional appearance suitable for social media

Please respond with ONLY the number (1-{len(video_options)}) of the best video, followed by a brief explanation.

Format: "Video X: [brief reason why this is the best choice]"
"""

        # Prepare the messages with images
        messages = [
            {
                "role": "system",
                "content": "You are an expert video curator with exceptional visual analysis skills. You excel at matching stock footage to scene requirements, considering mood, composition, relevance, and professional quality."
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt}
                ]
            }
        ]
        
        # Add each video preview image
        for option in video_options:
            messages[1]["content"].append({
                "type": "image_url",
                "image_url": {
                    "url": option["preview_url"],
                    "detail": "low"  # Use low detail for faster processing
                }
            })
            messages[1]["content"].append({
                "type": "text", 
                "text": f"Video {option['index']}: Duration {option['duration']}s, {option['width']}x{option['height']}"
            })
        
        try:
            # Call GPT-4 Vision
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",  # GPT-4 with vision
                messages=messages,
                max_tokens=150,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content.strip()
            print(f"🤖 GPT-4 Vision analysis: {ai_response}")
            
            # Extract the selected video number
            import re
            match = re.search(r'Video (\d+)', ai_response)
            if match:
                selected_index = int(match.group(1)) - 1  # Convert to 0-based index
                if 0 <= selected_index < len(video_options):
                    selected_video = video_options[selected_index]["video_data"]
                    print(f"✅ GPT-4 Vision selected video {selected_index + 1}")
                    return selected_video
            
            print("⚠️ Could not parse GPT-4 Vision response, using first video")
            return video_options[0]["video_data"]
            
        except Exception as e:
            print(f"❌ GPT-4 Vision evaluation failed: {e}")
            return video_options[0]["video_data"]
    
    def get_best_video_url(self, video_data: Dict) -> Optional[str]:
        """
        Extract the best quality video URL from Pexels video data
        Prioritizes vertical/portrait videos for mobile format
        """
        
        video_files = video_data.get('video_files', [])
        if not video_files:
            return None
        
        # Sort by quality preference: HD -> Full HD -> 4K
        # Also prefer portrait/vertical videos
        def video_quality_score(video_file):
            score = 0
            
            # Quality scoring
            quality = video_file.get('quality', '')
            if quality:  # Check if quality is not None
                quality = quality.lower()
                if 'hd' in quality:
                    score += 10
                if 'full' in quality or 'fhd' in quality:
                    score += 20
                if '4k' in quality or 'uhd' in quality:
                    score += 15  # 4K gets less score as it's large
            
            # Prefer portrait/vertical orientation
            width = video_file.get('width', 0)
            height = video_file.get('height', 0)
            if height > width:  # Portrait
                score += 30
            elif width == height:  # Square
                score += 10
            
            # Prefer MP4 format
            file_type = video_file.get('file_type', '')
            if file_type and file_type.lower() == 'video/mp4':
                score += 5
            
            return score
        
        # Sort by score (highest first)
        best_video = max(video_files, key=video_quality_score)
        return best_video.get('link')
    
    def download_video(self, video_url: str, output_path: str) -> bool:
        """
        Download video from URL to local file
        """
        
        try:
            print(f"⬇️ Downloading video: {video_url}")
            response = requests.get(video_url, stream=True)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            file_size = os.path.getsize(output_path)
            print(f"✅ Video downloaded: {output_path} ({file_size:,} bytes)")
            return True
            
        except Exception as e:
            print(f"❌ Video download failed: {e}")
            return False
    
    def generate_search_query_from_description(self, description: str) -> str:
        """
        Generate a relevant search query from a scene description using AI-like logic
        """
        
        # Clean the description
        description = description.lower().strip()
        
        # Remove common story elements that don't translate well to stock footage
        remove_patterns = [
            r'\b(scene|chapter|story|narrative|plot)\b',
            r'\b(he|she|they|character|protagonist)\b',
            r'\b(suddenly|meanwhile|however|therefore)\b',
            r'\b(the scene|this scene|in this)\b'
        ]
        
        for pattern in remove_patterns:
            description = re.sub(pattern, '', description)
        
        # Extract key visual elements
        visual_keywords = []
        
        # Location/Setting keywords
        location_patterns = {
            r'\b(ocean|sea|beach|shore|waves)\b': 'ocean waves',
            r'\b(mountain|hill|peak|cliff)\b': 'mountain landscape',
            r'\b(forest|trees|woods|jungle)\b': 'forest nature',
            r'\b(city|urban|street|building)\b': 'city urban',
            r'\b(office|workplace|business|meeting)\b': 'business office',
            r'\b(home|house|room|kitchen)\b': 'home interior',
            r'\b(sky|clouds|sunset|sunrise)\b': 'sky clouds',
            r'\b(rain|storm|weather)\b': 'rain storm',
            r'\b(fire|flames|burning)\b': 'fire flames',
            r'\b(water|river|lake)\b': 'water nature',
            r'\b(desert|sand|dunes)\b': 'desert landscape',
            r'\b(snow|winter|cold|ice)\b': 'winter snow',
            r'\b(garden|flowers|plants)\b': 'garden flowers',
            r'\b(road|path|journey|travel)\b': 'road travel',
            r'\b(bridge|crossing)\b': 'bridge architecture'
        }
        
        # Action keywords
        action_patterns = {
            r'\b(walking|running|moving)\b': 'person walking',
            r'\b(working|typing|computer)\b': 'person working',
            r'\b(cooking|eating|food)\b': 'cooking food',
            r'\b(reading|studying|learning)\b': 'person reading',
            r'\b(exercising|fitness|gym)\b': 'fitness exercise',
            r'\b(driving|car|vehicle)\b': 'driving car',
            r'\b(flying|airplane|travel)\b': 'airplane travel',
            r'\b(swimming|diving|water)\b': 'swimming water'
        }
        
        # Mood/Atmosphere keywords
        mood_patterns = {
            r'\b(peaceful|calm|serene|tranquil)\b': 'peaceful nature',
            r'\b(dramatic|intense|powerful)\b': 'dramatic landscape',
            r'\b(bright|sunny|cheerful)\b': 'bright sunny',
            r'\b(dark|mysterious|shadow)\b': 'dark moody',
            r'\b(romantic|love|couple)\b': 'romantic couple',
            r'\b(energetic|dynamic|fast)\b': 'dynamic motion',
            r'\b(technology|digital|modern)\b': 'technology modern'
        }
        
        # Apply pattern matching
        for patterns_dict in [location_patterns, action_patterns, mood_patterns]:
            for pattern, keyword in patterns_dict.items():
                if re.search(pattern, description):
                    visual_keywords.append(keyword)
        
        # If no specific keywords found, extract general nouns
        if not visual_keywords:
            words = description.split()
            nouns = [word for word in words if len(word) > 3 and word.isalpha()]
            if nouns:
                visual_keywords.append(' '.join(nouns[:2]))  # Take first 2 meaningful words
        
        # Default fallback
        if not visual_keywords:
            visual_keywords = ['nature landscape']
        
        # Return the best keyword
        search_query = visual_keywords[0]
        print(f"🎯 Generated search query: '{search_query}' from description: '{description[:50]}...'")
        return search_query
    
    def get_video_for_scene(self, scene_data: Dict[str, Any], output_path: str, max_retries: int = 3) -> bool:
        """
        Get and download the best video for a scene using AI-generated search query and GPT-4 Vision selection
        """
        
        # Use AI-generated search query if available, otherwise fallback to description analysis
        if 'search_query' in scene_data and scene_data['search_query']:
            search_query = scene_data['search_query'].strip()
            print(f"🤖 Using AI-generated search query: '{search_query}'")
        else:
            # Fallback to old method if no AI query available
            scene_description = scene_data.get('description', '')
            search_query = self.generate_search_query_from_description(scene_description)
            print(f"🔄 Fallback: Generated search query from description")
        
        for attempt in range(max_retries):
            try:
                # Search for videos
                search_results = self.search_videos(search_query, orientation="portrait")
                
                if not search_results or not search_results.get('videos'):
                    print(f"⚠️ No videos found for query: '{search_query}' (attempt {attempt + 1})")
                    if attempt < max_retries - 1:
                        # Try more generic searches
                        fallback_queries = ["nature landscape", "abstract motion", "city urban"]
                        search_query = fallback_queries[attempt % len(fallback_queries)]
                        print(f"🔄 Trying fallback query: '{search_query}'")
                        continue
                    return False
                
                # Get videos and use GPT-4 Vision to select the best one
                videos = search_results['videos']
                
                # Use GPT-4 Vision to select the best video if available
                if self.vision_enabled:
                    scene_description = scene_data.get('description', '')
                    scene_subtitles = scene_data.get('subtitles', '')
                    selected_video = self.evaluate_videos_with_gpt4_vision(videos, scene_description, scene_subtitles)
                    
                    if selected_video:
                        video_url = self.get_best_video_url(selected_video)
                        if video_url and self.download_video(video_url, output_path):
                            print(f"✅ Successfully got GPT-4 Vision selected video for scene")
                            return True
                
                # Fallback to original method if GPT-4 Vision fails
                print("🔄 Falling back to quality-based selection...")
                for video in videos:
                    video_url = self.get_best_video_url(video)
                    if video_url:
                        # Try to download
                        if self.download_video(video_url, output_path):
                            scene_description = scene_data.get('description', 'Unknown scene')
                            print(f"✅ Successfully got video for scene: {scene_description[:50]}...")
                            return True
                        else:
                            print(f"⚠️ Download failed, trying next video...")
                            continue
                
                print(f"❌ All videos failed to download (attempt {attempt + 1})")
                
            except Exception as e:
                print(f"❌ Error getting video (attempt {attempt + 1}): {e}")
                
            # Wait before retry
            if attempt < max_retries - 1:
                time.sleep(2)
        
        return False


def generate_and_download_videos(
    storyboard_project: Dict[str, Any],
    story_dir: str,
) -> List[str]:
    """
    Generate and download stock videos for each scene using AI-generated search queries and GPT-4 Vision selection
    """
    start_time = time.time()
    
    try:
        pexels = PexelsVideoGenerator()
    except ValueError as e:
        print(f"❌ Pexels initialization failed: {e}")
        return []
    
    video_files = []
    
    for i, storyboard in enumerate(storyboard_project['storyboards']):
        video_filename = os.path.join(story_dir, f"scene_{storyboard['scene_number']}.mp4")
        
        print(f"\n🎬 Processing scene {storyboard['scene_number']}/{len(storyboard_project['storyboards'])}")
        
        # Show the AI-generated search query
        if 'search_query' in storyboard:
            print(f"🎯 AI Search Query: '{storyboard['search_query']}'")
        
        if pexels.get_video_for_scene(storyboard, video_filename):
            storyboard['video'] = video_filename
            video_files.append(video_filename)
            print(f"✅ Video saved for scene {storyboard['scene_number']}")
        else:
            print(f"❌ Failed to get video for scene {storyboard['scene_number']}")
            # Create a fallback - could be a solid color video or skip
            storyboard['video'] = None
    
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"\n📊 Video generation completed in {execution_time:.2f} seconds")
    print(f"✅ Successfully downloaded {len(video_files)} out of {len(storyboard_project['storyboards'])} videos")
    
    return video_files 