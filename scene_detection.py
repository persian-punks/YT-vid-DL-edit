import os
import json
from datetime import timedelta
from scenedetect import detect, ContentDetector, AdaptiveDetector
import cv2
from pydub import AudioSegment
from pydub.silence import detect_silence


def format_timestamp(seconds):
    """Convert seconds to HH:MM:SS format."""
    return str(timedelta(seconds=int(seconds)))


def detect_scenes(video_path, threshold=27.0, min_scene_len=15):
    """
    Detect scene changes in a video using content-aware detection.
    
    Args:
        video_path: Path to the video file
        threshold: Sensitivity of scene detection (lower = more sensitive)
        min_scene_len: Minimum scene length in frames
    
    Returns:
        List of tuples with (start_time, end_time) for each scene
    """
    print(f"Detecting scenes in {video_path}...")
    
    # Use ContentDetector for general scene changes
    scenes = detect(video_path, ContentDetector(threshold=threshold, min_scene_len=min_scene_len))
    
    print(f"Found {len(scenes)} scenes")
    return scenes


def detect_audio_silences(video_path, min_silence_len=1000, silence_thresh=-40):
    """
    Detect silent periods in the video's audio track.
    
    Args:
        video_path: Path to the video file
        min_silence_len: Minimum length of silence in milliseconds
        silence_thresh: Silence threshold in dBFS (more negative = quieter)
    
    Returns:
        List of tuples with (start_ms, end_ms) for each silence period
    """
    print(f"Analyzing audio for silence detection...")
    
    try:
        # Extract audio from video
        audio = AudioSegment.from_file(video_path)
        
        # Detect silence
        silences = detect_silence(
            audio,
            min_silence_len=min_silence_len,
            silence_thresh=silence_thresh
        )
        
        # Convert to seconds
        silences_sec = [(start/1000, end/1000) for start, end in silences]
        
        print(f"Found {len(silences_sec)} silent periods")
        return silences_sec
    except Exception as e:
        print(f"Error detecting audio silences: {e}")
        return []


def save_scene_thumbnails(video_path, scenes, output_dir="scene_thumbnails"):
    """
    Save thumbnail images for each detected scene.
    
    Args:
        video_path: Path to the video file
        scenes: List of scene tuples from detect_scenes()
        output_dir: Directory to save thumbnails
    """
    print(f"Saving scene thumbnails to {output_dir}...")
    
    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print("Error: Could not open video file")
        return
    
    for i, (start_time, end_time) in enumerate(scenes):
        # Seek to middle of scene
        mid_time = (start_time.get_seconds() + end_time.get_seconds()) / 2
        cap.set(cv2.CAP_PROP_POS_MSEC, mid_time * 1000)
        
        ret, frame = cap.read()
        if ret:
            thumbnail_path = os.path.join(output_dir, f"scene_{i:03d}_{format_timestamp(mid_time).replace(':', '-')}.jpg")
            cv2.imwrite(thumbnail_path, frame)
    
    cap.release()
    print(f"Saved {len(scenes)} thumbnails")


def generate_chapter_markers(scenes, silences=None, video_name="Video"):
    """
    Generate chapter markers combining scene and silence detection.
    
    Args:
        scenes: List of scene tuples
        silences: Optional list of silence tuples
        video_name: Name of the video for chapter titles
    
    Returns:
        List of chapter dictionaries
    """
    chapters = []
    
    for i, (start_time, end_time) in enumerate(scenes):
        start_sec = start_time.get_seconds()
        end_sec = end_time.get_seconds()
        duration = end_sec - start_sec
        
        chapter = {
            "index": i + 1,
            "start_time": format_timestamp(start_sec),
            "end_time": format_timestamp(end_sec),
            "start_seconds": start_sec,
            "end_seconds": end_sec,
            "duration": f"{duration:.1f}s",
            "title": f"Scene {i + 1}"
        }
        
        chapters.append(chapter)
    
    return chapters


def export_results(chapters, output_path="scene_analysis.json", video_name="Video"):
    """
    Export scene detection results to JSON and text formats.
    
    Args:
        chapters: List of chapter dictionaries
        output_path: Path for JSON output
        video_name: Name of the video
    """
    # Save as JSON
    output_data = {
        "video_name": video_name,
        "total_scenes": len(chapters),
        "chapters": chapters
    }
    
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)
    print(f"Saved scene analysis to {output_path}")
    
    # Save as YouTube-style chapters
    txt_path = output_path.replace('.json', '_youtube_chapters.txt')
    with open(txt_path, 'w') as f:
        f.write(f"Chapters for {video_name}\n")
        f.write("=" * 50 + "\n\n")
        for chapter in chapters:
            f.write(f"{chapter['start_time']} - {chapter['title']}\n")
    print(f"Saved YouTube chapters to {txt_path}")
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"Scene Detection Summary for {video_name}")
    print("=" * 50)
    for chapter in chapters:
        print(f"{chapter['start_time']} - {chapter['end_time']} | {chapter['title']} ({chapter['duration']})")
    print("=" * 50 + "\n")


def analyze_video(video_path, save_thumbnails=True, detect_audio=True):
    """
    Complete scene analysis of a video file.
    
    Args:
        video_path: Path to the video file
        save_thumbnails: Whether to save scene thumbnails
        detect_audio: Whether to perform audio silence detection
    """
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}")
        return
    
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    
    print(f"\n{'=' * 60}")
    print(f"Starting scene analysis for: {video_name}")
    print(f"{'=' * 60}\n")
    
    # Detect scenes
    scenes = detect_scenes(video_path)
    
    # Detect audio silences (optional)
    silences = None
    if detect_audio:
        silences = detect_audio_silences(video_path)
    
    # Generate chapter markers
    chapters = generate_chapter_markers(scenes, silences, video_name)
    
    # Save thumbnails (optional)
    if save_thumbnails and scenes:
        thumbnail_dir = f"scene_thumbnails/{video_name}"
        save_scene_thumbnails(video_path, scenes, thumbnail_dir)
    
    # Export results
    output_json = f"scene_analysis_{video_name}.json"
    export_results(chapters, output_json, video_name)
    
    print(f"\n✓ Scene analysis complete!")
    print(f"  - Found {len(scenes)} scenes")
    if silences:
        print(f"  - Found {len(silences)} silent periods")
    if save_thumbnails:
        print(f"  - Saved thumbnails to scene_thumbnails/{video_name}/")
    print(f"  - Results saved to {output_json}")


if __name__ == "__main__":
    # Analyze the video in downloads directory
    video_path = "downloads/amazing_shots_cyberpunk.mp4"
    
    # Run complete analysis
    analyze_video(
        video_path,
        save_thumbnails=True,
        detect_audio=True
    )
