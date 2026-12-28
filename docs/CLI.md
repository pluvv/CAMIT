# CAMIT command-line interface

Install the package in an activated virtual environment:

```powershell
pip install -e ".[dev,text]"
```

Index one or more folders:

```powershell
camit-cli index "$HOME\Documents" "$HOME\Projects" --exclude "$HOME\Documents\Private"
```

Search indexed content:

```powershell
camit-cli search "design architecture"
camit-cli status
camit-cli duplicates
```

Create and restore a SQLite index backup:

```powershell
camit-cli backup ".\camit-backup.sqlite3"
camit-cli restore ".\camit-backup.sqlite3"
```

Use `--database "C:\path\to\camit.sqlite3"` on any command to select a non-default index. The default index lives in the current Windows user's application-data directory.

The CLI and desktop app use the same indexing and search services. The CLI does not start the desktop UI and is useful for scripting and automated tests.

Watch a folder for new or modified files (polling; stop with Ctrl+C):

```powershell
camit-cli watch "$HOME\Documents" --interval 10
```

Search can be narrowed by file extension or a path fragment:

```powershell
camit-cli search "architecture" --extension md --path-contains Projects
```

Index a single image or sample video frames with a local CLIP model already stored on disk:

```powershell
camit-cli index-image ".\photos\sample.jpg" --model ".\models\clip"
camit-cli index-video ".\recordings\demo.mp4" --model ".\models\clip" --interval 8
camit-cli search-media "a person standing beside a car" --model ".\models\clip"
```

Transcribe audio with a local faster-whisper model directory:

```powershell
pip install -e ".[audio]"
camit-cli transcribe ".\recordings\meeting.wav" --model ".\models\whisper" --language en
camit-cli search "project deadline"
```

The image/video commands require optional media dependencies and a compatible local CLIP model. Audio transcription requires the optional `audio` extra and a compatible local Whisper model. CAMIT does not download model weights in these workflows.
