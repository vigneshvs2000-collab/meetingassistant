# MeetingMate AI — Desktop Meeting Assistant

A Python desktop application that records microphone meetings, transcribes audio/video, analyses discussions, extracts decisions and action items, stores meeting history locally, answers transcript questions (with an optional OpenAI API key), and exports PDF reports.

## Features

- Microphone recording to WAV
- Import audio: WAV, MP3, M4A, FLAC, OGG
- Import video: MP4, MOV, MKV, AVI (audio extracted with FFmpeg)
- Speech-to-text with Faster-Whisper (runs locally after model download)
- Automatic language detection for supported Whisper languages
- Meeting summary, decision and action-item extraction
- Optional enhanced AI analysis and transcript Q&A using OpenAI
- Local SQLite meeting history
- PDF report export
- Timestamped transcript segments

## Requirements

- Python 3.10 or newer
- Windows, macOS or Linux
- Microphone for live recording
- Internet connection on first run to download the Whisper model
- FFmpeg for video-file support
- Optional OpenAI API key for stronger summaries and conversational Q&A

## Install

Open a terminal in this folder.

### Windows

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If microphone access is blocked, allow desktop microphone access in Windows Privacy settings.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

On Linux, sounddevice may require PortAudio system libraries. Install your distribution's PortAudio package if pip reports a PortAudio error.

## Optional: enable enhanced AI

Set an OpenAI API key in your environment before launching the app.

Windows PowerShell (current terminal only):
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
python main.py
```

macOS / Linux:
```bash
export OPENAI_API_KEY="your_api_key_here"
python main.py
```

You can optionally set `OPENAI_MODEL` (default `gpt-4o-mini`). API usage may incur charges. The key is read from the environment and is not stored in the project.

Without the API key, the app still transcribes locally and generates a basic extractive summary. Transcript Q&A requires the optional API key.

## Video support

Install FFmpeg and ensure `ffmpeg` is available on PATH:
- Windows: install FFmpeg and add its `bin` folder to PATH.
- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt install ffmpeg`

## Data and privacy

Meeting audio, transcript history and reports are stored locally:
- Database: `~/.meetingmate_ai/meetingmate.sqlite3`
- Recordings: `~/.meetingmate_ai/recordings/`
- PDF reports: `~/.meetingmate_ai/reports/`

The app does not upload audio to OpenAI. Faster-Whisper processes audio locally. If an OpenAI key is configured, transcript text (not the original audio) is sent to the configured model for enhanced analysis and Q&A. Obtain consent from participants before recording and follow applicable workplace, school and privacy rules.

## Current limitations

- Speaker diarisation (reliably identifying which named person spoke) is not implemented in this starter release. The transcript includes timestamps, but speaker names must be added manually.
- Task owner and deadline extraction is best-effort and must be reviewed; the app is instructed not to invent missing details when AI enhancement is enabled.
- Live recording captures the selected microphone input, not system/meeting-app audio. For Zoom/Teams/Meet audio, select an appropriate loopback/virtual audio input in your operating system or upload the meeting recording.
- The local fallback summary is extractive, not a full semantic AI summary.
- The UI is a functional starter application; packaging into a signed installer is a separate deployment step.

## Run

```bash
python main.py
```
