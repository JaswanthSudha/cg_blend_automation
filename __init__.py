"""
CG Blend Automation Plugin for Nuke

This plugin provides automated tools for seamlessly blending CG elements 
into real plates using intelligent color, lighting, and texture matching.

Key Features:
- Automated plate analysis using CurveTool regions
- Smart CG adjustment chain creation
- Batch processing capabilities
- Artist override controls
- Quality control and logging

Usage:
1. Add CurveTool Node - Connect to your plate and define analysis region
2. Analyze Plate Region - Extract color and lighting data from the region
3. Create CG Adjustment Chain - Build automated grading chain for CG element
4. Create Final Merge - Composite the adjusted CG with the plate
5. Use Batch Processor for multiple shots
6. Use Artist Panel for fine-tuning

Modules:
- plate_analysis: Core analysis and chain creation
- merge_automation: Final compositing automation
- batch_processor: Batch processing for multiple shots
- ui_panel: Artist override interface
- quality_control: QC and logging utilities
- config: Configuration settings
"""

__version__ = "1.0.0"
__author__ = "CG Blend Automation"

def setup_menu():
    """
    Safely create the CG Blend Automation menu after Nuke is fully loaded.
    Call this function from Nuke's script editor or after startup.
    """
    try:
        from . import plate_analysis
        plate_analysis.add_cg_blend_menu()
        return True
    except Exception as e:
        import nuke
        nuke.tprint('Failed to setup CG Blend Automation menu: {}'.format(e))
        return False

def setup_plugin():
    """Setup function for manual plugin initialization"""
    try:
        import nuke
        nuke.tprint("CG Blend Automation plugin initialized successfully")
        return setup_menu()
    except Exception as e:
        import nuke
        nuke.tprint(f"Error initializing CG Blend Automation plugin: {e}")
        return False

# Auto-setup when imported
try:
    setup_plugin()
except:
    pass  # Fail silently during import, menu will be set up by init.py lazy loading
