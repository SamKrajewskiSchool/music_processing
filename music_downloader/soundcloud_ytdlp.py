#!/usr/bin/env python3
"""
SoundCloud Downloader using yt-dlp
Alternative implementation with more features and better compatibility
"""

import os
import sys
import argparse
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("Error: yt-dlp not installed.")
    print("Please install with: pip install yt-dlp")
    sys.exit(1)


def download_soundcloud(
    url,
    output_dir="downloads",
    quality="best",
    format_type="mp3",
    playlist=True,
    embed_thumbnail=True,
    embed_metadata=True,
    output_template=None,
    limit=None,
    archive_file=None,
    quiet=False
):
    """
    Download SoundCloud content using yt-dlp.
    
    Args:
        url: SoundCloud URL
        output_dir: Download directory
        quality: Audio quality (best, 320, 256, 192, 128)
        format_type: Output format (mp3, m4a, opus, wav, flac)
        playlist: Download entire playlist (True) or single video (False)
        embed_thumbnail: Embed album art
        embed_metadata: Add metadata tags
        output_template: Custom filename template
        limit: Maximum number of items to download
        archive_file: File to track downloaded items
        quiet: Suppress output
    """
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Default output template
    if output_template is None:
        output_template = "%(playlist)s/%(playlist_index)s - %(uploader)s - %(title)s.%(ext)s"
    
    # Build yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{output_dir}/{output_template}',
        'noplaylist': not playlist,
        'quiet': quiet,
        'no_warnings': quiet,
        'extract_flat': False,
    }
    
    # Audio quality and format
    quality_map = {
        'best': '0',
        '320': '320k',
        '256': '256k', 
        '192': '192k',
        '128': '128k'
    }
    
    audio_quality = quality_map.get(quality, '0')
    
    # Post-processing options
    postprocessors = [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': format_type,
        'preferredquality': audio_quality,
    }]
    
    if embed_metadata:
        postprocessors.append({
            'key': 'FFmpegMetadata',
            'add_metadata': True,
        })
    
    if embed_thumbnail:
        postprocessors.extend([
            {'key': 'EmbedThumbnail'},
        ])
        ydl_opts['writethumbnail'] = True
    
    ydl_opts['postprocessors'] = postprocessors
    
    # Playlist options
    if limit:
        ydl_opts['playlistend'] = limit
    
    # Archive file
    if archive_file:
        ydl_opts['download_archive'] = archive_file
    
    # Additional options for better SoundCloud support
    ydl_opts['extractor_args'] = {
        'soundcloud': {
            'client_id': None,  # Auto-detect
        }
    }
    
    # Progress hooks
    def progress_hook(d):
        if d['status'] == 'downloading':
            if 'total_bytes' in d:
                percent = d['downloaded_bytes'] / d['total_bytes'] * 100
                print(f"\rDownloading: {percent:.1f}%", end='', flush=True)
            elif '_percent_str' in d:
                print(f"\rDownloading: {d['_percent_str']}", end='', flush=True)
        elif d['status'] == 'finished':
            print(f"\rDownload complete: {d['filename']}")
    
    if not quiet:
        ydl_opts['progress_hooks'] = [progress_hook]
    
    # Download
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"Downloading from: {url}")
            print(f"Output directory: {output_dir}")
            print(f"Format: {format_type}, Quality: {quality}")
            print()
            
            info = ydl.extract_info(url, download=True)
            
            # Print summary
            if info:
                if 'entries' in info:
                    # Playlist
                    print(f"\n✓ Downloaded {len(info['entries'])} tracks")
                    print(f"Playlist: {info.get('title', 'Unknown')}")
                else:
                    # Single track
                    print(f"\n✓ Downloaded: {info.get('title', 'Unknown')}")
                    
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Download SoundCloud content using yt-dlp",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download playlist as MP3
  python soundcloud_ytdlp.py https://soundcloud.com/user/sets/playlist
  
  # Download as FLAC with best quality
  python soundcloud_ytdlp.py <url> -f flac -q best
  
  # Download single track only
  python soundcloud_ytdlp.py <url> --no-playlist
  
  # Custom output location
  python soundcloud_ytdlp.py <url> -o music/
  
  # Download with archive tracking
  python soundcloud_ytdlp.py <url> --archive downloaded.txt
  
  # Download first 10 tracks only
  python soundcloud_ytdlp.py <url> --limit 10
  
  # Custom filename format
  python soundcloud_ytdlp.py <url> -t "%(artist)s/%(title)s.%(ext)s"

Supported URLs:
  - Playlists: https://soundcloud.com/user/sets/playlist
  - Tracks: https://soundcloud.com/user/track-name
  - User pages: https://soundcloud.com/username/tracks
  - User likes: https://soundcloud.com/username/likes
        """
    )
    
    parser.add_argument(
        "url",
        help="SoundCloud URL (playlist, track, or user)"
    )
    
    parser.add_argument(
        "-o", "--output-dir",
        default="downloads",
        help="Output directory (default: downloads)"
    )
    
    parser.add_argument(
        "-f", "--format",
        choices=["mp3", "m4a", "opus", "wav", "flac"],
        default="mp3",
        help="Audio format (default: mp3)"
    )
    
    parser.add_argument(
        "-q", "--quality",
        choices=["best", "320", "256", "192", "128"],
        default="best",
        help="Audio quality in kbps (default: best)"
    )
    
    parser.add_argument(
        "--no-playlist",
        action="store_true",
        help="Download single track only, not entire playlist"
    )
    
    parser.add_argument(
        "--no-thumbnail",
        action="store_true",
        help="Don't embed album artwork"
    )
    
    parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Don't add metadata tags"
    )
    
    parser.add_argument(
        "-t", "--template",
        help="Custom output filename template"
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of playlist items to download"
    )
    
    parser.add_argument(
        "--archive",
        help="Download archive file to avoid re-downloading"
    )
    
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress output messages"
    )
    
    args = parser.parse_args()
    
    # Download
    try:
        success = download_soundcloud(
            args.url,
            args.output_dir,
            args.quality,
            args.format,
            not args.no_playlist,
            not args.no_thumbnail,
            not args.no_metadata,
            args.template,
            args.limit,
            args.archive,
            args.quiet
        )
        
        if success:
            print(f"\n✓ All downloads complete!")
            print(f"Files saved to: {args.output_dir}")
        else:
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\nDownload cancelled by user")
        sys.exit(1)


if __name__ == "__main__":
    main()
