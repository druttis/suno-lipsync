# Suno Lip Sync for Codex

Generate a Rhubarb JSON file for each vocal track in a Suno export. Each file tells your animation which mouth shape to show and when. FFmpeg and Rhubarb process the audio locally. You can also [run the script without Codex](#run-without-codex).

## Install the tools

1. Install [Python 3.10 or later](https://www.python.org/downloads/) and [FFmpeg](https://ffmpeg.org/download.html). On Windows, you can install FFmpeg with `winget install Gyan.FFmpeg`.
2. Download [Rhubarb Lip Sync 1.14.0](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0) for your operating system. Extract the entire archive and keep the `res` folder next to the executable.
3. Make sure Python is on your `PATH`. For FFmpeg and Rhubarb, add their directories to `PATH` or set the `FFMPEG` and `RHUBARB` environment variables to the full paths of the executables.

   For example, in Windows PowerShell, adjust these paths to match your installation before running the commands.

   ```powershell
   [Environment]::SetEnvironmentVariable("RHUBARB", "C:\Tools\Rhubarb\rhubarb.exe", "User")
   [Environment]::SetEnvironmentVariable("FFMPEG", "C:\Tools\ffmpeg\bin\ffmpeg.exe", "User")
   ```

Open a new terminal after changing environment variables. No additional Python packages or Java project are required.

## Install the skill for all your Codex projects

Ask Codex to install the skill with this prompt.

> Use $skill-installer to install https://github.com/druttis/suno-lipsync/tree/main/skills/suno-lipsync in my personal Codex skills directory.

To install manually, [download the ZIP](https://github.com/druttis/suno-lipsync/archive/refs/heads/main.zip), extract it, and copy the entire `skills/suno-lipsync` folder to `~/.codex/skills/suno-lipsync`. On Windows, check that `%USERPROFILE%\.codex\skills\suno-lipsync\SKILL.md` exists. If you set `CODEX_HOME`, use the `skills` directory under that location.

Restart Codex to load the skill and any new environment variables.

## Generate lip sync for a song

Keep one song per folder. You can leave the individual tracks (stems) inside a ZIP archive alongside the full mix.

```text
My Song/
  My Song.mp3
  stems.zip
    01 Vocals.mp3
    02 Backing Vocals.mp3
```

You can also provide extracted tracks, a ZIP archive, or a single audio file. The script ignores `lyrics.txt` and `styles.txt`. Use isolated vocals when possible because instruments in a full mix can trigger extra mouth movements.

Ask Codex in your own words, for example:

> Generate lip sync for the song in the "My Song" folder.

If several vocal tracks are available and you haven't specified which to use, Codex asks you to choose. Select both to animate the lead and backing singers separately.

## Find and use the results

The script creates a `lipsync/` folder inside the input folder or next to the input file. For the example above, selecting both vocal tracks produces two files.

```text
My Song/lipsync/
  02-01 Vocals.json
  03-02 Backing Vocals.json
```

The first number is the script's track number. The rest comes from the original filename. Existing files are never overwritten.

- Each entry in `mouthCues` gives the `start` and `end` times in seconds and a mouth shape in `value`. A value of `X` means rest. If the script reports `REST ONLY`, it detected no active mouth shapes.
- Timing starts at the beginning of each track, including any leading silence. To sync with the full mix, export all tracks from the same starting point. Check sustained notes and overlapping voices for timing issues.
- For tracks inside a ZIP archive, `metadata.soundFile` identifies the archive and the path inside it, such as `stems.zip!/01 Vocals.mp3`.

## Run without Codex

From the repository root, list the available tracks. Replace `"My Song"` with the path to your folder or file. Use `python3` if that's the command for Python on your system.

```sh
python skills/suno-lipsync/scripts/lipsync.py "My Song"
```

Use the numbers from the listing, including when you provide a single file. In the example above, track 1 is the full mix and tracks 2 and 3 are the vocals.

```sh
python skills/suno-lipsync/scripts/lipsync.py "My Song" --tracks 2 3
```

To repeat the analysis and keep earlier results, append `--output "My Song/lipsync-v2"` to the command.
