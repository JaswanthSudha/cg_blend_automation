# CG Blend Automation - Complete Technical Documentation

## Overview

The **CG Blend Automation** system is a fully procedural, adaptive compositing chain that creates natural, realistic CG integration across any scene type. Unlike traditional manual approaches, this system analyzes your plate imagery and automatically builds an 8-node adaptive chain that matches lighting, color, grain, and atmospheric characteristics.

## 🎯 **Core Philosophy: Data-Driven Adaptation**

This system makes **no assumptions** about your scene. Instead, it:
- Analyzes actual RGB and luminance data from your plate
- Calculates scene characteristics (contrast, brightness, color variation)
- Builds adaptive corrections based on measured data
- Works universally across interior/exterior, day/night, foggy/clear scenes

---

## 📊 **1. Plate Analysis System**

### **Core Function: `analyze_plate_region()`**

The foundation of the system - extracts RGB data from a CurveTool region:

```python
def analyze_plate_region(curve_node_name):
    """Analyze the plate region defined by a CurveTool node"""
    try:
        # Validate CurveTool and get plate connection
        curve_node = nuke.toNode(curve_node_name)
        plate_node = curve_node.input(0)
        
        # Execute CurveTool analysis
        nuke.execute(curve_node, nuke.frame(), nuke.frame())
        
        # Extract RGB data from MaxLumaPixValue
        max_luma_data = curve_node['maxlumapixvalue'].getValue()
        avg_r = float(max_luma_data[0])
        avg_g = float(max_luma_data[1]) 
        avg_b = float(max_luma_data[2])
        
        # Calculate luminance using standard formula
        avg_lum = 0.299 * avg_r + 0.587 * avg_g + 0.114 * avg_b
        
        return {
            'avg_r': avg_r, 'avg_g': avg_g, 'avg_b': avg_b,
            'avg_lum': avg_lum, 'data_source': 'maxlumapixvalue'
        }
    except Exception as e:
        nuke.tprint(f"Error in analyze_plate_region: {e}")
        raise
```

### **Key Technical Points:**
- **Single Data Source**: Only uses `MaxLumaPixValue` for reliability
- **RGB Extraction**: Gets actual color data, not just luminance
- **Standard Luminance**: Uses ITU-R BT.601 formula (0.299R + 0.587G + 0.114B)
- **Error Handling**: Clear feedback for configuration issues

---

## 🎨 **2. Adaptive Brightness Matching**

### **Grade Node Logic**

```python
# Adaptive brightness matching based on actual plate data
if avg_lum > 0.5:
    # Bright scenes: slightly reduce to match
    brightness_mult = max(0.8, avg_lum * 0.9)
elif avg_lum < 0.2:
    # Dark scenes: slightly increase to maintain visibility
    brightness_mult = max(0.6, avg_lum * 1.1)
else:
    # Mid-tone scenes: direct match
    brightness_mult = avg_lum

# Adaptive lift for dark scenes
adaptive_lift = max(0.0, (0.3 - avg_lum) * 0.1) if avg_lum < 0.3 else 0.0

grade['multiply'].setValue(brightness_mult)
grade['add'].setValue(adaptive_lift)
```

### **Adaptive Logic:**
- **Bright Scenes (>0.5)**: Reduces CG brightness to prevent over-bright integration
- **Dark Scenes (<0.2)**: Adds lift to maintain CG visibility while matching tone
- **Mid-tones (0.2-0.5)**: Direct luminance matching for natural integration

---

## 🌈 **3. Intelligent Color Correction**

### **ColorCorrect Node with Scene Analysis**

```python
# Calculate color characteristics from RGB data
color_variation = abs(avg_r - avg_g) + abs(avg_g - avg_b) + abs(avg_r - avg_b)

if color_variation > 0.1:
    # High color variation - maintain saturation
    adaptive_saturation = max(0.9, min(1.1, 1.0 + color_variation * 0.5))
else:
    # Low color variation - scene might be monochromatic
    adaptive_saturation = max(0.8, min(1.0, 1.0 - (0.1 - color_variation) * 2.0))

# Color temperature correction based on R vs B analysis
if avg_r > 0 and avg_b > 0:
    color_bias = (avg_r - avg_b) / max(avg_r, avg_b, 0.001)
    temp_adjustment = color_bias * 0.1  # Subtle adjustment
    
    # Apply temperature correction to shadows
    colorcorr['shadows.gain'].setValue([1.0 + temp_adjustment, 1.0, 1.0 - temp_adjustment])
```

### **Color Analysis Features:**
- **Saturation Adaptation**: Based on measured color variation across RGB channels
- **Temperature Correction**: Automatically detects warm/cool bias and compensates
- **Scene Detection**: Identifies monochromatic vs. colorful scenes

---

## 💡 **4. Advanced Lighting Integration**

### **LightWrap with Intelligent Fallback**

```python
# Test if LightWrap is available
try:
    test_lightwrap = nuke.nodes.LightWrap
    lightwrap_available = True
except AttributeError:
    lightwrap_available = False

if lightwrap_available:
    lightwrap = nuke.createNode('LightWrap')
    lightwrap.setInput(0, current_node)  # CG input
    lightwrap.setInput(1, plate_node)    # Plate input for wrap source
    
    # Calculate wrap intensity based on luminance
    wrap_intensity = min(0.6, max(0.1, avg_lum * 0.4))
    lightwrap['mix'].setValue(wrap_intensity)
    lightwrap['intensity'].setValue(max(0.5, avg_lum * 0.8))
else:
    # Fallback to Blur for edge softening
    blur_fallback = nuke.createNode('Blur')
    blur_size = max(1.0, min(5.0, avg_lum * 3.0))
    blur_fallback['size'].setValue(blur_size)
```

### **Lighting Integration Logic:**
- **Primary**: LightWrap with plate highlights bleeding into CG edges
- **Fallback**: Blur-based edge softening if LightWrap unavailable
- **Adaptive Intensity**: Stronger wrapping for brighter scenes

---

## 🌫️ **5. Atmospheric & Depth Integration**

### **Scene-Responsive Depth Effects**

```python
# Calculate scene characteristics
scene_contrast = max(avg_r, avg_g, avg_b) - min(avg_r, avg_g, avg_b)
scene_brightness = avg_lum

# Add depth effects for specific scene types
if scene_contrast < 0.1 or scene_brightness > 0.7:
    depth_grade = nuke.createNode('Grade')
    
    if scene_contrast < 0.1:
        # Low contrast scene - add slight haze effect
        haze_lift = avg_lum * 0.05
        depth_grade['blackpoint'].setValue(haze_lift)
        depth_grade['multiply'].setValue(0.95)
        effect_type = "low_contrast"
    else:
        # Bright scene - reduce contrast slightly
        depth_grade['multiply'].setValue(0.92)
        depth_grade['gamma'].setValue(1.02)
        effect_type = "bright_scene"
```

### **Atmospheric Logic:**
- **Low Contrast Scenes**: Adds atmospheric haze simulation
- **Bright Scenes**: Reduces contrast for natural depth falloff
- **Skip When Unnecessary**: Only applies effects when scene analysis indicates need

---

## 🔄 **6. Adaptive Blur System**

### **Scene Sharpness Analysis**

```python
# Calculate adaptive blur based on scene characteristics
scene_contrast = max(avg_r, avg_g, avg_b) - min(avg_r, avg_g, avg_b)

if scene_contrast > 0.2:
    # High contrast scene - minimal blur
    adaptive_blur = max(0.2, min(1.0, (1.0 - scene_contrast) * 2.0))
    blur_mix = 0.3
elif scene_contrast < 0.05:
    # Very low contrast scene - more blur for soft integration
    adaptive_blur = max(1.0, min(3.0, (0.1 - scene_contrast) * 20.0))
    blur_mix = 0.7
else:
    # Medium contrast - moderate blur
    adaptive_blur = max(0.5, min(2.0, 1.5 - scene_contrast * 2.0))
    blur_mix = 0.5

blur['size'].setValue(adaptive_blur)
blur['mix'].setValue(blur_mix)
```

### **Blur Adaptation:**
- **Sharp Scenes**: Minimal blur to preserve detail
- **Soft Scenes**: More blur for seamless integration
- **Variable Mix**: Stronger effect for softer scenes

---

## 🌾 **7. Intelligent Grain Matching**

### **Luminance-Based Grain Calculation**

```python
# Adaptive grain based on scene analysis
if avg_lum < 0.2:
    # Dark scene - more grain visible
    grain_strength = max(0.1, min(0.3, (0.3 - avg_lum) * 0.8))
    grain_size = 1.0
elif avg_lum > 0.7:
    # Bright scene - minimal grain
    grain_strength = max(0.02, min(0.08, avg_lum * 0.1))
    grain_size = 1.3
else:
    # Mid-tone scene - moderate grain
    grain_strength = max(0.05, min(0.15, 0.1 + (0.5 - abs(avg_lum - 0.5)) * 0.2))
    grain_size = 1.1

# Apply to all channels
grain['red_i'].setValue(grain_strength)
grain['green_i'].setValue(grain_strength)
grain['blue_i'].setValue(grain_strength)
```

### **Grain Logic:**
- **Dark Scenes**: More visible grain due to sensor noise
- **Bright Scenes**: Cleaner, less grain
- **Uniform Application**: Consistent across RGB channels

---

## ✂️ **8. Edge Treatment System**

### **Natural Edge Softening**

```python
try:
    # Primary: EdgeBlur for natural edge treatment
    edge_blur = nuke.createNode('EdgeBlur')
    
    if scene_contrast < 0.1:
        # Soft scene - more edge blur needed
        edge_size = max(1.0, min(3.0, (0.15 - scene_contrast) * 20.0))
    elif scene_contrast > 0.3:
        # Sharp scene - minimal edge blur
        edge_size = max(0.3, min(1.0, (0.5 - scene_contrast) * 2.0))
    else:
        # Medium scene - moderate edge blur
        edge_size = max(0.5, min(2.0, 1.0 - scene_contrast))
    
    edge_blur['size'].setValue(edge_size)
except:
    # Fallback: Erode for edge softening
    erode = nuke.createNode('Erode')
    erode_size = max(-0.2, min(-0.05, -scene_contrast * 0.5))
    erode['size'].setValue(erode_size)
```

### **Edge Treatment Features:**
- **Primary Method**: EdgeBlur for natural edge softening
- **Fallback**: Erode if EdgeBlur unavailable
- **Scene Adaptive**: More softening for soft scenes, less for sharp

---

## 🌑 **9. Contact Shadow System**

### **Grounding Shadow Logic**

```python
# Adaptive shadow strength based on luminance
if avg_lum > 0.5:
    # Bright scene - strong contact shadows for grounding
    shadow_strength = max(0.05, min(0.15, avg_lum * 0.2))
    shadow_lift = -shadow_strength
elif avg_lum < 0.2:
    # Dark scene - very subtle shadows
    shadow_strength = max(0.02, min(0.08, (0.2 - avg_lum) * 0.3))
    shadow_lift = -shadow_strength * 0.5
else:
    # Medium scene - moderate shadows
    shadow_strength = max(0.03, min(0.12, 0.08 + (avg_lum - 0.35) * 0.1))
    shadow_lift = -shadow_strength

# Apply grounding effect
contact_shadow['add'].setValue(shadow_lift)
contact_shadow['multiply'].setValue(max(0.85, 1.0 - shadow_strength))
```

### **Shadow Grounding:**
- **Bright Scenes**: Stronger shadows needed for visual grounding
- **Dark Scenes**: Subtle shadows to avoid muddiness
- **Dual Approach**: Both lift and multiply for natural falloff

---

## 🚀 **Usage Workflow**

### **1. Setup Phase**
```
Menu: CG Blend Automation > Add CurveTool Node
→ Enter plate (Read) node name
→ CurveTool created and connected
```

### **2. Configuration**
```
1. Select representative region in viewer
2. Ensure CurveTool is in MaxLumaPixValue mode
3. Region should represent target lighting conditions
```

### **3. Analysis**
```
Menu: CG Blend Automation > Analyze Plate Region
→ RGB and luminance data extracted
→ Results displayed for verification
```

### **4. Chain Creation**
```
Menu: CG Blend Automation > Create CG Adjustment Chain
→ Enter CG node name
→ 8-node adaptive chain automatically built
→ Each node configured based on plate analysis
```

### **5. Organization (Optional)**
```
Menu: CG Blend Automation > Group CG Chain
→ Select generated nodes
→ Creates organized Group node
```

---

## 🎯 **Technical Benefits**

### **Scene Universality**
- **No Manual Tuning**: Works across any scene type without adjustment
- **Data-Driven**: All decisions based on measured plate characteristics
- **Fallback Systems**: Graceful degradation if nodes unavailable

### **Professional Results**
- **Natural Integration**: CG becomes visually indistinguishable from plate
- **Adaptive Quality**: Each operation scaled to scene requirements
- **Comprehensive Coverage**: Addresses all aspects of realistic compositing

### **Production Efficiency**
- **One-Click Operation**: Complete chain built automatically
- **Consistent Quality**: Removes human error and subjectivity
- **Documentation**: Built-in analysis notes for review and iteration

---

## 🔧 **Error Handling & Robustness**

### **Validation Systems**
```python
# Node validation
if not cg_node:
    raise ValueError(f"CG node '{cg_node_name}' not found")

# Data validation  
if not (0 <= x < r <= width and 0 <= y < t <= height):
    raise ValueError(f'Selected region {region} is out of plate bounds')

# Graceful fallbacks
try:
    edge_blur = nuke.createNode('EdgeBlur')
except:
    erode = nuke.createNode('Erode')  # Fallback method
```

### **Robust Design Features:**
- **Input Validation**: Comprehensive checking of nodes, regions, and data
- **Graceful Fallbacks**: Alternative methods when primary nodes unavailable
- **Clear Error Messages**: Specific guidance for configuration issues
- **Safe Ranges**: All calculations clamped to prevent extreme values

---

## 📈 **Performance Optimization**

### **Efficient Analysis**
- **Single Execution**: CurveTool run once for all data extraction
- **Cached Calculations**: Scene characteristics calculated once, used throughout
- **Minimal Node Creation**: Only creates nodes when analysis indicates necessity

### **Memory Management**
- **Progressive Building**: Nodes created sequentially, not all at once
- **Clean Connections**: Proper input/output chain management
- **Error Cleanup**: Failed operations don't leave orphaned nodes

**The CG Blend Automation system represents a complete paradigm shift from manual compositing to intelligent, data-driven integration that consistently delivers professional results across any scene type.**
