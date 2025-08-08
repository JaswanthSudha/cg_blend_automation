"""
Artist override UI panel for fine-tuning automation results
"""

import nuke
import nukescripts

def show_artist_panel(*args):
    """Show artist override panel"""
    try:
        # For initial implementation, use simple dialogs
        # Later upgrade to PySide custom panel
        show_simple_override_dialog()
    except Exception as e:
        nuke.message(f'Error showing artist panel: {str(e)}')
        nuke.tprint(f'Artist Panel Error: {str(e)}')

def show_simple_override_dialog():
    """Simple dialog-based artist overrides"""
    try:
        # Get the node to adjust
        node_name = nuke.getInput('Enter node name to adjust:', '')
        if not node_name:
            return
        
        node = nuke.toNode(node_name)
        if not node:
            nuke.message(f'Node "{node_name}" not found.')
            return
        
        # Show adjustment options based on node type
        if node.Class() == 'Grade':
            adjust_grade_node(node)
        elif node.Class() == 'ColorCorrect':
            adjust_colorcorrect_node(node)
        elif node.Class() == 'LightWrap':
            adjust_lightwrap_node(node)
        else:
            nuke.message(f'No preset adjustments for node type: {node.Class()}')
            
    except Exception as e:
        nuke.tprint(f'Error in artist override dialog: {str(e)}')

def adjust_grade_node(grade_node):
    """Provide artist overrides for Grade node"""
    try:
        current_multiply = grade_node['multiply'].value()
        
        new_multiply = nuke.getInput(f'Adjust Grade multiply (current: {current_multiply}):', str(current_multiply))
        if new_multiply:
            try:
                grade_node['multiply'].setValue(float(new_multiply))
                nuke.message(f'Grade multiply updated to: {new_multiply}')
            except ValueError:
                nuke.message('Invalid multiply value.')
                
    except Exception as e:
        nuke.tprint(f'Error adjusting Grade node: {str(e)}')

def adjust_colorcorrect_node(cc_node):
    """Provide artist overrides for ColorCorrect node"""
    try:
        current_gain = cc_node['gain'].value()
        
        new_gain = nuke.getInput(f'Adjust ColorCorrect gain (current: {current_gain}):', str(current_gain))
        if new_gain:
            try:
                cc_node['gain'].setValue(float(new_gain))
                nuke.message(f'ColorCorrect gain updated to: {new_gain}')
            except ValueError:
                nuke.message('Invalid gain value.')
                
    except Exception as e:
        nuke.tprint(f'Error adjusting ColorCorrect node: {str(e)}')

def adjust_lightwrap_node(lw_node):
    """Provide artist overrides for LightWrap node"""
    try:
        current_mix = lw_node['mix'].value()
        
        new_mix = nuke.getInput(f'Adjust LightWrap mix (current: {current_mix}):', str(current_mix))
        if new_mix:
            try:
                lw_node['mix'].setValue(float(new_mix))
                nuke.message(f'LightWrap mix updated to: {new_mix}')
            except ValueError:
                nuke.message('Invalid mix value.')
                
    except Exception as e:
        nuke.tprint(f'Error adjusting LightWrap node: {str(e)}')

# Future: PySide Panel Implementation
class CGBlendArtistPanel(nukescripts.PythonPanel):
    """Custom panel for artist overrides (future implementation)"""
    
    def __init__(self):
        nukescripts.PythonPanel.__init__(self, 'CG Blend Artist Controls', 'uk.co.thefoundry.CGBlendArtistPanel')
        
        # Add UI elements here
        self.node_selector = nuke.String_Knob('node_name', 'Node Name:')
        self.addKnob(self.node_selector)
        
        # Add adjustment knobs based on node types
        # Implementation details for future development
        
    def knobChanged(self, knob):
        # Handle knob changes
        pass
