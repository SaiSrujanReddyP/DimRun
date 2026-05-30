# Pipeline Configuration Guide

## Available Pipelines

### 1. SuperPoint + LightGlue
**Best for:** General-purpose matching, good balance of speed and accuracy

**Configuration:**
```json
{
  "pipeline": "superpoint+lightglue",
  "strategy": "matching_lowres",
  "quality": "medium"
}
```

**Use cases:**
- General image matching
- Structure from Motion (SfM)
- 3D reconstruction

### 2. KeyNetAffNet + HardNet + Kornia
**Best for:** High-accuracy matching with affine-invariant features

**Configuration:**
```json
{
  "pipeline": "keynetaffnethardnet+kornia_matcher",
  "strategy": "bruteforce",
  "quality": "high"
}
```

**Use cases:**
- Wide baseline matching
- Images with significant viewpoint changes
- Challenging lighting conditions

### 3. RoMa (Robust Matching)
**Best for:** Dense matching, challenging scenarios

**Configuration:**
```json
{
  "pipeline": "roma",
  "strategy": "sequential",
  "quality": "highest",
  "overlap": 10
}
```

**Use cases:**
- Dense reconstruction
- Texture mapping
- Close-range photogrammetry

### 4. LoFTR (Local Feature Transformer)
**Best for:** Low-texture scenes, indoor environments

**Configuration:**
```json
{
  "pipeline": "loftr",
  "strategy": "retrieval",
  "quality": "high"
}
```

**Use cases:**
- Indoor scenes
- Low-texture surfaces
- Repetitive patterns

### 5. DISK + LightGlue
**Best for:** Fast processing with good accuracy

**Configuration:**
```json
{
  "pipeline": "disk+lightglue",
  "strategy": "matching_lowres",
  "quality": "medium"
}
```

**Use cases:**
- Real-time applications
- Large datasets
- Quick previews

## Matching Strategies

### Matching Low-Res
- Matches images using downsampled versions first
- Faster processing
- Good for large datasets
- Recommended for most use cases

### Brute Force
- Matches all possible image pairs
- Most thorough but slowest
- Use for small datasets (<50 images)
- Ensures no matches are missed

### Sequential
- Matches images in sequence with overlap
- Requires `overlap` parameter (1-20)
- Best for ordered datasets (video frames, drone flights)
- Very efficient for sequential data

### Retrieval
- Uses image retrieval to find similar images first
- Efficient for large, unordered datasets
- Good for diverse image collections
- Reduces unnecessary comparisons

## Quality Settings

### Low
- Fastest processing
- Reduced feature count
- Lower matching threshold
- Use for quick tests or previews

### Medium (Recommended)
- Balanced speed and accuracy
- Good for most applications
- Default setting

### High
- Slower processing
- More features detected
- Higher matching accuracy
- Use for final production runs

### Highest
- Maximum accuracy
- Slowest processing
- Dense feature extraction
- Use for critical applications

## Advanced Options

### Tiling
Enable for very large images (>4K resolution):
```json
{
  "tiling": true
}
```

Benefits:
- Handles memory constraints
- Processes large images in tiles
- Maintains accuracy

Trade-offs:
- Slightly slower
- May miss features at tile boundaries

### Camera Options
Specify camera calibration:
```json
{
  "camera_options": "/workspace/yaml/cameras.yaml"
}
```

Example `cameras.yaml`:
```yaml
cameras:
  - camera_id: 0
    model: PINHOLE
    width: 4000
    height: 3000
    params: [2800, 2800, 2000, 1500]
```

## Example Configurations

### Aerial Mapping (Drone)
```json
{
  "pipeline": "superpoint+lightglue",
  "strategy": "sequential",
  "quality": "high",
  "overlap": 8,
  "tiling": true
}
```

### Indoor Scanning
```json
{
  "pipeline": "loftr",
  "strategy": "matching_lowres",
  "quality": "high",
  "tiling": false
}
```

### Cultural Heritage
```json
{
  "pipeline": "keynetaffnethardnet+kornia_matcher",
  "strategy": "bruteforce",
  "quality": "highest",
  "tiling": true
}
```

### Quick Preview
```json
{
  "pipeline": "disk+lightglue",
  "strategy": "matching_lowres",
  "quality": "low",
  "tiling": false
}
```

## Performance Tips

1. **Start with low quality** for testing, then increase
2. **Use sequential strategy** for ordered datasets
3. **Enable tiling** only for large images
4. **Monitor GPU memory** usage on RunPod
5. **Batch similar datasets** together
6. **Clean up results** regularly to save space
