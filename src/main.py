import os
import re
import json
from dotenv import load_dotenv
from openai import OpenAI
from utils import pick_voice_name
from story_generator import (
    generate_story_and_title,
    generate_general_storyboard,
    generate_life_pro_tips_storyboard,
    generate_characters,
    generate_philosophy_storyboard,
    generate_fun_facts_storyboard,
)
from image_generator import generate_and_download_images, local_sdxl_api
from pexels_video_generator import generate_and_download_videos
from video_creator import create_video
from utils import (
    create_resource_dir,
    pick_story_type,
    pick_image_style,
    load_config,
)
from video_creator import add_subtitles
from heygen_avatar import add_heygen_avatar_to_project
from marketing_campaign import create_marketing_campaign

# Get the directory of the current script
script_dir = os.path.dirname(os.path.abspath(__file__))
# Construct the path to the .env file
dotenv_path = os.path.join(os.path.dirname(script_dir), ".env")
# Load the .env file
load_dotenv(dotenv_path)

config = load_config()
# Initialize the OpenAI client
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

def get_product_media_files() -> list:
    """Get product media files from the product_media folder"""
    
    product_media_dir = "product_media"
    
    if not os.path.exists(product_media_dir):
        print(f"📁 Creating product_media folder...")
        os.makedirs(product_media_dir, exist_ok=True)
        print(f"💡 Please add your product images/videos to the '{product_media_dir}' folder")
        return []
    
    media_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.avi', '.mov', '.mkv', '.webm']
    media_files = []
    
    for file in os.listdir(product_media_dir):
        if any(file.lower().endswith(ext) for ext in media_extensions):
            media_files.append(os.path.join(product_media_dir, file))
    
    if media_files:
        print(f"📹 Found {len(media_files)} product media files:")
        for media in media_files:
            file_size = os.path.getsize(media)
            print(f"   - {os.path.basename(media)} ({file_size:,} bytes)")
    else:
        print(f"⚠️ No product media files found in '{product_media_dir}' folder")
        print(f"💡 Add product images/videos there for showcase scenes")
    
    return media_files

def choose_video_type():
    """Let user choose between story-based or marketing campaign video"""
    
    print("\n🎬 Choose Video Type:")
    print("=" * 40)
    print("1. Story-Based Video (Theme-based content)")
    print("2. Marketing Campaign Video (Product promotion)")
    print("=" * 40)
    
    while True:
        try:
            choice = input("Enter your choice (1 or 2): ").strip()
            if choice == "1":
                return "story"
            elif choice == "2":
                return "marketing"
            else:
                print("❌ Please enter 1 or 2")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            exit(0)

def get_marketing_inputs():
    """Get inputs for marketing campaign video"""
    
    print("\n🎯 Marketing Campaign Setup:")
    print("=" * 40)
    
    # Get product website URL
    while True:
        try:
            url = input("Enter product website URL: ").strip()
            if url and (url.startswith('http://') or url.startswith('https://')):
                break
            else:
                print("❌ Please enter a valid URL (starting with http:// or https://)")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            exit(0)
    
    # Get marketing theme
    print(f"\n🎨 Marketing Theme:")
    print("Examples:")
    print("  • 'Limited time 50% off sale'")
    print("  • 'Customer success stories'")
    print("  • 'How this product changed my life'")
    print("  • 'Comparing to expensive alternatives'")
    print("  • 'Perfect for the holiday season'")
    print("  • 'Join thousands of happy customers'")
    print("  • 'Solve your biggest problem today'")
    print()
    
    while True:
        try:
            theme = input("Enter marketing theme: ").strip()
            if theme:
                break
            else:
                print("❌ Please enter a marketing theme")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            exit(0)
    
    print(f"\n✅ Marketing theme set: '{theme}'")
    
    # Get product media files
    media_files = get_product_media_files()
    
    # Get tagged images for overlays (after theme selection)
    print(f"\n🖼️ Now let's add overlay images for your '{theme}' campaign...")
    tagged_images = get_tagged_overlay_images_interactive()
    
    return url, theme, media_files, tagged_images

def get_tagged_overlay_images_interactive() -> list:
    """Interactive overlay image collection after theme selection"""
    
    overlay_images_dir = "overlay_images"
    
    print(f"\n📁 Overlay Images Setup:")
    print(f"These images will appear as overlays in your marketing video.")
    print(f"Perfect for: discount badges, testimonials, call-to-action buttons, before/after images, etc.")
    print()
    
    # Ask if user wants to add overlay images
    while True:
        try:
            add_overlays = input("Do you want to add overlay images to your video? (y/n): ").strip().lower()
            if add_overlays in ['y', 'yes']:
                break
            elif add_overlays in ['n', 'no']:
                print("📋 Skipping overlay images - your video will use stock footage only")
                return []
            else:
                print("❌ Please enter 'y' for yes or 'n' for no")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            exit(0)
    
    if not os.path.exists(overlay_images_dir):
        print(f"\n📁 Creating overlay_images folder...")
        os.makedirs(overlay_images_dir, exist_ok=True)
    
    print(f"\n📂 Please add your overlay images to the '{overlay_images_dir}' folder now.")
    print(f"💡 Examples: discount_badge.png, testimonial.jpg, before_after.png, cta_button.png")
    print(f"📏 Recommended: High-resolution images work best")
    
    input(f"\n⏳ Press Enter when you've added your overlay images...")
    
    # Find all image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
    image_files = []
    
    for file in os.listdir(overlay_images_dir):
        if any(file.lower().endswith(ext) for ext in image_extensions):
            image_files.append(os.path.join(overlay_images_dir, file))
    
    if not image_files:
        print(f"\n⚠️ No overlay images found in '{overlay_images_dir}' folder")
        print(f"📋 Continuing without overlay images - your video will use stock footage only")
        return []
    
    print(f"\n🖼️ Found {len(image_files)} overlay images:")
    for i, img in enumerate(image_files, 1):
        file_size = os.path.getsize(img)
        print(f"   {i}. {os.path.basename(img)} ({file_size:,} bytes)")
    
    # Tag each image
    tagged_images = []
    print(f"\n🏷️ Now let's tag each image for smart placement:")
    print("💡 Tags help the AI place images in the most relevant scenes")
    print("Examples: 'discount badge', 'customer testimonial', 'before/after', 'call to action', 'product feature'")
    print()
    
    for i, img_path in enumerate(image_files, 1):
        filename = os.path.basename(img_path)
        print(f"Image {i}/{len(image_files)}: {filename}")
        
        while True:
            try:
                tag = input(f"  💬 Tag for {filename}: ").strip()
                if tag:
                    tagged_images.append({
                        'filename': filename,
                        'filepath': img_path,
                        'tag': tag,
                        'index': i - 1
                    })
                    print(f"  ✅ Tagged as: '{tag}'")
                    break
                else:
                    print("  ❌ Please enter a tag for this image")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                exit(0)
        print()
    
    print(f"✅ Successfully tagged {len(tagged_images)} overlay images!")
    print("🎬 These images will be intelligently placed throughout your marketing video")
    
    return tagged_images

def handle_product_media_in_video(storyboard_project: dict, story_dir: str, product_media_files: list):
    """Handle product media integration in video scenes"""
    
    if not product_media_files:
        print("⚠️ No product media files available for showcase scenes")
        return
    
    print(f"\n📹 Integrating Product Media")
    print("=" * 30)
    
    product_showcase_scenes = [s for s in storyboard_project['storyboards'] if s.get('is_product_showcase')]
    
    if not product_showcase_scenes:
        print("ℹ️ No product showcase scenes found")
        return
    
    print(f"🎬 Found {len(product_showcase_scenes)} product showcase scenes")
    
    for i, scene in enumerate(product_showcase_scenes):
        scene_num = scene.get('scene_number')
        media_index = scene.get('product_media_index', i)
        
        if media_index < len(product_media_files):
            media_file = product_media_files[media_index]
            
            # Copy product media to story directory with scene naming
            media_extension = os.path.splitext(media_file)[1]
            scene_media_path = os.path.join(story_dir, f"product_scene_{scene_num}{media_extension}")
            
            try:
                import shutil
                shutil.copy2(media_file, scene_media_path)
                
                # Update scene to use product media
                if media_extension.lower() in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                    scene['video'] = scene_media_path
                    scene['use_product_video'] = True
                else:
                    scene['image'] = scene_media_path
                    scene['use_product_image'] = True
                
                print(f"✅ Scene {scene_num}: Using {os.path.basename(media_file)}")
                
            except Exception as e:
                print(f"❌ Failed to copy product media for scene {scene_num}: {e}")
        else:
            print(f"⚠️ Scene {scene_num}: No media file available (index {media_index})")

def main():
    print("🎬 AI-POWERED VIDEO GENERATOR")
    print("=" * 50)
    print("🤖 Features: GPT-4 Vision + ElevenLabs + Pexels + Avatar Lip-Sync")
    print("🎯 Options: Story Videos + Marketing Campaigns")
    print("=" * 50)
    
    # 1. Choose video type
    video_type = choose_video_type()
    
    if video_type == "marketing":
        # Marketing Campaign Flow
        print("\n🚀 MARKETING CAMPAIGN MODE")
        print("=" * 30)
        
        # Get marketing inputs
        product_url, marketing_theme, product_media_files, tagged_images = get_marketing_inputs()
        
        # Create marketing campaign
        print(f"\n🎯 Creating marketing campaign...")
        storyboard_project = create_marketing_campaign(product_url, marketing_theme, product_media_files, tagged_images)
        
        # Create resource directory
        product_name = storyboard_project['project_info'].get('product_info', {}).get('product_name', 'Product')
        story_dir = create_resource_dir(script_dir, "Marketing", product_name)
        
        # Handle product media integration
        handle_product_media_in_video(storyboard_project, story_dir, product_media_files)
        
    else:
        # Story-Based Video Flow
        print("\n📚 STORY-BASED VIDEO MODE")
        print("=" * 30)
        
        # 1. pick story type, image style and voice name
        story_type = pick_story_type()
        image_style = pick_image_style()
        
        # Get theme from user
        print(f"\n🎨 Enter Theme for {story_type}:")
        print("Examples: 'Ocean adventures', 'Space exploration', 'Technology innovation'")
        
        while True:
            try:
                theme = input("Theme: ").strip()
                if theme:
                    break
                else:
                    print("❌ Please enter a theme")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                exit(0)

        # 2. generate story and title
        print(f"\nGenerating {story_type} story with theme: '{theme}'...")
        title, description, story = generate_story_and_title(client, story_type, theme)
        print(f"Title: {title}")
        print(f"Description: {description}")

        # 3. generate characters (if applicable)
        characters = []
        character_names = []
        if story_type.lower() in ["general", "philosophy"]:
            print("\nGenerating characters...")
            characters = generate_characters(client, story)
            character_names = [character["name"] for character in characters]
            for character in characters:
                print(f"Character: {character['name']} - {character['ethnicity']} {character['gender']}")

        # 4. create resource directory
        story_dir = create_resource_dir(script_dir, story_type, title)

        # 5. generate storyboard
        print("\nGenerating storyboard...")
        if story_type.lower() == "life pro tips":
            storyboard_project = generate_life_pro_tips_storyboard(
                client, title, story)
        elif story_type.lower() == "philosophy":
            storyboard_project = generate_philosophy_storyboard(
                client, title, story, character_names
            )
        elif story_type.lower() == "fun facts":
            storyboard_project = generate_fun_facts_storyboard(
                client, title, story)
        else:
            storyboard_project = generate_general_storyboard(
                client, title, story, character_names
            )

        if len(storyboard_project.get("storyboards")) == 0:
            print("Failed to generate storyboard. Please try again later.")
            return

        # Remove scenes with empty subtitles
        storyboard_project["storyboards"] = [
            scene
            for scene in storyboard_project["storyboards"]
            if scene["subtitles"].strip()
        ]

        storyboard_project["characters"] = characters

        # 5. save the story and storyboard to files
        with open(
            os.path.join(script_dir, story_dir, "story_english.txt"), "w", encoding="utf-8"
        ) as f:
            f.write(f"{title}\n\n{description}\n\n{story}")

    # Common processing for both video types
    voice_name = pick_voice_name()
    
    # 6. Skip stock footage generation - HeyGen will provide all videos
    print("\n🎭 Skipping stock footage generation - Using HeyGen for all scenes...")
    video_files = []  # No stock footage needed

    # Skip video/audio path setup - HeyGen will handle everything
    print("🎭 Video and audio paths will be set by HeyGen processing...")

    # Save the storyboard_project to a json file
    print("\nSaving storyboard project...")
    with open(
        os.path.join(script_dir, story_dir, "storyboard_project.json"),
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(storyboard_project, f, ensure_ascii=False, indent=4)

    # 7. Process ALL scenes with HeyGen (no stock footage)
    print("\n🎭 Processing ALL Scenes with HeyGen Avatar Integration...")
    from heygen_avatar import HeyGenAvatarProcessor
    
    processor = HeyGenAvatarProcessor()
    if processor.api_key:
        # Process ALL scenes with HeyGen (not just selected ones)
        storyboard_project = processor.process_selected_scenes(
            storyboard_project, 
            story_dir, 
            num_scenes=None  # Process all scenes
        )
    else:
        print("❌ HeyGen API not available - cannot create video without it")
        return

    # 8. create video (check for HeyGen videos)
    heygen_videos = [s for s in storyboard_project['storyboards'] if s.get('is_heygen')]
    if heygen_videos:
        print(f"\n🎬 Creating final video with {len(heygen_videos)} HeyGen avatar scenes...")
        audio_dir = os.path.join(story_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        video_path = os.path.join(story_dir, "story_video.mp4")
        create_video(client, storyboard_project, video_path, audio_dir, voice_name)
        print(f"Video created: {video_path}")
        
        # Show final summary
        print(f"\n🎉 VIDEO GENERATION COMPLETE!")
        print("=" * 50)
        if video_type == "marketing":
            print(f"🎯 Marketing Campaign Video Created!")
            print(f"📊 Product: {storyboard_project['project_info'].get('product_info', {}).get('product_name', 'N/A')}")
            print(f"🎨 Theme: {storyboard_project['project_info'].get('theme', 'N/A')}")
            product_scenes = len([s for s in storyboard_project['storyboards'] if s.get('is_product_showcase')])
            avatar_scenes = len([s for s in storyboard_project['storyboards'] if s.get('is_avatar_scene')])
            overlay_images = len(storyboard_project.get('tagged_images', []))
            print(f"🎬 Product showcase scenes: {product_scenes}")
            print(f"🎭 Avatar scenes: {avatar_scenes}")
            print(f"🖼️ Overlay images: {overlay_images}")
        else:
            print(f"📚 Story-Based Video Created!")
            print(f"🎨 Theme: {theme}")
            heygen_scenes = len([s for s in storyboard_project['storyboards'] if s.get('is_heygen')])
            print(f"🎭 HeyGen avatar scenes: {heygen_scenes}")
        
        print(f"📹 Final video: {video_path}")
        total_heygen_scenes = len([s for s in storyboard_project['storyboards'] if s.get('is_heygen')])
        if total_heygen_scenes > 0:
            print(f"🎤 Audio: HeyGen built-in voices + ElevenLabs for other scenes")
        else:
            print(f"🎤 Audio: ElevenLabs premium quality")
        print(f"📝 Subtitles: Dynamic word highlighting")
        print(f"📱 Format: Vertical (9:16) for social media")
        print("=" * 50)
    else:
        print("❌ No HeyGen videos were generated. Cannot create video.")
        print("💡 Check your HeyGen API key and credits.")

if __name__ == "__main__":
    main()