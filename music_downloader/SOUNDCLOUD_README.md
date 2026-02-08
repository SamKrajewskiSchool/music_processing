# SoundCloud Playlist Downloader

Download playlists, albums, tracks, and user content from SoundCloud with high quality and metadata preservation.

## Features

- **Download playlists and albums** with organized folder structure
- **Download user tracks and likes** from any profile
- **High-quality audio** with original file support
- **Automatic metadata tagging** (artist, title, album art, etc.)
- **Download archive** to avoid re-downloading tracks
- **Sync mode** to keep playlists updated
- **Flexible naming** with custom format strings
- Supports multiple audio formats

## Installation

### 1. Install Python dependencies

```bash
pip install -r soundcloud_requirements.txt
```

Or install manually:

```bash
pip install scdl mutagen requests
```

### 2. Authentication (Recommended)

Some SoundCloud content requires authentication. To set up:

```bash
# Option 1: Automatic (will prompt for login)
scdl -l https://soundcloud.com/any-url

# Option 2: Manual (get auth token from browser)
scdl --auth-token YOUR_AUTH_TOKEN_HERE
```

**How to get your auth token:**
1. Open SoundCloud in your browser and log in
2. Open Developer Tools (F12)
3. Go to Network tab
4. Refresh the page
5. Look for any request and find the `Authorization` header
6. Copy the token after "OAuth "

## Usage

### Basic Examples

```bash
# Download a playlist
python soundcloud_downloader.py https://soundcloud.com/user/sets/playlist-name

# Download to specific folder
python soundcloud_downloader.py <url> -o my_music

# Download only first 10 tracks
python soundcloud_downloader.py <url> --limit 10

# Check authentication status
python soundcloud_downloader.py --check-auth <url>
```

### Download User Content

```bash
# Download all user's tracks
python soundcloud_downloader.py https://soundcloud.com/username --all

# Download user's liked tracks
python soundcloud_downloader.py https://soundcloud.com/username --likes

# Download user's likes to specific folder
python soundcloud_downloader.py https://soundcloud.com/username --likes -o likes_folder
```

### Advanced Options

```bash
# Keep playlist synced (removes tracks no longer in playlist)
python soundcloud_downloader.py <url> --sync

# Use download archive to skip already downloaded tracks
python soundcloud_downloader.py <url> --archive downloaded.txt

# Custom filename format
python soundcloud_downloader.py <url> --name-format "{artist}/{title}"

# Download without metadata tags
python soundcloud_downloader.py <url> --no-metadata

# Standard quality MP3 instead of original
python soundcloud_downloader.py <url> -q sq
```

## Command-Line Options

```
positional arguments:
  url                   SoundCloud URL (playlist, album, track, or user)

optional arguments:
  -h, --help            Show help message
  -o, --output-dir DIR  Output directory (default: downloads)
  -q, --quality QUALITY Quality: original, hq, sq (default: original)
  --limit N             Limit number of tracks to download
  --archive FILE        Track downloaded files to avoid duplicates
  --name-format FORMAT  Custom filename format
  --no-metadata         Don't add metadata tags
  --sync                Remove tracks not in playlist
  --likes               Download user's liked tracks
  --all                 Download all tracks from user
  --check-auth          Check authentication status
```

## Quality Options

| Quality | Description |
|---------|-------------|
| `original` | Original uploaded file with artwork (best) |
| `hq` | High quality MP3 (320kbps) |
| `sq` | Standard quality MP3 (128kbps) |

## Filename Format Variables

You can customize how files are named using these variables:

- `{title}` - Track title
- `{artist}` - Artist name
- `{album}` - Album name
- `{tracknum}` - Track number
- `{playlist[title]}` - Playlist name
- `{genre}` - Genre
- `{date}` - Upload date

**Examples:**

```bash
# Default format
--name-format "{playlist[title]}/{tracknum:02d} - {artist} - {title}"
# Output: My Playlist/01 - Artist Name - Track Name.mp3

# Simple format
--name-format "{artist} - {title}"
# Output: Artist Name - Track Name.mp3

# Organized by artist
--name-format "{artist}/{playlist[title]}/{title}"
# Output: Artist Name/My Playlist/Track Name.mp3
```

## Supported URL Types

The script works with various SoundCloud URLs:

- **Playlist:** `https://soundcloud.com/user/sets/playlist-name`
- **Album:** `https://soundcloud.com/user/sets/album-name`
- **Single track:** `https://soundcloud.com/user/track-name`
- **User profile:** `https://soundcloud.com/username`
- **User likes:** `https://soundcloud.com/username` (with `--likes` flag)

## Advanced Usage Examples

### Example 1: Download and organize by artist

```bash
python soundcloud_downloader.py \
  https://soundcloud.com/user/sets/playlist \
  -o music \
  --name-format "{artist}/{title}"
```

### Example 2: Keep a playlist synced

```bash
# First download
python soundcloud_downloader.py <url> -o my_playlist --archive archive.txt

# Update (downloads new tracks, removes deleted ones)
python soundcloud_downloader.py <url> -o my_playlist --archive archive.txt --sync
```

### Example 3: Batch download multiple playlists

```bash
#!/bin/bash
# save as download_playlists.sh

playlists=(
  "https://soundcloud.com/user/sets/playlist1"
  "https://soundcloud.com/user/sets/playlist2"
  "https://soundcloud.com/user/sets/playlist3"
)

for playlist in "${playlists[@]}"; do
  python soundcloud_downloader.py "$playlist" -o music/
done
```

### Example 4: Download user's entire library

```bash
# Download all tracks
python soundcloud_downloader.py https://soundcloud.com/username --all -o user_tracks

# Download all likes
python soundcloud_downloader.py https://soundcloud.com/username --likes -o user_likes
```

## Troubleshooting

### Authentication Issues

If downloads fail with authentication errors:

```bash
# Check current auth status
python soundcloud_downloader.py --check-auth https://soundcloud.com/any-url

# Reconfigure authentication
scdl --auth-token YOUR_NEW_TOKEN
```

### Download Failures

- **"Track not found"**: The track may be private or deleted
- **"Unauthorized"**: You need to authenticate (see Authentication section)
- **Rate limiting**: Wait a few minutes and try again
- **Geo-restrictions**: Some content may be region-locked

### Slow Downloads

- SoundCloud may throttle download speeds
- Consider using `--limit` to download in batches
- Check your internet connection

### File Organization

If files aren't organized as expected:
- Use `--name-format` to customize the structure
- Check that the playlist has proper metadata
- Some user-uploaded content may have incomplete metadata

## Legal Notice

**Important:** Only download content you have permission to download. Respect artists' rights and SoundCloud's Terms of Service. This tool is for personal use with content you own or have permission to download.

- Don't distribute copyrighted content without permission
- Support artists by using official streaming services
- Use for backup purposes of your own content or legally obtained music

## Technical Details

This script uses:
- **scdl** (SoundCloud Downloader) - The underlying download engine
- **mutagen** - For metadata tagging
- **requests** - For HTTP requests

The script wraps `scdl` with a user-friendly Python interface and adds additional features like better error handling, progress reporting, and flexible configuration.

## Credits

- **scdl** by flyingrub and contributors
- Built on top of the SoundCloud API

## Alternatives

If you need additional features, check out:
- **youtube-dl** / **yt-dlp**: Also supports SoundCloud with extensive options
- **scdl CLI**: Use scdl directly for more advanced features
