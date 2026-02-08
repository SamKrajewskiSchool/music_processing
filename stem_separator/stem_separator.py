#!/usr/bin/env python3
"""
Audio Stem Separator for Mixxx using Demucs + stempeg
Creates .stem.mp4 files that Mixxx recognizes

Install: pip install demucs torch torchaudio stempeg
Requires: MP4Box (sudo pacman -S gpac)
"""

import os
import sys
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import numpy as np

try:
    import torch
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    import torchaudio
    import stempeg
except ImportError:
    print("Error: Install with: pip install demucs torch torchaudio stempeg")
    sys.exit(1)


def separate_audio(input_file, output_dir="stems", model_name="htdemucs", device=None):
    """Separate audio into stems using Demucs."""
    
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    
    print(f"Using device: {device}")
    print(f"Loading model: {model_name}...")
    
    model = get_model(model_name)
    model.to(device)
    model.eval()
    
    print(f"Loading: {input_file}")
    wav, sr = torchaudio.load(input_file)
    
    if sr != model.samplerate:
        print(f"Resampling to {model.samplerate}Hz")
        wav = torchaudio.transforms.Resample(sr, model.samplerate)(wav)
        sr = model.samplerate
    
    wav = wav.to(device).unsqueeze(0) if wav.dim() == 2 else wav.to(device)
    
    print("Separating stems...")
    with torch.no_grad():
        sources = apply_model(model, wav, device=device, shifts=1, overlap=0.25, progress=True)
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    base_name = Path(input_file).stem
    stem_paths = {}
    
    print("\nSaving stems:")
    for i, name in enumerate(model.sources):
        stem = sources[0, i].cpu()
        output_file = output_path / f"{base_name}_{name}.wav"
        torchaudio.save(str(output_file), stem, sr)
        stem_paths[name] = str(output_file)
        print(f"  ✓ {name}: {output_file}")
    
    return stem_paths, base_name


def add_stem_metadata(output_file):
    """Add Native Instruments STEM metadata using MP4Box udta atom."""
    
    print("\nAdding stem manifest metadata...")
    
    # Create stem metadata JSON
    stem_metadata = {
        "version": "1.0.0",
        "stems": [
            {"name": "Master", "color": "#0000FF"},  # Mix - blue
            {"name": "Drums", "color": "#FF0000"},   # Drums - red
            {"name": "Bass", "color": "#00FF00"},    # Bass - green
            {"name": "Other", "color": "#FFFF00"},   # Other - yellow
            {"name": "Vocals", "color": "#FF00FF"}   # Vocals - magenta
        ]
    }
    
    # Save metadata to temporary JSON file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(stem_metadata, f, indent=2)
        metadata_file = f.name
    
    try:
        # Check if MP4Box is available
        try:
            subprocess.run(["MP4Box", "-version"], capture_output=True, check=True)
        except (FileNotFoundError, subprocess.CalledProcessError):
            print("✗ MP4Box not found. Install with: sudo pacman -S gpac")
            os.unlink(metadata_file)
            return False
        
        # Use MP4Box to add udta atom with stem metadata
        # This is the format Mixxx's StemInfoImporter looks for
        temp_output = str(output_file) + ".temp.mp4"
        
        cmd = [
            "MP4Box",
            "-udta", f"0:type=stem:src={metadata_file}",
            str(output_file),
            "-out", temp_output
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        # Replace original with the one that has metadata
        os.replace(temp_output, output_file)
        os.unlink(metadata_file)
        
        print("✓ Stem manifest metadata added via MP4Box")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ Error adding metadata with MP4Box: {e.stderr}")
        if os.path.exists(metadata_file):
            os.unlink(metadata_file)
        if os.path.exists(temp_output):
            os.remove(temp_output)
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        if os.path.exists(metadata_file):
            os.unlink(metadata_file)
        return False


def create_stem_file(stem_paths, base_name, output_dir, sr=44100):
    """Create .stem.mp4 using stempeg (designed for STEM format)."""
    
    print("\nCreating .stem.mp4 file...")
    
    stem_dir = Path(output_dir) / "mixxx_ready"
    stem_dir.mkdir(parents=True, exist_ok=True)
    output_file = stem_dir / f"{base_name}.stem.mp4"
    
    # Load stem audio data in the correct order
    # STEM format requires: [mix, drums, bass, other, vocals]
    # The first track MUST be the full mix
    stem_order = ['drums', 'bass', 'other', 'vocals']
    stems_data = []
    
    print("Loading stems for encoding...")
    
    # First, load all individual stems
    individual_stems = []
    for stem_name in stem_order:
        if stem_name in stem_paths:
            wav, file_sr = torchaudio.load(stem_paths[stem_name])
            # Convert to numpy and transpose to [samples, channels]
            audio = wav.cpu().numpy().T
            individual_stems.append(audio)
            print(f"  ✓ Loaded {stem_name}")
    
    # Create the mix by summing all stems
    print("  ✓ Creating full mix...")
    mix = np.sum(individual_stems, axis=0)
    
    # STEM format order: mix first, then individual stems
    stems_data = [mix] + individual_stems
    
    # Stack stems: [stems, samples, channels]
    stems_array = np.array(stems_data)
    
    print(f"Final stem array shape: {stems_array.shape}")
    print(f"  - Total stems (including mix): {stems_array.shape[0]}")
    print(f"  - Samples: {stems_array.shape[1]}")
    print(f"  - Channels: {stems_array.shape[2]}")
    
    # Write the STEM file
    try:
        stempeg.write_stems(
            str(output_file),
            stems_array,
            sample_rate=sr
        )
        print(f"✓ Created: {output_file}")
        
        # Add stem metadata for Mixxx
        add_stem_metadata(output_file)
        
        return str(output_file)
    except Exception as e:
        print(f"Error creating stem file: {e}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description="Create Mixxx-compatible stem files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python stem_separator.py song.mp3
  python stem_separator.py song.mp3 --model htdemucs_ft
  python stem_separator.py song.mp3 --device cuda --keep-wav
        """
    )
    
    parser.add_argument("input_file", help="Audio file to separate")
    parser.add_argument("-o", "--output-dir", default="stems", help="Output directory")
    parser.add_argument("-m", "--model", default="htdemucs", 
                       choices=["htdemucs", "htdemucs_ft", "mdx_extra"],
                       help="Demucs model")
    parser.add_argument("-d", "--device", choices=["cpu", "cuda"], help="Processing device")
    parser.add_argument("--keep-wav", action="store_true", help="Keep individual WAV files")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input_file):
        print(f"Error: File not found: {args.input_file}")
        sys.exit(1)
    
    try:
        # Separate audio
        stem_paths, base_name = separate_audio(
            args.input_file, args.output_dir, args.model, args.device
        )
        
        # Create .stem.mp4 (stempeg will use the sample rate from the model, which is 44100)
        stem_file = create_stem_file(stem_paths, base_name, args.output_dir, sr=44100)
        
        # Clean up WAV files if not keeping
        if not args.keep_wav:
            print("\nCleaning up WAV files...")
            for wav_file in stem_paths.values():
                os.remove(wav_file)
                print(f"  Removed: {wav_file}")
        
        print("\n✓ Done!")
        print(f"Import this file into Mixxx: {stem_file}")
        print("\nMake sure to:")
        print("1. Use a stem-compatible skin (Deere, LateNight, Shade)")
        print("2. Restart Mixxx after adding the file")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()