# main.py
import os
import asyncio
from moviepy.editor import VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip, concatenate_videoclips
from moviepy.config import change_settings
from protocol import create_title_screen, mark_story_used
from reddit import fetch_one_random_post
from ai import review_story_gemini, split_text, synthesize_speech

BACKGROUND_VIDEO = "background.mp4"
OUTPUT_DIR = "output"
OUTPUT_VIDEO_DIR = "withoutsubtitle"

IMAGEMAGICK_BINARY = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
change_settings({"IMAGEMAGICK_BINARY": IMAGEMAGICK_BINARY})

os.makedirs(OUTPUT_VIDEO_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def create_video_for_chunk(chunk_text: str, audio_path: str, chunk_index: str, title_image_path: str) -> str:
    with VideoFileClip(BACKGROUND_VIDEO) as bg_clip, AudioFileClip(audio_path) as audio_clip:
        duration_needed = audio_clip.duration
        repeats = int(duration_needed // bg_clip.duration) + 1
        bg_extended = concatenate_videoclips([bg_clip] * repeats).subclip(0, duration_needed)
        bg_with_audio = bg_extended.set_audio(audio_clip)

        intro = (ImageClip(title_image_path)
                 .set_duration(min(3, duration_needed))
                 .resize(height=int(bg_with_audio.h * 0.4))
                 .set_position("center"))

        final = CompositeVideoClip([bg_with_audio, intro.set_start(0)]).set_duration(duration_needed)
        output_path = os.path.join(OUTPUT_VIDEO_DIR, f"video_{chunk_index}.mp4")
        final.write_videofile(
            output_path,
            fps=24,
            audio_codec='aac',
            codec="libx264",
            temp_audiofile=os.path.join(OUTPUT_DIR, f"tmp_{chunk_index}.m4a"),
            remove_temp=True,
            threads=4,
            verbose=True
        )
        print(f"[VIDEO] Created: {output_path}")
        return output_path

async def process_post(post: dict):
    print(f"[POST] Processing: {post['title'][:120]}")
    title_image_path = os.path.join(OUTPUT_DIR, f"title_{post['id']}.png")
    create_title_screen(post['title'], title_image_path)

    reviewed = review_story_gemini(post["content"])
    chunks = split_text(reviewed)

    if not chunks:
        return []

    loop = asyncio.get_running_loop()
    async def process_chunk(i, chunk):
        audio_file = os.path.join(OUTPUT_DIR, f"audio_{post['id']}_{i}.wav")
        await loop.run_in_executor(None, synthesize_speech, chunk, audio_file)
        return await loop.run_in_executor(None, create_video_for_chunk, chunk, audio_file, f"{post['id']}_part{i+1}", title_image_path)

    results = await asyncio.gather(*[process_chunk(i, chunk) for i, chunk in enumerate(chunks)])
    if results:
        mark_story_used(post["id"])
    return results

async def main():
    print("Fetching a random long-form trending post...")
    post = await fetch_one_random_post()
    if not post:
        print("No suitable story found right now.")
        return
    await process_post(post)
    print("Done. Check the 'output_videos' folder.")

if __name__ == "__main__":
    asyncio.run(main())
