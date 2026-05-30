# Deep Image Matching Pipeline Configuration System - Implementation Plan

## 🎯 Project Overview

Build a full-featured UI + backend system for configuring and running Deep Image Matching pipelines on RunPod with:
- Visual YAML editor with form-based controls
- All 9+ pipeline configurations
- Real-time parameter validation
- Live log streaming
- Result management

## 📋 Current Status

**Existing Features:**
- ✅ RunPod SSH connection management
- ✅ File upload system
- ✅ Basic pipeline execution
- ✅ Log streaming via WebSocket
- ✅ User authentication (Clerk)

**What Needs to Be Built:**
- ❌ Pipeline selection dropdown (9+ pipelines)
- ❌ YAML config editor (form + raw modes)
- ❌ Parameter tooltips and documentation
- ❌ Advanced options (strategy, quality, tiling)
- ❌ Config presets and templates
- ❌ Enhanced result management

## 🏗️ Architecture

### Frontend Components (React/TypeScript)
```
frontend/src/components/
├── PipelineSelector.tsx          # Dropdown with all 9+ pipelines
├── ConfigEditor.tsx              # Main config editor container
│   ├── FormEditor.tsx            # Form-based YAML editor
│   ├── RawYamlEditor.tsx         # Monaco editor for raw YAML
│   └── EditorToggle.tsx          # Switch between modes
├── ParameterField.tsx            # Individual parameter with tooltip
├── AdvancedOptions.tsx           # Strategy, quality, tiling controls
├── ConfigPresets.tsx             # Save/load config presets
└── ResultsManager.tsx            # Enhanced results display
```

### Backend Modules (Python/FastAPI)
```
backend/app/
├── pipeline_configs.py           # YAML template management
├── config_validator.py           # Validate YAML configs
├── pipeline_executor.py          # Execute DIM commands
└── models.py                     # Add new Pydantic models
```

### Data Flow
```
User selects pipeline
    ↓
Load YAML template from backend
    ↓
Display in form editor (default) or raw editor
    ↓
User edits parameters
    ↓
Validate config
    ↓
Save to /workspace/yaml/{pipeline}.yaml
    ↓
Execute: python -m deep_image_matching ...
    ↓
Stream logs via WebSocket
    ↓
Display results
```

## 📦 Implementation Phases

### Phase 1: Backend Foundation (Priority: HIGH)
**Estimated Time: 3-4 hours**

1. **Create pipeline config templates** (`backend/app/pipeline_configs.py`)
   - Load all 9+ YAML templates
   - Parse and structure config data
   - Provide API to get template by name

2. **Add config validation** (`backend/app/config_validator.py`)
   - Validate YAML syntax
   - Check required fields
   - Validate parameter types and ranges

3. **Update models** (`backend/app/models.py`)
   - `PipelineTemplate` model
   - `ConfigParameter` model
   - `PipelineExecutionRequest` model

4. **Add API endpoints** (`backend/app/routes.py`)
   - `GET /api/pipelines` - List all pipelines
   - `GET /api/pipelines/{name}/template` - Get YAML template
   - `POST /api/pipelines/validate` - Validate config
   - `POST /api/pipelines/execute` - Run pipeline

### Phase 2: Frontend Core UI (Priority: HIGH)
**Estimated Time: 4-5 hours**

1. **Pipeline Selector** (`PipelineSelector.tsx`)
   - Dropdown with all 9+ pipelines
   - Show pipeline description
   - Load template on selection

2. **Config Editor Container** (`ConfigEditor.tsx`)
   - Tab/toggle between Form and Raw modes
   - State management for config
   - Sync between form and raw YAML

3. **Form Editor** (`FormEditor.tsx`)
   - Parse YAML into form fields
   - Group by sections (general, extractor, matcher)
   - Input types: text, number, dropdown, checkbox
   - Real-time validation

4. **Raw YAML Editor** (`RawYamlEditor.tsx`)
   - Monaco editor integration
   - YAML syntax highlighting
   - Error highlighting
   - Auto-format

### Phase 3: Parameter Documentation (Priority: MEDIUM)
**Estimated Time: 2-3 hours**

1. **Parameter Tooltips** (`ParameterField.tsx`)
   - Tooltip component with help icon
   - Parameter descriptions
   - Valid value ranges
   - Examples

2. **Documentation Data** (`parameter_docs.ts`)
   - Comprehensive parameter documentation
   - Organized by section
   - Include examples and best practices

### Phase 4: Advanced Features (Priority: MEDIUM)
**Estimated Time: 3-4 hours**

1. **Advanced Options Panel** (`AdvancedOptions.tsx`)
   - Strategy selector
   - Quality selector
   - Tiling toggle
   - Overlap input (conditional)

2. **Config Presets** (`ConfigPresets.tsx`)
   - Save current config as preset
   - Load saved presets
   - Delete presets
   - Store in localStorage or backend

3. **Enhanced Results Manager** (`ResultsManager.tsx`)
   - Show result folder path
   - Download results as ZIP
   - Delete results
   - View result statistics

### Phase 5: Integration & Polish (Priority: HIGH)
**Estimated Time: 2-3 hours**

1. **Update Dashboard**
   - Integrate new components
   - Update workflow
   - Add loading states
   - Error handling

2. **Testing**
   - Test all 9+ pipelines
   - Test form ↔ YAML sync
   - Test validation
   - Test execution

3. **Documentation**
   - User guide
   - Parameter reference
   - Troubleshooting

## 📝 Detailed Component Specifications

### 1. Pipeline Selector

**UI:**
```tsx
<select>
  <option value="superpoint+lightglue">SuperPoint + LightGlue</option>
  <option value="superpoint+superglue">SuperPoint + SuperGlue</option>
  <option value="disk+lightglue">DISK + LightGlue</option>
  <option value="aliked+lightglue">ALIKED + LightGlue</option>
  <option value="sift">SIFT + Kornia Matcher</option>
  <option value="keynet">KeyNetAffNetHardNet + Kornia</option>
  <option value="dedode">DeDoDe + Kornia Matcher</option>
  <option value="loftr">LoFTR</option>
  <option value="roma">RoMa</option>
</select>
```

**API:**
```python
@router.get("/api/pipelines")
async def list_pipelines():
    return {
        "pipelines": [
            {
                "id": "superpoint+lightglue",
                "name": "SuperPoint + LightGlue",
                "description": "Fast and accurate feature matching",
                "extractor": "superpoint",
                "matcher": "lightglue"
            },
            # ... more pipelines
        ]
    }
```

### 2. Form Editor

**Structure:**
```tsx
<FormEditor config={yamlConfig}>
  <Section title="General Settings">
    <ParameterField
      name="tile_size"
      type="tuple"
      value={config.general.tile_size}
      tooltip="Size of tiles for processing large images"
    />
    <ParameterField
      name="geom_verification"
      type="select"
      options={["RANSAC", "MAGSAC", "PYDEGENSAC", ...]}
      tooltip="Geometric verification method"
    />
  </Section>
  
  <Section title="Extractor Settings">
    <ParameterField
      name="max_keypoints"
      type="number"
      value={config.extractor.max_keypoints}
      tooltip="Maximum number of keypoints to extract (-1 for unlimited)"
    />
  </Section>
  
  <Section title="Matcher Settings">
    <ParameterField
      name="flash"
      type="checkbox"
      value={config.matcher.flash}
      tooltip="Enable FlashAttention if available (faster)"
    />
  </Section>
</FormEditor>
```

### 3. Pipeline Execution

**Command Construction:**
```python
def build_pipeline_command(
    pipeline: str,
    config_path: str,
    strategy: str,
    quality: str,
    tiling: bool,
    overlap: Optional[int] = None
) -> str:
    cmd = [
        "python", "-m", "deep_image_matching",
        "--dir", "/workspace",
        "--pipeline", pipeline,
        "--config", config_path,
        "--images", "/workspace/images",
        "--strategy", strategy,
        "--quality", quality,
    ]
    
    if tiling:
        cmd.append("--tiling")
    
    if strategy == "sequential" and overlap:
        cmd.extend(["--overlap", str(overlap)])
    
    cmd.append("-V")  # Verbose
    
    return " ".join(cmd)
```

### 4. Parameter Documentation

**Example:**
```typescript
export const PARAMETER_DOCS = {
  general: {
    tile_size: {
      description: "Size of tiles for processing large images",
      type: "tuple",
      default: "(2400, 2000)",
      range: "Any positive integers",
      example: "(1920, 1080)",
      notes: "Larger tiles = more memory, smaller tiles = more processing"
    },
    geom_verification: {
      description: "Geometric verification method to filter outliers",
      type: "enum",
      options: ["RANSAC", "MAGSAC", "PYDEGENSAC", "NONE"],
      default: "MAGSAC",
      notes: "MAGSAC is recommended for most cases"
    }
  },
  extractor: {
    max_keypoints: {
      description: "Maximum number of keypoints to extract per image",
      type: "number",
      default: 2000,
      range: "-1 (unlimited) or positive integer",
      example: "4000",
      notes: "More keypoints = better matching but slower"
    }
  }
}
```

## 🎨 UI Mockup

```
┌─────────────────────────────────────────────────────────────┐
│  Deep Image Matching Pipeline Runner                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 1. Select Pipeline                                   │   │
│  │ ┌─────────────────────────────────────────────────┐ │   │
│  │ │ SuperPoint + LightGlue ▼                        │ │   │
│  │ └─────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 2. Configure Pipeline                                │   │
│  │ ┌──────────┬──────────┐                             │   │
│  │ │ Form ✓   │ Raw YAML │  ← Toggle                   │   │
│  │ └──────────┴──────────┘                             │   │
│  │                                                       │   │
│  │ General Settings                                     │   │
│  │ ┌─────────────────────────────────────────────────┐ │   │
│  │ │ Tile Size: [2400] x [2000]  ℹ️                  │ │   │
│  │ │ Geom Verification: [MAGSAC ▼]  ℹ️               │ │   │
│  │ │ Min Inliers: [10]  ℹ️                           │ │   │
│  │ └─────────────────────────────────────────────────┘ │   │
│  │                                                       │   │
│  │ Extractor Settings (SuperPoint)                      │   │
│  │ ┌─────────────────────────────────────────────────┐ │   │
│  │ │ Max Keypoints: [2000]  ℹ️                       │ │   │
│  │ │ NMS Radius: [4]  ℹ️                             │ │   │
│  │ │ Threshold: [0.005]  ℹ️                          │ │   │
│  │ └─────────────────────────────────────────────────┘ │   │
│  │                                                       │   │
│  │ Matcher Settings (LightGlue)                         │   │
│  │ ┌─────────────────────────────────────────────────┐ │   │
│  │ │ ☑ Flash Attention  ℹ️                           │ │   │
│  │ │ ☐ Mixed Precision  ℹ️                           │ │   │
│  │ │ Filter Threshold: [0.10]  ℹ️                    │ │   │
│  │ └─────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 3. Advanced Options                                  │   │
│  │ Strategy: [matching_lowres ▼]  ℹ️                  │   │
│  │ Quality: [medium ▼]  ℹ️                             │   │
│  │ ☑ Enable Tiling  ℹ️                                │   │
│  │ Overlap: [5] (for sequential only)  ℹ️             │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [Preview YAML] [Reset] [Save Preset] [Load Preset]  │   │
│  │ [▶ RUN PIPELINE]                                     │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start Implementation

### Minimum Viable Product (MVP)
**Time: 6-8 hours**

**Must Have:**
1. Pipeline selector dropdown
2. Basic form editor (general + extractor + matcher)
3. Raw YAML editor
4. Execute pipeline button
5. Log streaming

**Can Wait:**
- Advanced tooltips
- Config presets
- Enhanced result management

### Full Feature Set
**Time: 15-20 hours**

**Includes:**
- All MVP features
- Complete parameter documentation
- Config presets
- Advanced options
- Result management
- Polish and testing

## 📊 Estimated Effort

| Component | Priority | Time | Complexity |
|-----------|----------|------|------------|
| Backend API | HIGH | 3-4h | Medium |
| Pipeline Selector | HIGH | 1h | Low |
| Form Editor | HIGH | 3-4h | High |
| Raw YAML Editor | HIGH | 2h | Medium |
| Parameter Docs | MEDIUM | 2-3h | Low |
| Advanced Options | MEDIUM | 2h | Low |
| Config Presets | LOW | 2h | Low |
| Integration | HIGH | 2-3h | Medium |
| **TOTAL** | | **17-23h** | |

## 🎯 Recommendation

Given the scope, I recommend:

### Option 1: MVP First (Recommended)
**Timeline: 1-2 days**
- Implement core features only
- Get it working end-to-end
- Add advanced features later

### Option 2: Full Implementation
**Timeline: 3-4 days**
- Implement everything at once
- More polished but takes longer

### Option 3: Incremental
**Timeline: Ongoing**
- Start with MVP
- Add one feature at a time
- Test thoroughly between additions

## 📝 Next Steps

**Immediate Actions:**
1. ✅ Review this plan
2. ⏳ Choose implementation approach (MVP vs Full)
3. ⏳ Start with backend API (pipeline templates)
4. ⏳ Build pipeline selector
5. ⏳ Build form editor
6. ⏳ Integrate and test

**Questions to Answer:**
- Do you want MVP first or full implementation?
- Should config presets be stored locally or in backend?
- Do you need multi-user support for presets?
- Should we support custom pipeline YAML uploads?

---

**Status**: 📋 Planning Complete

**Ready to implement**: Choose your approach and I'll start building!

**Estimated Total Time**: 
- MVP: 6-8 hours
- Full: 17-23 hours
