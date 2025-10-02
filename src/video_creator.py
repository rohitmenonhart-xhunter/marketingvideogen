from moviepy.editor import (
    ImageClip,
    VideoFileClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
    AudioFileClip
)
from audio_generator import generate_audio
from transitions import zoom
import os
import shortcap
import moviepy_config  # Configure ImageMagick path

script_dir = os.path.dirname(os.path.abspath(__file__))
font_path = os.path.join(os.path.dirname(script_dir), "font")

def add_subtitles(output_file, output_file_subtitle):
    """Skip subtitle generation for HeyGen videos (they handle their own subtitles)"""
    
    print(f"🎭 Skipping subtitle generation - HeyGen videos have built-in subtitles")
    
    # Simply copy the original file (HeyGen videos already have subtitles)
    import shutil
    try:
        shutil.copy2(output_file, output_file_subtitle)
        print(f"✅ HeyGen video copied (with built-in subtitles): {output_file_subtitle}")
    except Exception as e:
        print(f"❌ Failed to copy video: {e}")
        print(f"⚠️ Using original video: {output_file}")


def resize_video_to_vertical(video_clip, target_size=(768, 1344)):
    """
    Resize video to vertical format (9:16 aspect ratio)
    """
    
    # Calculate the scaling factor
    video_width, video_height = video_clip.size
    target_width, target_height = target_size
    
    # Calculate scale to fill the target size
    scale_w = target_width / video_width
    scale_h = target_height / video_height
    scale = max(scale_w, scale_h)  # Use max to fill the frame
    
    # Resize the video
    resized_video = video_clip.resize(scale)
    
    # Center crop to exact target size
    x_center = resized_video.size[0] / 2
    y_center = resized_video.size[1] / 2
    
    cropped_video = resized_video.crop(
        x_center=x_center,
        y_center=y_center,
        width=target_width,
        height=target_height
    )
    
    return cropped_video


def create_overlay_clip(overlay_image_path: str, duration: float, video_size: tuple = (768, 1344)):
    """
    Create an overlay image clip for the video
    
    Args:
        overlay_image_path: Path to the overlay image
        duration: Duration of the overlay in seconds
        video_size: Size of the video (width, height)
        
    Returns:
        ImageClip for overlay
    """
    
    try:
        # Load the overlay image
        overlay = ImageClip(overlay_image_path)
        
        # Calculate overlay size - use most of the width with minimal padding
        padding = 40  # Minimal padding on left and right (20px each side)
        max_overlay_width = video_size[0] - padding
        
        # Resize overlay to fit width while maintaining aspect ratio
        if overlay.w > max_overlay_width:
            scale_factor = max_overlay_width / overlay.w
            overlay = overlay.resize(scale_factor)
        
        # Position overlay in the center of the screen (both horizontally and vertically)
        x_position = (video_size[0] - overlay.w) / 2  # Center horizontally
        y_position = (video_size[1] - overlay.h) / 2  # Center vertically
        
        overlay = overlay.set_position((x_position, y_position))
        
        # Set duration and add smooth fade in/out effects
        overlay = overlay.set_duration(duration).fadein(0.8).fadeout(0.8)
        
        # Add some transparency to make it blend nicely with background
        overlay = overlay.set_opacity(0.9)
        
        print(f"📐 Overlay positioned: {overlay.w}x{overlay.h} at center ({x_position:.0f}, {y_position:.0f})")
        
        return overlay
        
    except Exception as e:
        print(f"⚠️ Failed to create overlay for {overlay_image_path}: {e}")
        return None

def create_video(client, storyboard_project, output_file, audio_dir, voice_name):
    clips = []
    tagged_images = storyboard_project.get('tagged_images', [])
    
    # Create a lookup for tagged images
    image_lookup = {img['filename']: img['filepath'] for img in tagged_images}
    
    # Check if all scenes are HeyGen videos
    all_heygen = all(scene.get('is_heygen') for scene in storyboard_project['storyboards'])
    
    if all_heygen:
        print("🎭 All scenes are HeyGen videos - creating seamless avatar video")
    
    for scene in storyboard_project['storyboards']:
        # Handle audio based on scene type
        audio_clip = None
        
        if scene.get('is_heygen'):
            # HeyGen videos have built-in audio, no need to generate separate audio
            print(f"🎭 Scene {scene.get('scene_number')}: Using HeyGen video with built-in audio")
        else:
            # Generate audio for non-HeyGen scenes (fallback only)
            audio_file = scene.get('audio')
            if audio_file:
                print(f"🎤 Generating fallback audio for scene {scene.get('scene_number')}")
                generate_audio(client, scene['subtitles'], audio_file, voice_name)
                audio_clip = AudioFileClip(audio_file)
            else:
                print(f"⚠️ No audio file specified for scene {scene.get('scene_number')}")
                continue
        
        # Determine if we have a video file or image file
        video_file = scene.get('video')
        image_file = scene.get('image')
        
        base_clip = None
        
        if video_file and os.path.exists(video_file):
            # Use video file
            try:
                video_clip = VideoFileClip(video_file)
                
                if scene.get('is_heygen'):
                    # HeyGen videos are already properly formatted and have built-in audio
                    # Just resize if needed but keep original audio
                    video_clip = resize_video_to_vertical(video_clip)
                    base_clip = video_clip
                    print(f"🎭 Using HeyGen video with built-in audio: {video_clip.duration:.2f}s")
                else:
                    # Regular video processing with separate audio
                    video_clip = resize_video_to_vertical(video_clip)
                    
                    # Adjust video duration to match audio
                    if audio_clip and video_clip.duration < audio_clip.duration:
                        loops_needed = int(audio_clip.duration / video_clip.duration) + 1
                        video_clip = video_clip.loop(n=loops_needed)
                    
                    if audio_clip:
                        base_clip = video_clip.subclip(0, audio_clip.duration)
                    else:
                        base_clip = video_clip
                
            except Exception as e:
                print(f"⚠️ Failed to load video {video_file}: {e}")
                base_clip = None
        
        elif image_file and os.path.exists(image_file):
            # Use image file (only for non-HeyGen scenes)
            try:
                if audio_clip:
                    base_clip = ImageClip(image_file).set_duration(audio_clip.duration).resize((768, 1344))
                else:
                    # Fallback duration if no audio
                    base_clip = ImageClip(image_file).set_duration(5.0).resize((768, 1344))
            except Exception as e:
                print(f"⚠️ Failed to load image {image_file}: {e}")
                base_clip = None
        
        if base_clip is None:
            print(f"⚠️ No valid media for scene {scene.get('scene_number')}, skipping...")
            continue
        
        # Check if this scene has an overlay image
        overlay_clips = []
        overlay_image_ref = scene.get('overlay_image')
        
        if overlay_image_ref and overlay_image_ref in image_lookup:
            overlay_path = image_lookup[overlay_image_ref]
            # Use base_clip duration for overlays (works for both HeyGen and regular clips)
            overlay_clip = create_overlay_clip(overlay_path, base_clip.duration, (768, 1344))
            if overlay_clip:
                overlay_clips.append(overlay_clip)
                print(f"✅ Added overlay '{overlay_image_ref}' to scene {scene.get('scene_number')}")
        
        # Create the composite video clip
        if overlay_clips:
            video_clip = CompositeVideoClip([base_clip] + overlay_clips)
            # Only set audio for non-HeyGen clips (HeyGen clips already have audio)
            if not scene.get('is_heygen') and audio_clip:
                video_clip = video_clip.set_audio(audio_clip)
        else:
            # Only set audio for non-HeyGen clips (HeyGen clips already have audio)
            if not scene.get('is_heygen') and audio_clip:
                video_clip = base_clip.set_audio(audio_clip)
            else:
                video_clip = base_clip
        
        # Apply transition effect
        transition_type = scene['transition_type']
            
        if transition_type == 'zoom-in':
            clips.append(zoom(video_clip))
        elif transition_type == 'zoom-out':
            clips.append(zoom(video_clip, mode='out'))
        else:
            clips.append(video_clip)

    if not clips:
        print("❌ No valid clips to create video!")
        return

    final_clip = concatenate_videoclips(clips)
    final_clip.write_videofile(output_file, fps=24)

    add_subtitles(output_file, output_file.replace('.mp4', '_subtitle.mp4'))
