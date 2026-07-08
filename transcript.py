import os
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp
import whisper

# ---------- Helpers ----------

def get_video_id(url):
    """Extract video ID from various YouTube URL formats."""
    parsed = urlparse(url)
    if parsed.hostname == "youtu.be":
        return parsed.path[1:]
    if parsed.hostname and "youtube.com" in parsed.hostname:
        return parse_qs(parsed.query).get("v", [None])[0]
    return None

# ---------- Path A: Captions ----------

def get_transcript_from_captions(url):
    video_id = get_video_id(url)
    if not video_id:
        raise ValueError("Could not extract video ID from URL")
    
    transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
    full_text = " ".join(entry["text"] for entry in transcript_list)
    return full_text

# ---------- Path B: Whisper fallback ----------

def download_audio(url, output_path="audio.mp3"):
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "audio.%(ext)s",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
        }],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return output_path

def transcribe_with_whisper(audio_path):
    model = whisper.load_model("base")
    result = model.transcribe(audio_path)
    return result["text"]

def get_transcript_from_audio(url):
    audio_path = download_audio(url)
    text = transcribe_with_whisper(audio_path)
    os.remove(audio_path)  # clean up
    return text

# ---------- Main entry point ----------

def get_transcript(url):
    """Try captions first, fall back to Whisper."""
    try:
        print("Trying YouTube captions...")
        return get_transcript_from_captions(url)
    except Exception as e:
        print(f"Captions unavailable ({e}). Falling back to Whisper...")
        return get_transcript_from_audio(url)

# ---------- Test ----------

if __name__ == "__main__":
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
   # text = get_transcript(url)
    text = get_transcript_from_audio(url)
    print(text[:500])