"""
MoviePy configuration for ImageMagick
This file configures MoviePy to use the correct ImageMagick installation path
"""

import os
from moviepy.config import IMAGEMAGICK_BINARY

# Set the ImageMagick binary path
IMAGEMAGICK_BINARY = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"

def configure_moviepy():
    """Configure MoviePy with the correct ImageMagick path"""
    # Import moviepy config and set the binary path
    import moviepy.config as mp_config
    mp_config.IMAGEMAGICK_BINARY = IMAGEMAGICK_BINARY
    
    # Verify the path exists
    if not os.path.exists(IMAGEMAGICK_BINARY):
        print(f"⚠️  Warning: ImageMagick not found at {IMAGEMAGICK_BINARY}")
        return False
    else:
        print(f"✅ ImageMagick configured at: {IMAGEMAGICK_BINARY}")
        return True

# Auto-configure when this module is imported
configure_moviepy() 