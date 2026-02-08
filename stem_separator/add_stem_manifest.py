#!/usr/bin/env python3
"""
Add stem manifest to an existing .stem.mp4 file
This creates the moov/udta/stem atom that Mixxx expects
"""

import sys
import struct
import json
from pathlib import Path

def create_atom(atom_type, data):
    """Create an MP4 atom with the given type and data."""
    atom_type_bytes = atom_type.encode('utf-8')
    atom_size = len(data) + 8  # 4 bytes size + 4 bytes type + data
    return struct.pack('>I', atom_size) + atom_type_bytes + data

def add_stem_manifest_to_mp4(input_file, output_file):
    """Add stem manifest atom to MP4 file."""
    
    # Create the stem manifest JSON
    stem_metadata = {
        "version": 1,
        "stems": [
            {"name": "Master", "color": "#0000FF"},
            {"name": "Drums", "color": "#FF0000"},
            {"name": "Bass", "color": "#00FF00"},
            {"name": "Other", "color": "#FFFF00"},
            {"name": "Vocals", "color": "#FF00FF"}
        ]
    }
    
    manifest_json = json.dumps(stem_metadata).encode('utf-8')
    
    # Create the stem atom
    stem_atom = create_atom('stem', manifest_json)
    
    # Read the input file
    with open(input_file, 'rb') as f:
        data = bytearray(f.read())
    
    # Find the moov atom
    pos = 0
    moov_start = None
    moov_size = None
    
    while pos < len(data):
        if pos + 8 > len(data):
            break
            
        atom_size = struct.unpack('>I', data[pos:pos+4])[0]
        atom_type = data[pos+4:pos+8].decode('utf-8', errors='ignore')
        
        if atom_type == 'moov':
            moov_start = pos
            moov_size = atom_size
            print(f"Found moov atom at position {moov_start}, size {moov_size}")
            break
        
        pos += atom_size
    
    if moov_start is None:
        print("Error: Could not find moov atom")
        return False
    
    # Look for udta inside moov
    udta_start = None
    udta_size = None
    pos = moov_start + 8  # Skip moov header
    moov_end = moov_start + moov_size
    
    while pos < moov_end:
        if pos + 8 > len(data):
            break
            
        atom_size = struct.unpack('>I', data[pos:pos+4])[0]
        atom_type = data[pos+4:pos+8].decode('utf-8', errors='ignore')
        
        if atom_type == 'udta':
            udta_start = pos
            udta_size = atom_size
            print(f"Found udta atom at position {udta_start}, size {udta_size}")
            break
        
        pos += atom_size
    
    if udta_start is None:
        # No udta atom, create one and add it to moov
        print("No udta atom found, creating new one")
        udta_data = stem_atom
        udta_atom = create_atom('udta', udta_data)
        
        # Insert udta atom at the end of moov (before last 4 bytes)
        insert_pos = moov_start + moov_size
        data[insert_pos:insert_pos] = udta_atom
        
        # Update moov size
        new_moov_size = moov_size + len(udta_atom)
        data[moov_start:moov_start+4] = struct.pack('>I', new_moov_size)
        
    else:
        # udta exists, add stem atom to it
        print("Adding stem atom to existing udta")
        insert_pos = udta_start + udta_size
        data[insert_pos:insert_pos] = stem_atom
        
        # Update udta size
        new_udta_size = udta_size + len(stem_atom)
        data[udta_start:udta_start+4] = struct.pack('>I', new_udta_size)
        
        # Update moov size
        new_moov_size = moov_size + len(stem_atom)
        data[moov_start:moov_start+4] = struct.pack('>I', new_moov_size)
    
    # Write output file
    with open(output_file, 'wb') as f:
        f.write(data)
    
    print(f"✓ Successfully added stem manifest to {output_file}")
    return True

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python add_stem_manifest.py input.stem.mp4 output.stem.mp4")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    if not Path(input_file).exists():
        print(f"Error: Input file not found: {input_file}")
        sys.exit(1)
    
    success = add_stem_manifest_to_mp4(input_file, output_file)
    sys.exit(0 if success else 1)