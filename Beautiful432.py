from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

from pydub import AudioSegment


# ============================
# Locate FFmpeg next to this program
# ============================

BASE_DIR = Path(__file__).resolve().parent

ffmpeg_path = BASE_DIR / "ffmpeg.exe"
ffprobe_path = BASE_DIR / "ffprobe.exe"

if ffmpeg_path.exists():
    AudioSegment.converter = str(ffmpeg_path)

if ffprobe_path.exists():
    AudioSegment.ffprobe = str(ffprobe_path)




TARGET_SAMPLE_RATE = 43200
SUPPORTED_TYPES = [
    ("Music files", "*.mp3 *.mp4 *.m4a *.wav *.flac *.aac *.ogg *.wma"),
    ("All files", "*.*"),
]


def convert_one_music_file() -> None:
    """Choose one music file and save it as a 43.2 kHz WAV file."""

    input_path_text = filedialog.askopenfilename(
        title="Choose one music file",
        filetypes=SUPPORTED_TYPES,
    )

    if not input_path_text:
        return

    input_path = Path(input_path_text)

    suggested_name = f"{input_path.stem}_43200.wav"

    output_path_text = filedialog.asksaveasfilename(
        title="Save the converted WAV file",
        defaultextension=".wav",
        initialfile=suggested_name,
        filetypes=[("WAV file", "*.wav")],
    )

    if not output_path_text:
        return

    output_path = Path(output_path_text)

    try:
        status_label.config(text="Converting...")
        convert_button.config(state="disabled")
        root.update_idletasks()

        audio = AudioSegment.from_file(input_path)
        original_sample_rate = audio.frame_rate

        # Keep the decoded PCM sample sequence unchanged.
        # Only reinterpret the same samples at 43,200 samples per second.
        converted_audio = audio._spawn(
            audio.raw_data,
            overrides={"frame_rate": TARGET_SAMPLE_RATE},
        )

        converted_audio.export(
            output_path,
            format="wav",
            parameters=["-acodec", "pcm_s16le"],
        )

        status_label.config(text="Finished")
        messagebox.showinfo(
            "Finished",
            "Conversion completed successfully.\n\n"
            f"Original sample rate: {original_sample_rate} Hz\n"
            f"New sample rate: {TARGET_SAMPLE_RATE} Hz\n\n"
            f"Saved to:\n{output_path}",
        )

    except Exception as error:
        status_label.config(text="Conversion failed")
        messagebox.showerror(
            "Conversion failed",
            "The music file could not be converted.\n\n"
            "Please make sure FFmpeg is installed and available.\n\n"
            f"Error:\n{error}",
        )

    finally:
        convert_button.config(state="normal")


root = tk.Tk()
root.title("Beautiful432")
root.geometry("480x260")
root.resizable(False, False)

title_label = tk.Label(
    root,
    text="Beautiful Music Converter",
    font=("Segoe UI", 18, "bold"),
)
title_label.pack(pady=(32, 8))

description_label = tk.Label(
    root,
    text="Choose one MP3 or MP4 music file\nand save it as a 43.2 kHz WAV file.",
    font=("Segoe UI", 11),
    justify="center",
)
description_label.pack(pady=(0, 22))

convert_button = tk.Button(
    root,
    text="Choose Music and Convert",
    font=("Segoe UI", 12),
    width=25,
    height=2,
    command=convert_one_music_file,
)
convert_button.pack()

status_label = tk.Label(
    root,
    text="Ready",
    font=("Segoe UI", 10),
)
status_label.pack(pady=16)

root.mainloop()