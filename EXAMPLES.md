# Example Workflows

Ready-to-use workflow ideas for ComfyUI Interactive Selector.

## 1. 🎨 Style Picker

**Purpose**: Generate multiple style variations and pick your favorite

**Workflow**:
```
[Checkpoint Loader] ──> [CLIP Text Encode] ──┬──> [KSampler] ──> [VAE Decode] ──┐
                        (prompt: "cat")       │                                 │
                                             │                                 │
                        [CLIP Text Encode] ──┤ (different seeds)               │
                        (negative)           │                                 │
                                             │                                 │
[Empty Latent Image] ────────────────────────┘                                 │
                                                                                │
                                                                                ├──> [Interactive Image Selector] ──> [Save Image]
[Repeat 4x with different seeds] ──────────────────────────────────────────────┘
```

**Use Case**: Find the best composition from random generations

---

## 2. 🎭 Prompt Comparison

**Purpose**: Compare different prompts side-by-side

**Workflow**:
```
Prompt A: "realistic photo of cat" ──┐
Prompt B: "oil painting of cat"     ─┤
Prompt C: "anime style cat"         ─┼──> [Generate Images] ──> [Interactive Selector] ──> [Winner]
Prompt D: "cyberpunk cat"           ─┘
```

**Use Case**: A/B testing for prompt engineering

---

## 3. 🔄 Iterative Refinement

**Purpose**: Pick best result, then generate variations of it

**Workflow**:
```
[Generate 4 variants] ──> [Interactive Selector] ──> [VAE Encode] ──> [Add Noise] ──> [Generate 4 new] ──> [Interactive Selector] ──> ...
```

**Use Case**: Progressive refinement toward perfect image

---

## 4. 🎯 Face Cherry-Picking

**Purpose**: Generate multiple faces, select the best one

**Workflow**:
```
[Portrait Generator] ──> [Batch of 8] ──> [Interactive Selector] ──> [Upscale] ──> [Post-process] ──> [Save]
```

**Use Case**: Character design, profile pictures

---

## 5. 🖼️ Composition Testing

**Purpose**: Try different aspect ratios and compositions

**Workflow**:
```
Same prompt, different settings:
- 512x768 (portrait)  ──┐
- 768x512 (landscape) ─┤
- 768x768 (square)    ─┼──> [Interactive Selector] ──> [Best Layout]
- 512x512 (small)     ─┘
```

**Use Case**: Find optimal aspect ratio for subject

---

## 6. 🧪 Model Comparison

**Purpose**: Compare outputs from different models

**Workflow**:
```
Same prompt + seed:
Model A (SD 1.5)    ──┐
Model B (SDXL)      ─┤
Model C (Custom)    ─┼──> [Interactive Selector] ──> [Best Model]
Model D (Anime)     ─┘
```

**Use Case**: Model selection for project

---

## 7. 🎪 Multi-Stage Selection

**Purpose**: Hierarchical selection with multiple rounds

**Workflow**:
```
Round 1: [Generate 16] ──> [Select 4 best]
                ↓
Round 2: [Refine 4] ──> [Select 1 winner]
                ↓
Round 3: [Upscale + Polish]
```

**Use Case**: Tournament-style selection

---

## 8. 💫 Parameter Sweep

**Purpose**: Test different parameter values

**Workflow**:
```
CFG Scale:
- 5.0  ──┐
- 7.0  ─┤
- 9.0  ─┼──> [Interactive Selector] ──> [Optimal CFG]
- 12.0 ─┘
```

**Use Case**: Find optimal generation settings

---

## 9. 🔀 LoRA Comparison

**Purpose**: Compare different LoRA effects

**Workflow**:
```
Base Model ──┬──> No LoRA        ──┐
             ├──> LoRA A (0.8)   ─┤
             ├──> LoRA B (0.8)   ─┼──> [Interactive Selector]
             └──> LoRA A+B (0.5) ─┘
```

**Use Case**: LoRA selection and strength tuning

---

## 10. 🎬 Batch Processing with QC

**Purpose**: Manual quality control in batch generation

**Workflow**:
```
[Generate Batch of 100] ──> [Process 4 at a time] ──> [Interactive Selector] ──> [Keep Good Ones]
                                    ↓
                            [Auto-continue next 4]
```

**Use Case**: Large-scale generation with human QC

---

## 11. 🎨 Style Transfer Selection

**Purpose**: Pick best style transfer result

**Workflow**:
```
Content Image + 4 Style Images ──> [Style Transfer] ──> [Interactive Selector] ──> [Best Result]
```

**Use Case**: Artistic style application

---

## 12. 🔍 Detail Level Picker

**Purpose**: Choose optimal detail level

**Workflow**:
```
Steps:
- 10 steps  ──┐
- 20 steps  ─┤
- 30 steps  ─┼──> [Interactive Selector] ──> [Speed vs Quality]
- 50 steps  ─┘
```

**Use Case**: Balance between speed and quality

---

## 13. 🎪 Latent Space Exploration

**Purpose**: Explore and select from latent interpolations

**Workflow**:
```
Latent A ──┬──> Interpolate (0.0)  ──┐
           ├──> Interpolate (0.33) ─┤
Latent B ──┼──> Interpolate (0.66) ─┼──> [Interactive Selector]
           └──> Interpolate (1.0)  ─┘
```

**Use Case**: Find sweet spot in latent space

---

## 14. 🎯 Inpainting Options

**Purpose**: Choose best inpainting result

**Workflow**:
```
Original + Mask + 4 Different Seeds ──> [Inpaint] ──> [Interactive Selector] ──> [Best Fix]
```

**Use Case**: Selective editing with multiple attempts

---

## 15. 🌈 Color Grading

**Purpose**: Select preferred color treatment

**Workflow**:
```
Base Image ──┬──> Warm tone    ──┐
             ├──> Cool tone    ─┤
             ├──> High contrast ─┼──> [Interactive Selector]
             └──> Vintage      ─┘
```

**Use Case**: Post-processing aesthetic selection

---

## Tips for Building Interactive Workflows

### 1. Batch Generation
Always generate multiple options to choose from (4-8 works well)

### 2. Clear Differences
Make sure variants are distinct enough to choose between

### 3. Meaningful Parameters
Vary parameters that make a real visual difference

### 4. Document Choices
Use Save Image node after selection to track what worked

### 5. Timeout Settings
- Quick choices: 60 seconds
- Careful review: 300 seconds (5 min)
- Batch processing: 600 seconds (10 min)

### 6. Sequential Selection
Chain multiple Interactive Selectors for multi-stage refinement

### 7. Parallel Exploration
Use multiple Interactive Selectors in parallel for different aspects

### 8. Integration Points
Good places to insert Interactive Selector:
- After KSampler (before decode)
- After VAE Decode (final images)
- After upscaling/refinement
- Before expensive operations (save compute)

---

## Custom Workflow Ideas

Share your creative uses:
- ✨ Texture selection for 3D
- 🎭 Character design iteration
- 🏗️ Architecture exploration
- 🎨 Logo variations
- 📸 Photo editing decisions
- 🎮 Game asset generation
- 🎪 Animation keyframe selection

The possibilities are endless!

---

**Ready to build?** Start with simple workflows and gradually add complexity.
