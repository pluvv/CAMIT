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
