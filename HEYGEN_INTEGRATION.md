# HeyGen API Integration

This document explains the HeyGen API integration that replaces the previous Gradio-based lip-sync system.

## Overview

The HeyGen integration provides high-quality avatar videos with built-in audio generation, eliminating the need for separate lip-sync processing and ElevenLabs audio generation for avatar scenes.

## Key Features

- **High-Quality Avatars**: Professional AI avatars with natural movements
- **Built-in Audio**: No need for separate audio generation or lip-sync processing
- **15-Second Videos**: Perfect for social media content
- **Vertical Format**: Optimized for TikTok/YouTube Shorts (9:16 aspect ratio)
- **Multiple Avatars & Voices**: Access to HeyGen's extensive library

## Setup

### 1. API Key Configuration

Add your HeyGen API key to the `.env` file:

```env
# HeyGen API Configuration
HEYGEN_API_KEY=your_heygen_api_key_here
```

### 2. Dependencies

The integration uses the `requests` library, which is already included in `requirements.txt`.

## How It Works

### Story-Based Videos

For story-based videos, the system:
1. Randomly selects 2 scenes from the storyboard
2. Creates HeyGen avatar videos for those scenes
3. Uses the scene's subtitle text as the avatar's speech
4. Integrates the avatar videos into the final video

### Marketing Campaign Videos

For marketing campaigns, the system:
1. Processes designated avatar scenes (marked with `is_avatar_scene`)
2. Creates HeyGen avatar videos for product introductions
3. Combines avatar scenes with product showcase footage

## API Usage

### Basic Avatar Video Creation

```python
from heygen_avatar import HeyGenAvatarProcessor

processor = HeyGenAvatarProcessor()

# Create an avatar video
success = processor.process_avatar_scene(
    text="Hello! Welcome to our product showcase.",
    output_path="avatar_video.mp4",
    scene_number=1,
    avatar_id="josh_lite3_20230714",  # Optional
    voice_id="1bd001e7e50f421d891986aad5158bc8"  # Optional
)
```

### Available Avatars and Voices

```python
# Get available avatars
avatars = processor.get_available_avatars()
for avatar in avatars:
    print(f"Avatar: {avatar['name']} (ID: {avatar['avatar_id']})")

# Get available voices
voices = processor.get_available_voices()
for voice in voices:
    print(f"Voice: {voice['name']} ({voice['language']}) - ID: {voice['voice_id']}")
```

## Configuration Options

### Default Settings

The integration uses these default settings:

- **Avatar ID**: `josh_lite3_20230714` (popular male avatar)
- **Voice ID**: `1bd001e7e50f421d891986aad5158bc8` (English male voice)
- **Video Dimensions**: 720x1280 (9:16 aspect ratio)
- **Background**: Light color (`#f6f6fc`)
- **Processing Delay**: 5 seconds between requests (rate limiting)

### Customization

You can customize avatars and voices by:

1. **Viewing Available Options**: Run `python test_heygen_integration.py`
2. **Modifying Defaults**: Edit the default IDs in `src/heygen_avatar.py`
3. **Per-Scene Control**: Pass specific `avatar_id` and `voice_id` parameters

## Video Processing Flow

### 1. Scene Selection
- **Story Videos**: Random selection of 2 scenes
- **Marketing Videos**: Designated avatar scenes only

### 2. Video Generation
1. Send text to HeyGen API
2. Wait for video processing (up to 5 minutes)
3. Download completed video
4. Integrate into project

### 3. Final Video Assembly
- HeyGen videos retain their built-in audio
- No separate audio generation needed
- Overlays and transitions still work normally

## Error Handling

The integration includes comprehensive error handling:

- **API Connection Issues**: Fallback to stock footage
- **Rate Limiting**: Automatic delays between requests
- **Video Generation Failures**: Graceful degradation
- **Download Errors**: Retry logic and fallbacks

## Testing

### Quick Test

Run the test script to verify your setup:

```bash
python test_heygen_integration.py
```

This will:
1. Test API connection
2. List available avatars and voices
3. Optionally create a test video (costs credits)

### Integration Test

Create a full video to test the integration:

```bash
python src/main.py
```

Select a story type and look for HeyGen avatar scenes in the output.

## Cost Considerations

- **Credits**: Each video generation consumes HeyGen credits
- **Duration**: Videos are limited to ~15 seconds per scene
- **Quality**: Higher quality than free alternatives but costs credits

## Troubleshooting

### Common Issues

1. **"HeyGen API key not found"**
   - Check your `.env` file
   - Ensure the key is correctly formatted

2. **"Failed to create avatar video"**
   - Check your HeyGen account credits
   - Verify API key permissions
   - Check text length (keep under 500 characters)

3. **"Video generation timed out"**
   - HeyGen processing can take 2-5 minutes
   - Check your internet connection
   - Try with shorter text

4. **"No avatars/voices found"**
   - Verify API key is valid
   - Check HeyGen account status
   - Ensure proper API permissions

### Debug Mode

Enable debug output by setting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Migration from Gradio

The HeyGen integration replaces the previous Gradio lip-sync system:

### What Changed
- ✅ **Removed**: Gradio client dependency
- ✅ **Removed**: Local avatar video files requirement
- ✅ **Removed**: Separate lip-sync processing
- ✅ **Added**: HeyGen API integration
- ✅ **Added**: Built-in audio generation
- ✅ **Added**: Professional avatar quality

### What Stayed the Same
- Scene selection logic
- Video composition workflow
- Overlay and transition effects
- Final video assembly

## Performance

### Processing Times
- **API Request**: ~1-2 seconds
- **Video Generation**: 2-5 minutes per scene
- **Download**: 10-30 seconds per video
- **Total per Scene**: 3-6 minutes

### Optimization Tips
1. **Batch Processing**: Process multiple scenes in parallel (if credits allow)
2. **Text Length**: Keep text under 300 characters for faster processing
3. **Rate Limiting**: Respect API limits to avoid errors

## Support

For issues with:
- **HeyGen API**: Contact HeyGen support
- **Integration Code**: Check GitHub issues or create new ones
- **Video Quality**: Adjust avatar/voice settings in the code

## Future Enhancements

Potential improvements:
- [ ] Avatar selection UI
- [ ] Voice customization options
- [ ] Batch processing optimization
- [ ] Custom background support
- [ ] Expression control
- [ ] Multi-language support
