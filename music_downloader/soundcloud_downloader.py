#!/usr/bin/env python3
"""
SoundCloud Playlist Downloader
Downloads tracks from SoundCloud playlists, albums, and user profiles
"""

import os
import sys
import argparse
import subprocess
import json
from pathlib import Path

try:
    import scdl
except ImportError:
    print("Error: scdl not installed.")
    print("Please install with: pip install scdl")
    sys.exit(1)


def check_scdl_auth():
    """Check if scdl is authenticated with SoundCloud"""
    config_dir = Path.home() / ".config" / "scdl"
    auth_token_file = config_dir / "scdl.cfg"
    
    if not auth_token_file.exists():
        print("\n⚠️  SoundCloud authentication not configured!")
        print("\nTo authenticate:")
        print("1. Run: scdl -l <soundcloud_url>")
        print("2. Or manually configure: scdl --auth-token YOUR_TOKEN")
        print("\nNote: Some public tracks work without authentication.")
        return False
    return True


def download_playlist(
    url,
    output_dir="downloads",
    quality="original",
    download_archive=None,
    metadata=True,
    playlist_name_format="{playlist[title]}",
    track_name_format="{playlist[title]}/{tracknum:02d} - {artist} - {title}",
    limit=None,
    sync=False
):
    """
    Download a SoundCloud playlist.
    
    Args:
        url: SoundCloud playlist/album/user URL
        output_dir: Base directory for downloads
        quality: Audio quality (original, hq, sq)
        download_archive: File to track downloaded tracks
        metadata: Add metadata tags to files
        playlist_name_format: Format for playlist folder name
        track_name_format: Format for track filenames
        limit: Limit number of tracks to download
        sync: Remove tracks that are not in the playlist
    
    Returns:
        True if successful, False otherwise
    """
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Build scdl command
    cmd = [
        "scdl",
        "-l", url,
        "--path", output_dir,
    ]
    
    # Add quality option
    if quality == "original":
        cmd.append("--original-art")
        cmd.append("--original-name")
    elif quality == "hq":
        cmd.append("--onlymp3")
    
    # Add metadata option
    if metadata:
        cmd.append("--addtofile")
    
    # Add archive file
    if download_archive:
        cmd.extend(["--download-archive", download_archive])
    
    # Add name formats
    cmd.extend(["--name-format", track_name_format])
    
    # Add limit
    if limit:
        cmd.extend(["--limit", str(limit)])
    
    # Add sync option
    if sync:
        cmd.append("--sync")
    
    print(f"Downloading from: {url}")
    print(f"Output directory: {output_dir}")
    print(f"Command: {' '.join(cmd)}\n")
    
    try:
        # Run scdl command
        result = subprocess.run(cmd, check=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Download failed with error code {e.returncode}")
        return False
    except FileNotFoundError:
        print("\n✗ Error: scdl command not found.")
        print("Make sure scdl is installed: pip install scdl")
        return False


def download_user_likes(
    url,
    output_dir="downloads/likes",
    quality="original",
    limit=None
):
    """Download all liked tracks from a user"""
    
    cmd = [
        "scdl",
        "-l", url,
        "--path", output_dir,
        "--likes",
    ]
    
    if quality == "original":
        cmd.append("--original-art")
    
    if limit:
        cmd.extend(["--limit", str(limit)])
    
    print(f"Downloading likes from: {url}")
    
    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def download_user_tracks(
    url,
    output_dir="downloads/tracks",
    quality="original",
    limit=None
):
    """Download all tracks from a user"""
    
    cmd = [
        "scdl",
        "-l", url,
        "--path", output_dir,
        "--all",
    ]
    
    if quality == "original":
        cmd.append("--original-art")
    
    if limit:
        cmd.extend(["--limit", str(limit)])
    
    print(f"Downloading all tracks from: {url}")
    
    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Download SoundCloud playlists, albums, and tracks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download a playlist
  python soundcloud_downloader.py https://soundcloud.com/user/sets/playlist-name
  
  # Download with custom output directory
  python soundcloud_downloader.py <url> -o my_music
  
  # Download only 10 tracks
  python soundcloud_downloader.py <url> --limit 10
  
  # Download user's likes
  python soundcloud_downloader.py https://soundcloud.com/user --likes
  
  # Download all user tracks
  python soundcloud_downloader.py https://soundcloud.com/user --all
  
  # Keep playlist synced (remove deleted tracks)
  python soundcloud_downloader.py <url> --sync
  
  # Use download archive to avoid re-downloading
  python soundcloud_downloader.py <url> --archive downloaded.txt

Quality options:
  original  - Download original file with original artwork (best quality)
  hq        - High quality MP3
  sq        - Standard quality MP3

Supported URLs:
  - Playlist: https://soundcloud.com/user/sets/playlist
  - Album: https://soundcloud.com/user/sets/album
  - Track: https://soundcloud.com/user/track-name
  - User profile: https://soundcloud.com/user
        """
    )
    
    parser.add_argument(
        "url",
        help="SoundCloud URL (playlist, album, track, or user)"
    )
    
    parser.add_argument(
        "-o", "--output-dir",
        default="downloads",
        help="Output directory for downloads (default: downloads)"
    )
    
    parser.add_argument(
        "-q", "--quality",
        choices=["original", "hq", "sq"],
        default="original",
        help="Audio quality (default: original)"
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        help="Limit number of tracks to download"
    )
    
    parser.add_argument(
        "--archive",
        help="Download archive file to track downloaded tracks"
    )
    
    parser.add_argument(
        "--name-format",
        default="{playlist[title]}/{tracknum:02d} - {artist} - {title}",
        help="Custom name format for tracks"
    )
    
    parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Don't add metadata tags to files"
    )
    
    parser.add_argument(
        "--sync",
        action="store_true",
        help="Remove tracks that are not in the playlist"
    )
    
    parser.add_argument(
        "--likes",
        action="store_true",
        help="Download user's liked tracks instead of playlist"
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="Download all tracks from a user"
    )
    
    parser.add_argument(
        "--check-auth",
        action="store_true",
        help="Check SoundCloud authentication status"
    )
    
    args = parser.parse_args()
    
    # Check authentication if requested
    if args.check_auth:
        if check_scdl_auth():
            print("✓ SoundCloud authentication configured")
        else:
            print("✗ SoundCloud authentication not configured")
        sys.exit(0)
    
    # Check auth status (non-blocking)
    check_scdl_auth()
    
    # Download based on type
    try:
        if args.likes:
            success = download_user_likes(
                args.url,
                args.output_dir,
                args.quality,
                args.limit
            )
        elif args.all:
            success = download_user_tracks(
                args.url,
                args.output_dir,
                args.quality,
                args.limit
            )
        else:
            success = download_playlist(
                args.url,
                args.output_dir,
                args.quality,
                args.archive,
                not args.no_metadata,
                track_name_format=args.name_format,
                limit=args.limit,
                sync=args.sync
            )
        
        if success:
            print("\n✓ Download complete!")
            print(f"Files saved to: {args.output_dir}")
        else:
            print("\n✗ Download failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\nDownload cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
