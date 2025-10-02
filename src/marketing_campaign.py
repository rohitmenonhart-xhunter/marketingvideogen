#!/usr/bin/env python3
"""
Marketing Campaign Video Generator
Scrapes product websites and creates professional marketing videos with product integration
"""

import os
import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, Any, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import time
from openai import OpenAI
from utils import call_openai_api
from datetime import datetime

class MarketingCampaignGenerator:
    def __init__(self, openai_client: OpenAI):
        """
        Initialize the Marketing Campaign Generator
        
        Args:
            openai_client: OpenAI client for content generation
        """
        self.client = openai_client
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def scrape_product_website(self, url: str) -> Dict[str, Any]:
        """
        Scrape product website to extract key information
        
        Args:
            url: Product website URL
            
        Returns:
            Dictionary containing scraped product information
        """
        
        print(f"🕷️ Scraping product website: {url}")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic information
            product_info = {
                'url': url,
                'title': self._extract_title(soup),
                'description': self._extract_description(soup),
                'features': self._extract_features(soup),
                'benefits': self._extract_benefits(soup),
                'pricing': self._extract_pricing(soup),
                'images': self._extract_images(soup, url),
                'videos': self._extract_videos(soup, url),
                'testimonials': self._extract_testimonials(soup),
                'company_info': self._extract_company_info(soup),
                'keywords': self._extract_keywords(soup),
                'raw_text': self._extract_clean_text(soup)
            }
            
            print(f"✅ Successfully scraped product information")
            print(f"   Title: {product_info['title'][:50]}...")
            print(f"   Features: {len(product_info['features'])} found")
            print(f"   Images: {len(product_info['images'])} found")
            print(f"   Videos: {len(product_info['videos'])} found")
            
            return product_info
            
        except Exception as e:
            print(f"❌ Website scraping failed: {e}")
            return self._create_fallback_product_info(url)
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract product title from various sources"""
        
        # Try different title sources in order of preference
        selectors = [
            'h1',
            'title',
            '[data-testid="product-title"]',
            '.product-title',
            '.product-name',
            '[class*="title"]',
            '[class*="heading"]'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element and element.get_text(strip=True):
                title = element.get_text(strip=True)
                if len(title) > 5 and len(title) < 200:  # Reasonable title length
                    return title
        
        return "Premium Product"
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract product description"""
        
        selectors = [
            '[name="description"]',
            '[property="og:description"]',
            '.product-description',
            '.description',
            '[class*="description"]',
            'meta[name="description"]'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                content = element.get('content') or element.get_text(strip=True)
                if content and len(content) > 20:
                    return content[:500]  # Limit description length
        
        # Fallback: extract from first paragraph
        paragraphs = soup.find_all('p')
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 50:
                return text[:500]
        
        return "An innovative product designed to enhance your experience."
    
    def _extract_features(self, soup: BeautifulSoup) -> List[str]:
        """Extract product features"""
        
        features = []
        
        # Look for feature lists
        feature_selectors = [
            '.features li',
            '.feature-list li',
            '[class*="feature"] li',
            '.benefits li',
            '.specs li',
            '.specifications li'
        ]
        
        for selector in feature_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and len(text) > 5 and len(text) < 200:
                    features.append(text)
        
        # Look for feature headings
        headings = soup.find_all(['h2', 'h3', 'h4'])
        for heading in headings:
            text = heading.get_text(strip=True).lower()
            if any(keyword in text for keyword in ['feature', 'benefit', 'advantage', 'why choose']):
                # Get the next sibling elements
                next_elem = heading.find_next_sibling()
                if next_elem:
                    if next_elem.name == 'ul':
                        for li in next_elem.find_all('li'):
                            feature_text = li.get_text(strip=True)
                            if feature_text and len(feature_text) < 200:
                                features.append(feature_text)
        
        return features[:10]  # Limit to top 10 features
    
    def _extract_benefits(self, soup: BeautifulSoup) -> List[str]:
        """Extract product benefits"""
        
        benefits = []
        
        # Look for benefit keywords in text
        benefit_keywords = ['benefit', 'advantage', 'why choose', 'what makes', 'perfect for']
        
        all_text = soup.get_text()
        sentences = re.split(r'[.!?]+', all_text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(keyword in sentence.lower() for keyword in benefit_keywords):
                if len(sentence) > 20 and len(sentence) < 300:
                    benefits.append(sentence)
        
        return benefits[:5]  # Limit to top 5 benefits
    
    def _extract_pricing(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract pricing information"""
        
        pricing = {}
        
        # Look for price elements
        price_selectors = [
            '.price',
            '.cost',
            '[class*="price"]',
            '[data-testid*="price"]',
            '.amount'
        ]
        
        for selector in price_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                # Look for currency symbols and numbers
                if re.search(r'[\$£€¥][\d,]+', text):
                    pricing['current_price'] = text
                    break
        
        return pricing
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract product images"""
        
        images = []
        
        # Look for product images
        img_selectors = [
            '.product-image img',
            '.product-gallery img',
            '[class*="product"] img',
            '[class*="hero"] img',
            'img[alt*="product"]',
            'img[src*="product"]'
        ]
        
        for selector in img_selectors:
            elements = soup.select(selector)
            for img in elements:
                src = img.get('src') or img.get('data-src')
                if src:
                    # Convert relative URLs to absolute
                    absolute_url = urljoin(base_url, src)
                    if self._is_valid_image_url(absolute_url):
                        images.append(absolute_url)
        
        # Remove duplicates and limit
        return list(dict.fromkeys(images))[:5]
    
    def _extract_videos(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract product videos"""
        
        videos = []
        
        # Look for video elements
        video_elements = soup.find_all(['video', 'iframe'])
        
        for element in video_elements:
            src = element.get('src') or element.get('data-src')
            if src:
                absolute_url = urljoin(base_url, src)
                videos.append(absolute_url)
        
        return videos[:3]  # Limit to 3 videos
    
    def _extract_testimonials(self, soup: BeautifulSoup) -> List[str]:
        """Extract customer testimonials"""
        
        testimonials = []
        
        # Look for testimonial sections
        testimonial_selectors = [
            '.testimonial',
            '.review',
            '[class*="testimonial"]',
            '[class*="review"]',
            '.customer-feedback'
        ]
        
        for selector in testimonial_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if len(text) > 30 and len(text) < 500:
                    testimonials.append(text)
        
        return testimonials[:3]  # Limit to 3 testimonials
    
    def _extract_company_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract company information"""
        
        company_info = {}
        
        # Look for company name
        company_selectors = [
            '.company-name',
            '.brand-name',
            '[class*="company"]',
            '[class*="brand"]'
        ]
        
        for selector in company_selectors:
            element = soup.select_one(selector)
            if element:
                company_info['name'] = element.get_text(strip=True)
                break
        
        return company_info
    
    def _extract_keywords(self, soup: BeautifulSoup) -> List[str]:
        """Extract relevant keywords"""
        
        keywords = []
        
        # Extract from meta keywords
        meta_keywords = soup.find('meta', {'name': 'keywords'})
        if meta_keywords:
            content = meta_keywords.get('content', '')
            keywords.extend([k.strip() for k in content.split(',') if k.strip()])
        
        # Extract from headings
        headings = soup.find_all(['h1', 'h2', 'h3'])
        for heading in headings:
            words = heading.get_text().split()
            keywords.extend([w.lower() for w in words if len(w) > 3])
        
        return list(set(keywords))[:20]  # Unique keywords, limit to 20
    
    def _extract_clean_text(self, soup: BeautifulSoup) -> str:
        """Extract clean text content for AI analysis"""
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text and clean it
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text[:2000]  # Limit text length for AI processing
    
    def _is_valid_image_url(self, url: str) -> bool:
        """Check if URL is a valid image"""
        
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg']
        return any(url.lower().endswith(ext) for ext in image_extensions)
    
    def _create_fallback_product_info(self, url: str) -> Dict[str, Any]:
        """Create fallback product info when scraping fails"""
        
        domain = urlparse(url).netloc
        
        return {
            'url': url,
            'title': f"Premium Product from {domain}",
            'description': "An innovative product designed to enhance your experience with cutting-edge features and exceptional quality.",
            'features': [
                "Premium quality construction",
                "User-friendly design",
                "Advanced functionality",
                "Reliable performance"
            ],
            'benefits': [
                "Saves time and effort",
                "Improves productivity",
                "Delivers exceptional results"
            ],
            'pricing': {},
            'images': [],
            'videos': [],
            'testimonials': [],
            'company_info': {'name': domain},
            'keywords': ['premium', 'quality', 'innovative', 'reliable'],
            'raw_text': f"Premium product available at {url}"
        }
    
    def generate_marketing_script(self, product_info: Dict[str, Any], theme: str = None, tagged_images: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate marketing video script based on product information and custom theme
        
        Args:
            product_info: Scraped product information
            theme: Custom marketing theme (e.g., "Limited time offer", "Success stories", etc.)
            tagged_images: List of tagged images with their descriptions and placement info
            
        Returns:
            Marketing script with scenes and content
        """
        
        print(f"🎬 Generating marketing script for: {product_info['title']}")
        if theme:
            print(f"🎯 Marketing theme: {theme}")
        
        # Prepare tagged images information
        image_info = ""
        if tagged_images:
            image_info = "\nTAGGED IMAGES FOR OVERLAY:\n"
            for i, img in enumerate(tagged_images, 1):
                image_info += f"- Image {i}: {img['tag']} (File: {img['filename']})\n"
        
        prompt = f"""Create a compelling marketing video script based on the following product information and theme:

PRODUCT DETAILS:
- Title: {product_info['title']}
- Description: {product_info['description']}
- Features: {', '.join(product_info['features'][:5])}
- Benefits: {', '.join(product_info['benefits'][:3])}
- Keywords: {', '.join(product_info['keywords'][:10])}

MARKETING THEME: {theme or "General product promotion"}
Focus the entire script around this specific theme. Adapt the messaging, tone, and approach to match this theme perfectly.

{image_info}

REQUIREMENTS:
1. Create a 12-16 scene marketing video script focused on the theme
2. Scene 1: Avatar introduction (AVATAR_LIPSYNC_PLACEHOLDER) - introduce the theme
3. Scene 2: Hook/Attention grabber related to the theme
4. Scene 3: Product showcase (PRODUCT_MEDIA_PLACEHOLDER)
5. Scenes 4-7: Theme-specific narrative (offers, success stories, comparisons, etc.)
6. Scene 8-9: Middle product showcase (PRODUCT_MEDIA_PLACEHOLDER)  
7. Scenes 10-12: Theme-focused benefits and social proof
8. Scene 13: Avatar conclusion (AVATAR_LIPSYNC_PLACEHOLDER) - reinforce the theme
9. Scenes 14-16: Call to action aligned with the theme

SCRIPT GUIDELINES:
- Each scene should be 15-25 words for narration
- Adapt language and tone to match the specific theme
- Include specific product benefits relevant to the theme
- Create urgency and desire appropriate for the theme
- Professional, engaging tone
- Include search queries for stock footage
- Avatar scenes should reinforce the theme naturally
- When tagged images are available, mention them in scene descriptions for overlay placement

THEME EXAMPLES AND APPROACHES:
- "Limited time offer": Focus on urgency, scarcity, exclusive deals
- "Success stories": Highlight testimonials, before/after, real results  
- "Problem solving": Emphasize pain points, solutions, transformations
- "Comparison": Show advantages over competitors, unique features
- "Educational": Teach while selling, how-to approach, expert positioning
- "Seasonal": Connect to current season, holidays, timely relevance
- "Community": Social proof, user-generated content, belonging

FORMAT REQUIREMENTS:
Generate a JSON response with this structure:
{{
    "marketing_info": {{
        "product_name": "{product_info['title']}",
        "theme": "{theme or 'General promotion'}",
        "target_audience": "Primary target audience for this theme",
        "key_message": "Main marketing message aligned with theme",
        "call_to_action": "Primary CTA that matches the theme"
    }},
    "scenes": [
        {{
            "scene_number": "1",
            "scene_type": "avatar_intro",
            "description": "Avatar introduction scene introducing the theme and creating personal connection",
            "narration": "Personal introduction focused on the theme (15-25 words)",
            "search_query": "person speaking",
            "transition_type": "zoom-in",
            "is_product_showcase": false,
            "is_avatar_scene": true,
            "overlay_image": null
        }},
        {{
            "scene_number": "2",
            "scene_type": "hook",
            "description": "Theme-specific hook that grabs attention (60-70 words)",
            "narration": "Theme-focused hook narration (15-25 words)",
            "search_query": "2-3 word search query for stock footage",
            "transition_type": "zoom-in",
            "is_product_showcase": false,
            "is_avatar_scene": false,
            "overlay_image": "tagged_image_1_if_relevant"
        }}
    ]
}}

Create scenes that tell a compelling story around the specific theme. Make the theme the central focus of every scene. Avatar scenes should naturally reinforce the theme message."""

        messages = [
            {
                "role": "system",
                "content": """You are an expert marketing video scriptwriter specializing in theme-based, conversion-focused video content. You excel at:
                1. Adapting messaging to specific marketing themes and objectives
                2. Creating emotional connections tailored to different campaign types
                3. Structuring persuasive narratives around themes (offers, success stories, comparisons, etc.)
                4. Writing theme-appropriate copy that drives action
                5. Generating effective calls-to-action that match the marketing theme
                6. Incorporating visual elements and overlays strategically
                7. Balancing theme focus with product benefits naturally
                
                Your scripts consistently drive engagement and conversions by perfectly aligning every element with the chosen marketing theme while maintaining authenticity and avoiding overly salesy approaches."""
            },
            {"role": "user", "content": prompt}
        ]
        
        response = call_openai_api(self.client, messages)
        
        if response:
            try:
                # Extract JSON from response
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    script_data = json.loads(json_match.group())
                    
                    print(f"✅ Marketing script generated successfully")
                    print(f"   Theme: {script_data.get('marketing_info', {}).get('theme', 'N/A')}")
                    print(f"   Scenes: {len(script_data.get('scenes', []))}")
                    print(f"   Target: {script_data.get('marketing_info', {}).get('target_audience', 'N/A')}")
                    print(f"   Message: {script_data.get('marketing_info', {}).get('key_message', 'N/A')[:50]}...")
                    
                    return script_data
                else:
                    print("❌ Could not extract JSON from script response")
                    return self._create_fallback_script(product_info, theme)
            except json.JSONDecodeError as e:
                print(f"❌ JSON decode error: {e}")
                return self._create_fallback_script(product_info, theme)
        else:
            print("❌ No response from OpenAI API")
            return self._create_fallback_script(product_info, theme)
    
    def _create_fallback_script(self, product_info: Dict[str, Any], theme: str = None) -> Dict[str, Any]:
        """Create a fallback marketing script when AI generation fails"""
        
        theme = theme or "General product promotion"
        
        return {
            "marketing_info": {
                "product_name": product_info['title'],
                "theme": theme,
                "target_audience": "General consumers seeking quality products",
                "key_message": f"Discover the power of {product_info['title']} - {theme}",
                "call_to_action": "Get yours today and transform your experience"
            },
            "scenes": [
                {
                    "scene_number": "1",
                    "scene_type": "avatar_intro",
                    "description": f"Avatar introduction scene focused on {theme}, creating personal welcome and connection to the viewer",
                    "narration": f"Hi there! I'm excited to share this {theme.lower()} with you today.",
                    "search_query": "person speaking",
                    "transition_type": "zoom-in",
                    "is_product_showcase": False,
                    "is_avatar_scene": True,
                    "overlay_image": None
                },
                {
                    "scene_number": "2",
                    "scene_type": "hook",
                    "description": f"An attention-grabbing scene related to {theme} showing the relevance to viewer's life",
                    "narration": f"Ready to discover something amazing about {theme.lower()}?",
                    "search_query": "excited person",
                    "transition_type": "zoom-in",
                    "is_product_showcase": False,
                    "is_avatar_scene": False,
                    "overlay_image": None
                },
                {
                    "scene_number": "3", 
                    "scene_type": "product_showcase",
                    "description": f"Professional product showcase featuring {product_info['title']} in context of {theme}",
                    "narration": f"Meet {product_info['title']} - perfect for this {theme.lower()}.",
                    "search_query": "product showcase",
                    "transition_type": "zoom-out",
                    "is_product_showcase": True,
                    "is_avatar_scene": False,
                    "overlay_image": None
                },
                {
                    "scene_number": "4",
                    "scene_type": "avatar_conclusion",
                    "description": f"Avatar conclusion scene with personal recommendation about {theme}",
                    "narration": f"This {theme.lower()} opportunity is something I truly believe in!",
                    "search_query": "person speaking",
                    "transition_type": "zoom-in",
                    "is_product_showcase": False,
                    "is_avatar_scene": True,
                    "overlay_image": None
                }
            ]
        }
    
    def create_marketing_storyboard(self, script_data: Dict[str, Any], product_media_paths: List[str] = None, tagged_images: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a complete storyboard project for marketing video
        
        Args:
            script_data: Generated marketing script
            product_media_paths: List of product media file paths
            tagged_images: List of tagged images for overlays
            
        Returns:
            Complete storyboard project ready for video generation
        """
        
        print(f"🎯 Creating marketing storyboard project")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
        product_name = script_data.get('marketing_info', {}).get('product_name', 'Product')
        theme = script_data.get('marketing_info', {}).get('theme', 'General')
        
        # Create storyboard project structure
        storyboard_project = {
            "project_info": {
                "title": f"Marketing Campaign - {product_name} ({theme})",
                "user": "Marketing AI",
                "timestamp": timestamp,
                "type": "marketing_campaign",
                "product_info": script_data.get('marketing_info', {}),
                "theme": theme
            },
            "storyboards": [],
            "characters": [],  # No characters needed for marketing videos
            "product_media": product_media_paths or [],
            "tagged_images": tagged_images or []
        }
        
        # Process each scene
        for scene in script_data.get('scenes', []):
            storyboard_scene = {
                "scene_number": scene.get('scene_number', '1'),
                "description": scene.get('description', ''),
                "subtitles": scene.get('narration', ''),
                "search_query": scene.get('search_query', 'business professional'),
                "transition_type": scene.get('transition_type', 'zoom-in'),
                "scene_type": scene.get('scene_type', 'content'),
                "is_product_showcase": scene.get('is_product_showcase', False),
                "is_avatar_scene": scene.get('is_avatar_scene', False),
                "overlay_image": scene.get('overlay_image'),
                "image": None,
                "audio": None,
                "video": None
            }
            
            # Handle product showcase scenes
            if scene.get('is_product_showcase') and product_media_paths:
                # Mark this scene to use product media instead of stock footage
                storyboard_scene['use_product_media'] = True
                storyboard_scene['product_media_index'] = len([s for s in storyboard_project['storyboards'] if s.get('is_product_showcase', False)])
            
            storyboard_project['storyboards'].append(storyboard_scene)
        
        print(f"✅ Marketing storyboard created")
        print(f"   Theme: {theme}")
        print(f"   Total scenes: {len(storyboard_project['storyboards'])}")
        print(f"   Product showcases: {len([s for s in storyboard_project['storyboards'] if s.get('is_product_showcase')])}")
        print(f"   Avatar scenes: {len([s for s in storyboard_project['storyboards'] if s.get('is_avatar_scene')])}")
        print(f"   Overlay images: {len(tagged_images or [])}")
        
        return storyboard_project


def create_marketing_campaign(url: str, theme: str = None, product_media_paths: List[str] = None, tagged_images: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Main function to create a complete marketing campaign
    
    Args:
        url: Product website URL to scrape
        theme: Custom marketing theme
        product_media_paths: Optional list of product media files
        tagged_images: List of tagged images for overlays
        
    Returns:
        Complete marketing storyboard project
    """
    
    print("🚀 CREATING THEMED MARKETING CAMPAIGN VIDEO")
    print("=" * 60)
    print(f"🌐 Target URL: {url}")
    print(f"🎯 Marketing Theme: {theme or 'General promotion'}")
    print(f"📁 Product Media: {len(product_media_paths or [])} files")
    print(f"🖼️ Overlay Images: {len(tagged_images or [])} tagged images")
    print("=" * 60)
    
    # Initialize OpenAI client
    from openai import OpenAI
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    )
    
    # Create marketing generator
    marketing_gen = MarketingCampaignGenerator(client)
    
    try:
        # Step 1: Scrape product website
        print(f"\n📊 Step 1: Website Analysis")
        product_info = marketing_gen.scrape_product_website(url)
        
        # Step 2: Generate theme-based marketing script
        print(f"\n🎬 Step 2: Theme-Based Script Generation")
        script_data = marketing_gen.generate_marketing_script(product_info, theme, tagged_images)
        
        # Step 3: Create storyboard project with overlays
        print(f"\n🎯 Step 3: Storyboard Creation with Image Overlays")
        storyboard_project = marketing_gen.create_marketing_storyboard(script_data, product_media_paths, tagged_images)
        
        print(f"\n🎉 THEMED MARKETING CAMPAIGN READY!")
        print(f"✅ Website scraped and analyzed")
        print(f"✅ Theme-based script generated")
        print(f"✅ Storyboard project created with overlays")
        print(f"📊 Ready for video generation")
        
        return storyboard_project
        
    except Exception as e:
        print(f"❌ Marketing campaign creation failed: {e}")
        raise 