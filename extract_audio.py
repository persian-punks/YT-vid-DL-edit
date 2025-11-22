import yt_dlp
from tinytag import TinyTag

# Path to save extracted mp3s
save_path = 'downloads/'
yt_url = 'https://www.youtube.com/watch?v=oPEi6RR7uoU'

# Download YouTube vid and convert to highest quality mp3.
def download_best_audio_as_mp3(url: str, path=str):
    yt_dlp_options = {
        'outtmpl': path + '/%(title)s.%(ext)s', 
        'writethumbnail': True,
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',  
                'preferredquality': '0', 
            },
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

# Call function with desired YouTube URL downloads save path
# download_best_audio_as_mp3(url=yt_url, path=save_path)

# Extract mp3 metadata
audio = TinyTag.get("downloads/Galantis - You (Psychic Type VIP Remix).mp3")

# Use the attributes
# and Display
print("Title:" + audio.title)
print("Artist: " + audio.artist)
print("Genre:" + str(audio.genre))
print("Year Released: " + audio.year)
print("Bitrate:" + str(audio.bitrate) + " kBits/s")
print("Composer: " + str(audio.composer))
print("Filesize: " + str(audio.filesize) + " bytes")
print("AlbumArtist: " + str(audio.albumartist))
print("Duration: " + str(audio.duration) + " seconds")
print("TrackTotal: " + str(audio.track_total))