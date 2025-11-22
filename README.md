# 2D Asset Inspector

A Python tool for processing PNG images to detect and replace banned colors, validate power-of-2 dimensions, and generate detailed logs.

## Features

- **Color Detection**: Scans PNG images pixel by pixel for banned colors
- **Color Replacement**: Replaces banned colors with magenta (#FF00FF)
- **Power-of-2 Validation**: Checks if image dimensions are powers of 2
- **Comprehensive Logging**: Generates detailed "FaultyAssets.log" with:
  - Images containing banned colors (with pixel counts)
  - Images with invalid dimensions
  - Wrong format files (non-PNG)
  - Summary statistics
- **Safe Processing**: Preserves original images, saves modified versions to "ViolatingAssets" folder

## Requirements

- Python 3.6 or later
- Pillow library (for image processing)

## Quick Start

### Windows
1. Double-click `run.bat`
2. The script will automatically check for dependencies and run

### Linux/macOS
1. Make the script executable: `chmod +x run.sh`
2. Run: `./run.sh`

### Manual Setup
1. Install dependencies: `pip install Pillow`
2. Run: `python asset_inspector.py`

## Usage

1. **Prepare your workspace**:
   - Create a `Place2DAssetsHere` folder in the same directory as the script
   - Place your PNG assets inside the `Place2DAssetsHere` folder (can include subfolders)
   - Create a `banned_colors.json` configuration file in the main directory

2. **JSON Configuration**: Create a file named `config.json` with your configuration:
   
   Full configuration:
   ```json
   {
     "2DAssetPath": "Place2DAssetsHere",
     "MaxImageSize": 8192,
     "PowerOf2Checking": true,
     "BannedColors": ["#000000", "#FF0000"]
   }
   ```
   
   Minimal configuration (backward compatible):
   ```json
   { "BannedColors": ["#000000", "#FF0000"] }
   ```

3. **Run the tool**:
   - Use the launcher scripts or run manually
   - The tool will process all PNG files in the directory

## Output

The tool creates:

- **ViolatingAssets/ folder**: Contains processed images with preserved folder structure
  - Images with banned colors replaced
  - Tiled images for non-power-of-2 dimensions (using tile.png pattern)
  - Clean copies of compliant images
- **FaultyAssets.log**: Detailed report with:
  - Banned colors detected section
  - Invalid dimensions section  
  - Wrong format section
  - Summary statistics

## Example Log Output

```
=== BANNED COLORS DETECTED ===
image1.png: 45 pixels edited
image2.png: 12 pixels edited

=== INVALID DIMENSIONS ===
image3.png: INVALID_DIMENSIONS

=== WRONG FORMAT ===
asset.jpg: Not a PNG file

=== SUMMARY ===
Total images processed: 15
Images with banned colors: 2
Images with invalid dimensions: 1
Wrong format files: 1
```

## Supported Image Formats

- **Input**: PNG files only
- **Output**: PNG files with optimization

## Technical Details

- **Power-of-2 Check**: Validates dimensions like 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, etc.
- **Color Matching**: Exact RGB color matching (no tolerance)
- **Pixel Processing**: Processes images pixel by pixel for maximum accuracy
- **Error Handling**: Graceful handling of corrupt images and missing files

## File Structure

```
2D_Asset_Inspector/
├── Place2DAssetsHere/    # User places PNG assets here (including subfolders)
├── ViolatingAssets/      # Processed images saved here (preserves folder structure)
├── asset_inspector.py    # Main Python script
├── banned_colors.json    # Configuration file for banned colors
├── tile.png             # Pattern for invalid dimension images (optional)
├── requirements.txt      # Python dependencies
├── run.bat              # Windows launcher
├── run.sh               # Linux/macOS launcher
├── README.md            # This documentation
└── FaultyAssets.log     # Generated log file (after processing)
```

## Troubleshooting

- **Python not found**: Install Python from [python.org](https://python.org)
- **Pillow installation fails**: Try `pip install --upgrade pip` first
- **No output**: Verify the script is in the same directory as images and JSON config
- **JSON parsing errors**: Check JSON file format and syntax

## Command Line Usage

You can also run the tool directly:

```bash
python asset_inspector.py
```

The script will automatically:
1. Find JSON configuration files
2. Process all PNG images
3. Create output directory and log file

## License

This tool is provided as-is for educational and development purposes.
