import yt_dlp
import subprocess
import os
import cv2


vid_url = "https://www.youtube.com/watch?v=OfpEefjin5Q"
save_path = "downloads/"
def download_video_as_mp4(url: str, output_path: str = '.'):
    yt_dlp_options = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_path + '/%(title)s.%(ext)s',
        'merge_output_format': 'mp4',
        'writethumbnail': True,
        'postprocessors': [
            {
                'key': 'FFmpegMetadata',
            },
            {
                'key': 'EmbedThumbnail',
            },
        ],
    }
    
    with yt_dlp.YoutubeDL(yt_dlp_options) as ydl:
        ydl.download([url])

# Download the video
# download_video_as_mp4(url=vid_url, output_path=save_path)

# Download YouTube vid as .webm using command below
# yt-dlp --no-playlist --cookies-from-browser firefox --user-agent "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36" --throttled-rate 100K --sleep-requests 3 "https://www.youtube.com/watch?v=OfpEefjin5Q"

def convert_webm_to_mp4(input_file, output_file):
    """
    Converts a WEBM file to MP4 using FFmpeg.

    Args:
        input_file (str): Path to the input WEBM file.
        output_file (str): Path for the output MP4 file.
    """
    command = [
        'ffmpeg',
        '-i', input_file,
        '-c:v', 'libx264',  # Video codec
        '-c:a', 'aac',      # Audio codec
        '-movflags', 'faststart', # Optimizes for web playback
        output_file
    ]
    try:
        subprocess.run(command, check=True, capture_output=True)
        print(f"Successfully converted '{input_file}' to '{output_file}'")
    except subprocess.CalledProcessError as e:
        print(f"Error during conversion: {e}")
        print(f"STDOUT: {e.stdout.decode()}")
        print(f"STDERR: {e.stderr.decode()}")
    except FileNotFoundError:
        print("FFmpeg not found. Please ensure FFmpeg is installed and in your system's PATH.")

# Example usage:
# input_webm = "amazing_shots_cyberpunk.webm"
# output_mp4 = "amazing_shots_cyberpunk.mp4"
# convert_webm_to_mp4(input_webm, output_mp4)

def save_frame_range(
    video_path: str, 
    start_frame: int, 
    stop_frame: int, 
    step_frame: int,
    dir_path: str, 
    basename: str, 
    ext='png'):

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened(): return

    os.makedirs(dir_path, exist_ok=True)
    base_path = os.path.join(dir_path, basename)

    digit = len(str(int(cap.get(cv2.CAP_PROP_FRAME_COUNT))))
    num_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Total number of frames: {num_frames}")

    for n in range(start_frame, stop_frame, step_frame):
        cap.set(cv2.CAP_PROP_POS_FRAMES, n)
        ret, frame = cap.read()
        if ret: cv2.imwrite(f'{base_path}_{str(n).zfill(digit)}.{ext}', frame)
        else: return

video_path = 'amazing_shots_cyberpunk.mp4'
# save_frame_range(f"downloads/{video_path}", 100, 6242, 
#                 100, 'img/', f"{video_path.replace('.mp4','')}")

def get_video_metadata(video_path):
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return None

    # Get various properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
    codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
    duration_seconds = frame_count / fps if fps > 0 else 0

    # Release the VideoCapture object
    cap.release()

    metadata = {
        "width": width,
        "height": height,
        "fps": fps,
        "frame_count": frame_count,
        "codec": codec,
        "duration_seconds": duration_seconds
    }
    return metadata

# Example usage
metadata = get_video_metadata(f"downloads/{video_path}")

if metadata:
    print("Video Metadata:")
    for key, value in metadata.items():
        print(f"{key.replace('_', ' ').capitalize()}: {value}")

from tinytag import TinyTag

def extract_video_metadata(video_path: str):
    tag = TinyTag.get(video_path)
    
    metadata = {
        'title': tag.title,
        'artist': tag.artist,
        'album': tag.album,
        'year': tag.year,
        'comment': tag.comment,
        'duration': tag.duration,
        'bitrate': tag.bitrate,
        'samplerate': tag.samplerate,
        'channels': tag.channels
    }
    
    return metadata

# Example usage
video_path = 'downloads/amazing_shots_cyberpunk.mp4'
metadata = extract_video_metadata(video_path)

for key, value in metadata.items():
    if value is not None:
        print(f"{key}: {value}")