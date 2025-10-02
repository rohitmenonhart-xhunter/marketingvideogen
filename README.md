# HeyGen-Powered Marketing Video Generator 🎬

## Project Overview

**HeyGen-Powered Marketing Video Generator** is an advanced AI-driven video creation tool that generates professional marketing videos using **HeyGen's avatar technology**. This system creates engaging vertical videos (9:16) perfect for social media platforms like TikTok, YouTube Shorts, and Instagram Reels.

### 🚀 **NEW: HeyGen Integration**
- **Professional AI Avatars**: High-quality avatar videos with natural movements
- **Built-in Audio**: No separate audio generation needed - HeyGen handles everything
- **15-Second Scenes**: Perfect for social media content
- **Vertical Format**: Optimized 9:16 aspect ratio
- **No Stock Footage Dependency**: Pure avatar-driven content

## Demo

![Demo](demo/demo.gif)

## Key Features

### 🎭 **HeyGen Avatar Integration**
- **1287+ Professional Avatars**: Access to HeyGen's extensive avatar library
- **1906+ Voice Options**: Multiple languages and styles available
- **Built-in Audio Generation**: No separate TTS needed
- **Automatic Lip-Sync**: Perfect synchronization between speech and mouth movements
- **High-Quality Output**: Professional-grade avatar videos

### 📱 **Marketing Campaign Videos**
- **Website Analysis**: Automatically scrapes and analyzes product websites
- **Theme-Based Scripts**: Generates marketing scripts based on your chosen theme
- **Product Showcases**: Integrates product media and overlay images
- **Social Media Ready**: Vertical format optimized for TikTok, Instagram, YouTube Shorts

### 🎬 **Story-Based Videos**
- **Multiple Story Types**: Scary, Mystery, Motivational, Fun Facts, Philosophy, and more
- **Character Generation**: Detailed character descriptions for narrative videos
- **Custom Themes**: User-defined themes for personalized content
- **Dynamic Transitions**: Zoom effects and smooth scene transitions

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/rohitmenonhart-xhunter/marketingvideogen.git
   cd marketingvideogen
   ```

2. Create and activate a virtual environment:

   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate

   # On macOS/Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. Install project dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   Copy the template and configure your API keys:

   ```bash
   cp .env.template .env
   ```

   Edit the `.env` file with your API keys:

   ```plaintext
   # Required: HeyGen API key for avatar video generation
   HEYGEN_API_KEY=your_heygen_api_key_here
   
   # Required: OpenAI API key for story generation
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_BASE_URL=https://api.openai.com/v1
   
   # Required: ElevenLabs API key for fallback audio (if needed)
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   
   # Required: Pexels API key for fallback stock footage (if needed)
   PEXELS_API_KEY=your_pexels_api_key_here
   ```

   **Note**: The primary video generation now uses **HeyGen API** which includes built-in audio. Other APIs are used for fallback scenarios only.

## Usage

1. Activate the virtual environment (if not already activated):

   ```bash
   # On Windows
   .\venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

2. Run the main script:

   ```bash
   python src/main.py
   ```

3. Follow the prompts to:
   - Select a story type
   - Choose an image style
   - Pick a voice for audio generation

The script will automatically generate the story, images, and video.

## Project Structure

- `src/main.py`: Main script controlling the overall workflow.
- `src/story_generator.py`: Functions for generating stories, translations, and storyboards.
- `src/image_generator.py`: Functions for generating images.
- `src/video_creator.py`: Functions for creating videos.
- `src/audio_generator.py`: Functions for generating audio using OpenAI TTS.
- `src/utils.py`: Utility functions for various tasks.
- `src/transitions.py`: Video transition effects.
- `src/parse_json.py`: JSON parsing utilities.
- `config.json`: Configuration file for various settings.

## Configuration

The `config.json` file contains various settings for the project, including:

### Story Generation Settings
- `char_limit_min`: Minimum character count for generated stories (700)
- `char_limit_max`: Maximum character count for generated stories (800)

### Storyboard Settings
- `max_scenes`: Maximum number of scenes to generate for each story (14)

### OpenAI Settings
- `model`: The GPT model to use for story generation ("gpt-4")
- `temperature`: Creativity level for story generation (0.9, higher means more creative)

### Image Generation Settings
The project supports two image generation APIs:

#### Replicate Flux API Settings
- `model`: Image generation model ("black-forest-labs/flux-schnell")
- `aspect_ratio`: Output image aspect ratio ("9:16" for vertical videos)
- `num_inference_steps`: Number of denoising steps (4)
- `disable_safety_checker`: Safety filter toggle (false)
- `guidance`: How closely to follow the prompt (3.0)
- `output_quality`: Image quality setting (100)

#### FAL Flux API Settings
- `model`: Image generation model ("fal-ai/flux/schnell")
- `image_size`: Output image size ("portrait_16_9")
- `num_inference_steps`: Number of denoising steps (4)
- `guidance_scale`: How closely to follow the prompt (3.5)
- `enable_safety_checker`: Safety filter toggle (false)
- `num_images`: Number of images to generate per prompt (1)

### Text-to-Speech Settings
- `speech_rate`: Speed multiplier for generated speech (1.1)

You can modify these settings in the `config.json` file to customize the behavior of the application according to your needs.

## Supported Fonts

![Available Font Styles](assets/font.png)

The application supports the following font styles for text rendering:

- Titan One
- Ranchers
- Rampart One
- Permanent Marker
- Open Sans
- Noto Sans
- Montserrat
- Luckiest Guy
- Knewave
- Jua
- Creepster
- Caveat
- Bungee
- Bebas Neue
- Bangers
- Bakbak One

These fonts can be used for customizing the text appearance in generated videos and images.

