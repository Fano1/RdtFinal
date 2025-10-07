import subprocess
import whisper
import os
import sys

def run_python_script(script_path: str) -> None:
    subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            check=True
        )

def extract_audio(video_path, audio_path="temp_audio.wav"):
    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-q:a", "0",
        "-map", "a",
        audio_path
    ]
    subprocess.run(cmd, check=True)
    return audio_path

def transcribe_audio(audio_path, model_size="base", language="en"):
    model = whisper.load_model(model_size, device="cuda")
    result = model.transcribe(audio_path, language=language, task="transcribe")
    
    srt_path = os.path.splitext(audio_path)[0] + ".srt"
    
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(result['segments']):
            start = segment['start']
            end = segment['end']
            text = segment['text'].strip()
            f.write(f"{i+1}\n")
            f.write(f"{format_time(start)} --> {format_time(end)}\n")
            f.write(f"{text}\n\n")
    
    return srt_path

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def burn_subtitles(video_path, srt_path, output_path):
    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vf", f"subtitles={srt_path}",
        output_path
    ]
    subprocess.run(cmd, check=True)

def batch_subtitle(folder_path, model_size="base", language="en"):
    supported_ext = (".mp4", ".mkv", ".mov", ".avi", ".flv")
    
    folder_pathr = "finalVideo"
    for file in os.listdir(folder_path):
        if file.lower().endswith(supported_ext):
            video_path = os.path.join(folder_path, file)
            print(f"\nProcessing '{file}'...")
            
            # Extract audio
            audio_file = extract_audio(video_path, audio_path="temp_audio.wav")
            
            # Transcribe
            srt_file = transcribe_audio(audio_file, model_size=model_size, language=language)
            
            # Burn subtitles
            name, ext = os.path.splitext(file)
            output_video = os.path.join(folder_pathr, f"{name}_subtitled{ext}")
            burn_subtitles(video_path, srt_file, output_video)
            
            print(f"Subtitled video created: {output_video}")
            
            # Clean up temp audio
            os.remove(audio_file)

if __name__ == "__main__":
    folder = "withoutsubtitle"
    os.makedirs(folder, exist_ok=True)
    batch_subtitle(folder)
    print("\nAll done! Your videos now have permanent subtitles.")
