#!/usr/bin/env python3
"""
2D Asset Inspector
A Python tool for processing PNG images to detect and replace banned colors,
validate power-of-2 dimensions, and generate detailed logs.
"""

import os
import json
import argparse
import math
from pathlib import Path
from PIL import Image
import sys

class AssetInspector:
    def __init__(self):
        self.processed_images = []
        self.wrong_format_files = []
        self.stats = {
            'total_images': 0,
            'images_with_banned_colors': 0,
            'images_with_invalid_dimensions': 0,
            'images_with_oversized_dimensions': 0,
            'wrong_format_files': 0
        }
        # Files to ignore (tool's own files)
        self.ignore_files = [
            'README.md',
            'requirements.txt', 
            'run.bat',
            'run.sh',
            'asset_inspector.py',
            'tile.png'
        ]
        
    def is_power_of_two(self, n):
        """Check if a number is a power of 2."""
        return (n > 0) and ((n & (n - 1)) == 0)
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color string to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            raise ValueError(f"Invalid hex color: {hex_color}")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def colors_match(self, color1, color2):
        """Check if two RGB colors match exactly."""
        return color1 == color2
    
    def load_banned_colors(self, json_path):
        """Load banned colors from JSON configuration file."""
        banned_colors = []
        
        try:
            with open(json_path, 'r') as file:
                data = json.load(file)
            
            # Support multiple key formats
            color_keys = ['banned color', 'banned colors', 'color', 'colors']
            
            for key in color_keys:
                if key in data:
                    if isinstance(data[key], str):
                        banned_colors.append(data[key])
                    elif isinstance(data[key], list):
                        banned_colors.extend(data[key])
            
            print(f"Loaded {len(banned_colors)} banned color(s) from {json_path}")
            
        except Exception as e:
            print(f"Error parsing JSON file {json_path}: {e}")
        
        return banned_colors
    
    def find_config_file(self):
        """Find the configuration file (config.json or banned_colors.json for backward compatibility)."""
        # Try config.json first
        config_path = Path('config.json')
        if config_path.exists() and config_path.is_file():
            return config_path.name
        
        # Fallback to banned_colors.json for backward compatibility
        old_path = Path('banned_colors.json')
        if old_path.exists() and old_path.is_file():
            print("Warning: Using deprecated 'banned_colors.json'. Please rename to 'config.json'")
            return old_path.name
        
        return None
    
    def create_tiled_image(self, width, height):
        """Create a tiled image using tile.png, or magenta fallback."""
        try:
            # Try to load the tile image
            if Path('tile.png').exists():
                tile_img = Image.open('tile.png')
                tile_img = tile_img.convert('RGB')  # Ensure RGB mode
                tile_width, tile_height = tile_img.size
                
                # Create a new image for tiling
                tiled_image = Image.new('RGB', (width, height))
                
                # Calculate how many tiles we need in each direction
                tiles_x = math.ceil(width / tile_width)
                tiles_y = math.ceil(height / tile_height)
                
                # Tile the image
                for y in range(tiles_y):
                    for x in range(tiles_x):
                        # Calculate position for this tile
                        pos_x = x * tile_width
                        pos_y = y * tile_height
                        
                        # Paste the tile
                        tiled_image.paste(tile_img, (pos_x, pos_y))
                
                print(f"  - Created tiled image using tile.png ({tile_width}x{tile_height})")
                return tiled_image
            else:
                # Fallback to magenta if tile.png doesn't exist
                print(f"  - tile.png not found, using magenta fallback")
                return self.create_magenta_image(width, height)
                
        except Exception as e:
            print(f"  - Error creating tiled image: {e}, using magenta fallback")
            return self.create_magenta_image(width, height)
    
    def create_magenta_image(self, width, height):
        """Create a magenta-filled image with given dimensions."""
        magenta_image = Image.new('RGB', (width, height), (255, 0, 255))
        return magenta_image
    
    def process_png_image(self, input_path, banned_colors, output_dir, relative_path, max_image_size=8192, power_of_2_checking=True):
        """Process a single PNG image."""
        result = {
            'filename': str(relative_path),
            'edited_pixels': 0,
            'has_banned_colors': False,
            'has_invalid_dimensions': False,
            'has_oversized_dimensions': False,
            'status': 'OK'
        }
        
        try:
            # Load the image
            with Image.open(input_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                width, height = img.size
                pixels = img.load()
                
                # Check max image size
                if width > max_image_size or height > max_image_size:
                    result['has_oversized_dimensions'] = True
                    result['status'] = 'OVERSIZED_DIMENSIONS'
                    
                    # Create tiled image (or magenta fallback)
                    replacement_img = self.create_tiled_image(width, height)
                    
                    # Create output path with preserved folder structure
                    output_path = Path(output_dir) / relative_path
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    replacement_img.save(output_path, 'PNG', optimize=True)
                    
                    return result
                
                # Check power of 2 compliance (if enabled)
                if power_of_2_checking and (not self.is_power_of_two(width) or not self.is_power_of_two(height)):
                    result['has_invalid_dimensions'] = True
                    result['status'] = 'INVALID_DIMENSIONS'
                    
                    # Create tiled image (or magenta fallback)
                    replacement_img = self.create_tiled_image(width, height)
                    
                    # Create output path with preserved folder structure
                    output_path = Path(output_dir) / relative_path
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    replacement_img.save(output_path, 'PNG', optimize=True)
                    
                    return result
                
                # Convert banned colors to RGB format
                banned_rgb = []
                for hex_color in banned_colors:
                    try:
                        banned_rgb.append(self.hex_to_rgb(hex_color))
                    except ValueError as e:
                        print(f"Warning: {e}")
                
                # Process image pixel by pixel
                image_modified = False
                for y in range(height):
                    for x in range(width):
                        current_color = pixels[x, y]
                        
                        # Check against all banned colors
                        for banned_color in banned_rgb:
                            if self.colors_match(current_color, banned_color):
                                # Replace with magenta
                                pixels[x, y] = (255, 0, 255)
                                result['edited_pixels'] += 1
                                result['has_banned_colors'] = True
                                image_modified = True
                
                # Create output path with preserved folder structure
                output_path = Path(output_dir) / relative_path
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                if image_modified:
                    img.save(output_path, 'PNG', optimize=True)
                    result['status'] = 'BANNED_COLORS_FOUND'
                else:
                    # Copy original image to output directory
                    img.save(output_path, 'PNG', optimize=True)
                    result['status'] = 'CLEAN'
                    
        except Exception as e:
            result['status'] = f'FAILED_TO_LOAD: {str(e)}'
            print(f"Error processing {relative_path}: {e}")
        
        return result
    
    def generate_log_file(self, processed_images, wrong_format_files, stats):
        """Generate the FaultyAssets.log file."""
        try:
            with open('FaultyAssets.log', 'w') as log_file:
                # Banned Colors Section
                log_file.write("=== BANNED COLORS DETECTED ===\n")
                found_banned_colors = False
                for image in processed_images:
                    if image['has_banned_colors']:
                        log_file.write(f"{image['filename']}: {image['edited_pixels']} pixels edited\n")
                        found_banned_colors = True
                if not found_banned_colors:
                    log_file.write("No banned colors detected\n")
                
                # Invalid Dimensions Section
                log_file.write("\n=== INVALID DIMENSIONS ===\n")
                found_invalid_dimensions = False
                for image in processed_images:
                    if image['has_invalid_dimensions']:
                        log_file.write(f"{image['filename']}: {image['status']}\n")
                        found_invalid_dimensions = True
                if not found_invalid_dimensions:
                    log_file.write("All images have valid power-of-2 dimensions\n")
                
                # Oversized Dimensions Section
                log_file.write("\n=== OVERSIZED DIMENSIONS ===\n")
                found_oversized_dimensions = False
                for image in processed_images:
                    if image['has_oversized_dimensions']:
                        log_file.write(f"{image['filename']}: {image['status']}\n")
                        found_oversized_dimensions = True
                if not found_oversized_dimensions:
                    log_file.write("No oversized images detected\n")
                
                # Wrong Format Section
                log_file.write("\n=== WRONG FORMAT ===\n")
                if wrong_format_files:
                    for file in wrong_format_files:
                        log_file.write(f"{file}: Not a PNG file\n")
                else:
                    log_file.write("No wrong format files found\n")
                
                # Summary Section
                log_file.write("\n=== SUMMARY ===\n")
                log_file.write(f"Total images processed: {stats['total_images']}\n")
                log_file.write(f"Images with banned colors: {stats['images_with_banned_colors']}\n")
                log_file.write(f"Images with invalid dimensions: {stats['images_with_invalid_dimensions']}\n")
                log_file.write(f"Images with oversized dimensions: {stats['images_with_oversized_dimensions']}\n")
                log_file.write(f"Wrong format files: {stats['wrong_format_files']}\n")
            
            print("Log file generated: FaultyAssets.log")
            
        except Exception as e:
            print(f"Error creating log file: {e}")
    
    def load_configuration(self, config_path):
        """Load configuration from JSON file with defaults."""
        config = {
            '2DAssetPath': 'Place2DAssetsHere',
            'MaxImageSize': 8192,
            'PowerOf2Checking': True,
            'BannedColors': []
        }
        
        try:
            with open(config_path, 'r') as file:
                data = json.load(file)
            
            # Load configuration values with fallbacks
            config['2DAssetPath'] = data.get('2DAssetPath', config['2DAssetPath'])
            config['MaxImageSize'] = data.get('MaxImageSize', config['MaxImageSize'])
            config['PowerOf2Checking'] = data.get('PowerOf2Checking', config['PowerOf2Checking'])
            
            # Load banned colors with backward compatibility
            if 'BannedColors' in data:
                config['BannedColors'] = data['BannedColors']
            else:
                # Support old format for backward compatibility
                color_keys = ['banned color', 'banned colors', 'color', 'colors']
                for key in color_keys:
                    if key in data:
                        if isinstance(data[key], str):
                            config['BannedColors'].append(data[key])
                        elif isinstance(data[key], list):
                            config['BannedColors'].extend(data[key])
            
            print(f"Configuration loaded from {config_path}")
            print(f"  - Asset Path: {config['2DAssetPath']}")
            print(f"  - Max Image Size: {config['MaxImageSize']}px")
            print(f"  - Power-of-2 Checking: {'Enabled' if config['PowerOf2Checking'] else 'Disabled'}")
            print(f"  - Banned Colors: {len(config['BannedColors'])}")
            
        except Exception as e:
            print(f"Error loading configuration from {config_path}: {e}")
            return None
        
        return config
    
    def run(self):
        """Main execution function."""
        print("=== 2D Asset Inspector ===")
        print("Starting image processing...")
        
        # Find the configuration file
        config_file = self.find_config_file()
        if not config_file:
            print("Error: Configuration file 'config.json' not found in current directory.")
            print("Please create a 'config.json' file with your configuration.")
            return 1
        
        # Load configuration
        config = self.load_configuration(config_file)
        if not config:
            return 1
        
        # Check if input directory exists
        input_dir = Path(config['2DAssetPath'])
        if not input_dir.exists():
            print(f"Error: '{config['2DAssetPath']}' folder not found in current directory.")
            print(f"Please create a '{config['2DAssetPath']}' folder and place your PNG assets inside it.")
            return 1
        
        # Create output directory
        output_dir = "ViolatingAssets"
        if not Path(output_dir).exists():
            Path(output_dir).mkdir()
            print(f"Created output directory: {output_dir}")
        
        # Process files recursively from input directory
        for file_path in input_dir.rglob('*.png'):
            if not file_path.is_file():
                continue
            
            # Get relative path from input directory
            relative_path = file_path.relative_to(input_dir)
            filename = str(relative_path)
            
            print(f"Processing: {filename}")
            result = self.process_png_image(str(file_path), config['BannedColors'], output_dir, relative_path, 
                                         config['MaxImageSize'], config['PowerOf2Checking'])
            self.processed_images.append(result)
            self.stats['total_images'] += 1
            
            if result['has_banned_colors']:
                self.stats['images_with_banned_colors'] += 1
                print(f"  - Found banned colors: {result['edited_pixels']} pixels edited")
            elif result['has_invalid_dimensions']:
                self.stats['images_with_invalid_dimensions'] += 1
                print(f"  - Invalid dimensions: created tiled image")
            elif result['has_oversized_dimensions']:
                self.stats['images_with_oversized_dimensions'] += 1
                print(f"  - Oversized: exceeds {config['MaxImageSize']}px limit")
            else:
                print(f"  - Clean: no violations found")
        
        # Check for wrong format files (non-PNG) in input directory
        for file_path in input_dir.rglob('*'):
            if not file_path.is_file():
                continue
            
            if file_path.suffix.lower() != '.png':
                relative_path = file_path.relative_to(input_dir)
                self.wrong_format_files.append(str(relative_path))
                self.stats['wrong_format_files'] += 1
        
        # Generate log file
        self.generate_log_file(self.processed_images, self.wrong_format_files, self.stats)
        
        # Print summary
        print("\n=== Processing Complete ===")
        print(f"Processed {self.stats['total_images']} PNG images")
        print(f"Found {self.stats['images_with_banned_colors']} images with banned colors")
        print(f"Found {self.stats['images_with_invalid_dimensions']} images with invalid dimensions")
        if 'images_with_oversized_dimensions' in self.stats:
            print(f"Found {self.stats['images_with_oversized_dimensions']} oversized images")
        print(f"Skipped {self.stats['wrong_format_files']} wrong format files")
        print(f"Modified images saved to: {output_dir}/")
        print(f"Detailed log: FaultyAssets.log")
        
        return 0

def main():
    """Main entry point."""
    inspector = AssetInspector()
    return inspector.run()

if __name__ == "__main__":
    sys.exit(main())
