#!/usr/bin/env python3
"""
Demo script for Enhanced Overlay Positioning
Shows the new centered overlay positioning with minimal padding
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont
import io

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def create_demo_overlay_image(text: str, size: tuple = (400, 150), filename: str = None):
    """Create a demo overlay image with text"""
    
    # Create image with background
    img = Image.new('RGBA', size, (255, 100, 100, 200))  # Semi-transparent red
    draw = ImageDraw.Draw(img)
    
    # Try to use a nice font, fallback to default
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position to center it
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2
    
    # Draw text
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    # Save if filename provided
    if filename:
        img.save(filename, 'PNG')
        print(f"✅ Created demo overlay: {filename}")
    
    return img

def create_demo_overlay_images():
    """Create demo overlay images for testing"""
    
    demo_dir = "demo_overlay_images"
    if not os.path.exists(demo_dir):
        os.makedirs(demo_dir, exist_ok=True)
    
    demo_overlays = [
        ("50% OFF SALE!", "discount_badge.png"),
        ("★★★★★ AMAZING!", "testimonial.png"),
        ("BEFORE → AFTER", "transformation.png"),
        ("GET YOURS NOW!", "call_to_action.png")
    ]
    
    created_files = []
    for text, filename in demo_overlays:
        filepath = os.path.join(demo_dir, filename)
        create_demo_overlay_image(text, (400, 120), filepath)
        created_files.append(filepath)
    
    return created_files

def demonstrate_positioning():
    """Demonstrate the overlay positioning logic"""
    
    print("🎯 ENHANCED OVERLAY POSITIONING DEMO")
    print("=" * 50)
    
    # Video dimensions (vertical format)
    video_width, video_height = 768, 1344
    
    print(f"📱 Video dimensions: {video_width}x{video_height} (9:16 vertical format)")
    
    # Create demo overlay images
    demo_files = create_demo_overlay_images()
    
    print(f"\n🖼️ Created {len(demo_files)} demo overlay images")
    
    # Simulate positioning logic
    padding = 40  # Minimal padding (20px each side)
    max_overlay_width = video_width - padding
    
    print(f"\n📐 Positioning Logic:")
    print(f"   Video width: {video_width}px")
    print(f"   Total padding: {padding}px ({padding//2}px each side)")
    print(f"   Max overlay width: {max_overlay_width}px")
    print(f"   Overlay positioning: CENTER (both horizontal and vertical)")
    print(f"   Transparency: 90% opacity for natural blending")
    print(f"   Animation: 0.8s fade in/out for smooth transitions")
    
    # Show positioning for each demo overlay
    print(f"\n📋 Demo Overlay Positioning:")
    for i, demo_file in enumerate(demo_files, 1):
        try:
            with Image.open(demo_file) as img:
                original_width, original_height = img.size
                
                # Calculate scaling if needed
                if original_width > max_overlay_width:
                    scale_factor = max_overlay_width / original_width
                    scaled_width = int(original_width * scale_factor)
                    scaled_height = int(original_height * scale_factor)
                else:
                    scaled_width, scaled_height = original_width, original_height
                    scale_factor = 1.0
                
                # Calculate center position
                x_position = (video_width - scaled_width) // 2
                y_position = (video_height - scaled_height) // 2
                
                filename = os.path.basename(demo_file)
                print(f"   {i}. {filename}:")
                print(f"      Original size: {original_width}x{original_height}")
                if scale_factor != 1.0:
                    print(f"      Scaled size: {scaled_width}x{scaled_height} (factor: {scale_factor:.2f})")
                print(f"      Position: ({x_position}, {y_position}) - CENTER")
                print(f"      Coverage: {(scaled_width/video_width)*100:.1f}% width, {(scaled_height/video_height)*100:.1f}% height")
                print()
        
        except Exception as e:
            print(f"   ❌ Error processing {demo_file}: {e}")
    
    print(f"✨ IMPROVEMENTS:")
    print(f"   ✅ OLD: Small overlay in bottom-right corner (25% width)")
    print(f"   ✅ NEW: Large centered overlay with minimal padding ({(max_overlay_width/video_width)*100:.0f}% width)")
    print(f"   ✅ Better visibility and impact")
    print(f"   ✅ Professional centered presentation")
    print(f"   ✅ Smooth fade animations")
    print(f"   ✅ Smart scaling for any image size")
    
    return True

def cleanup_demo_files():
    """Clean up demo files"""
    
    demo_dir = "demo_overlay_images"
    if os.path.exists(demo_dir):
        import shutil
        shutil.rmtree(demo_dir)
        print(f"🗑️ Cleaned up demo directory: {demo_dir}")

def main():
    """Run the overlay positioning demo"""
    
    try:
        success = demonstrate_positioning()
        
        if success:
            print(f"\n🎉 OVERLAY POSITIONING DEMO COMPLETED!")
            print(f"💡 Your marketing videos now feature:")
            print(f"   • Centered overlay positioning")
            print(f"   • Minimal padding for maximum impact")
            print(f"   • Smart scaling for any image size")
            print(f"   • Professional presentation")
            print(f"   • Smooth fade animations")
            
            input(f"\n⏳ Press Enter to clean up demo files...")
        
        cleanup_demo_files()
        
    except KeyboardInterrupt:
        print(f"\n👋 Demo interrupted")
        cleanup_demo_files()
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        cleanup_demo_files()

if __name__ == "__main__":
    main() 