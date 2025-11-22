# YT-vid-DL-edit

A collection of Python scripts for downloading and processing YouTube videos and audio.

## Python Files

### extract_audio.py
Downloads YouTube videos and extracts them as high-quality MP3 files with embedded metadata and thumbnails. Uses `yt-dlp` for downloading and `tinytag` for reading audio metadata (title, artist, genre, bitrate, duration, etc.).

### extract_video.py
Provides multiple video processing utilities:
- **Download videos**: Downloads YouTube videos as MP4 files with best quality video/audio streams
- **Format conversion**: Converts WEBM files to MP4 format using FFmpeg
- **Frame extraction**: Extracts frame ranges from videos and saves them as images
- **Metadata extraction**: Reads video metadata (resolution, FPS, frame count, codec, duration) using both OpenCV and tinytag

### scene_detection.py
Analyzes videos to detect scene changes and key moments:
- **Scene detection**: Identifies visual transitions using content-aware algorithms
- **Audio silence detection**: Finds quiet periods that indicate natural breaks
- **Thumbnail generation**: Saves preview images from the middle of each detected scene
- **Chapter markers**: Exports YouTube-style chapter timestamps for easy video navigation
- **Multiple output formats**: JSON (detailed analysis) and TXT (YouTube-ready chapters)

## Dependencies

### Python packages
Install with: `pip install -r requirements.txt`
- `yt-dlp`: YouTube video/audio downloader
- `tinytag`: Audio/video metadata reader
- `opencv-python` (cv2): Video processing and frame extraction
- `scenedetect`: Scene detection and content analysis
- `pydub`: Audio manipulation and silence detection

### System dependencies
- `ffmpeg`: Required for audio/video conversion. Install separately:
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)
