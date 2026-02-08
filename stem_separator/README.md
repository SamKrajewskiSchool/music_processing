# Audio Stem Separator

Separate songs into individual stems (vocals, drums, bass, other instruments) using Demucs, a state-of-the-art neural network for music source separation.

## Features

- **High-quality separation** using Meta's Demucs models
- **Multiple model options**: 4-stem or 6-stem separation
- **GPU acceleration** support for faster processing
- **Easy to use** command-line interface
- Supports various audio formats (MP3, WAV, FLAC, etc.)

## Installation

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install demucs torch torchaudio
```

### 2. For GPU support (optional but recommended)

If you have an NVIDIA GPU, install the CUDA version of PyTorch:

```bash
# For CUDA 11.8
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

## Usage

### Basic usage

```bash
python stem_separator.py song.mp3
```

This will create a `separated_stems` folder with four files:
- `song_vocals.wav`
- `song_drums.wav`
- `song_bass.wav`
- `song_other.wav`

### Advanced options

```bash
# Use 6-stem model (adds piano and guitar separation)
python stem_separator.py song.mp3 --model htdemucs_6s

# Specify output directory
python stem_separator.py song.mp3 -o my_stems

# Use GPU for faster processing
python stem_separator.py song.mp3 --device cuda

# Higher quality (slower, but better results)
python stem_separator.py song.mp3 --shifts 5

# Force CPU usage
python stem_separator.py song.mp3 --device cpu
```

### All available options

```
usage: stem_separator.py [-h] [-o OUTPUT_DIR] [-m MODEL] [-d {cpu,cuda}] 
                         [-s SHIFTS] [--overlap OVERLAP] input_file

Arguments:
  input_file                Path to input audio file
  
Optional arguments:
  -h, --help               Show help message
  -o, --output-dir DIR     Output directory (default: separated_stems)
  -m, --model MODEL        Model to use (default: htdemucs)
  -d, --device DEVICE      Device: cpu or cuda (default: auto)
  -s, --shifts N           Number of shifts for quality (default: 1)
  --overlap VALUE          Overlap between splits (default: 0.25)
```

## Available Models

| Model | Stems | Description |
|-------|-------|-------------|
| `htdemucs` | 4 | Default, high-quality (vocals, drums, bass, other) |
| `htdemucs_ft` | 4 | Fine-tuned version |
| `htdemucs_6s` | 6 | 6-stem model (adds piano and guitar) |
| `mdx_extra` | 4 | Extra quality (slower) |

## Performance Tips

1. **Use GPU**: Processing is much faster with a GPU (CUDA)
2. **Adjust shifts**: Higher values (3-5) give better quality but take longer
3. **Model selection**: Start with `htdemucs`, use `htdemucs_6s` if you need piano/guitar separation
4. **Audio format**: WAV and FLAC work best, MP3 is also supported

## Examples

### Example 1: Quick separation

```bash
python stem_separator.py my_song.mp3
```

### Example 2: High-quality separation with 6 stems

```bash
python stem_separator.py my_song.mp3 \
  --model htdemucs_6s \
  --shifts 3 \
  --device cuda
```

### Example 3: Process multiple files

```bash
for file in *.mp3; do
    python stem_separator.py "$file" -o stems/"${file%.mp3}"
done
```

## Troubleshooting

### Out of memory error
- Use CPU instead: `--device cpu`
- Reduce shifts: `--shifts 1`
- Process shorter audio files

### Slow processing
- Use GPU if available: `--device cuda`
- Reduce shifts value
- Use the default `htdemucs` model instead of `mdx_extra`

### Import errors
Make sure all dependencies are installed:
```bash
pip install --upgrade demucs torch torchaudio
```

## Technical Details

**Demucs** (Deep Extractor for Music Sources) is a deep learning model developed by Meta Research. It uses a hybrid transformer architecture that combines:
- Time-domain and spectrogram processing
- Cross-domain transformers
- Multi-scale processing

The models are trained on large datasets of professionally mixed music and can achieve high-quality separation suitable for remixing, karaoke, sampling, and analysis.

## License

This script uses Demucs, which is released under the MIT license. See the [Demucs repository](https://github.com/facebookresearch/demucs) for more information.

## Credits

- **Demucs** by Meta Research (Facebook AI Research)
- Original paper: "Hybrid Spectrogram and Waveform Source Separation"
