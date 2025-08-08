#!/usr/bin/env python
"""
Debug script to check Grain2 node knobs
Run this in Nuke's Script Editor to see what knobs are available
"""

def debug_grain2_knobs():
    """Debug function to check available knobs in Grain2 node"""
    try:
        import nuke
        nuke.tprint("=== Grain2 Node Knobs Debug ===")
        
        # Create a temporary Grain2 node
        grain = nuke.createNode('Grain2')
        
        # Get all knobs
        all_knobs = list(grain.knobs().keys())
        nuke.tprint(f"Total knobs in Grain2: {len(all_knobs)}")
        nuke.tprint(f"All knobs: {all_knobs}")
        
        # Look for specific knobs we're interested in
        important_knobs = [
            'mix', 'Mix', 'intensity', 'Intensity', 'opacity', 'Opacity',
            'red_size', 'green_size', 'blue_size',
            'red_i', 'green_i', 'blue_i',
            'red_m', 'green_m', 'blue_m'
        ]
        
        found_knobs = []
        missing_knobs = []
        
        for knob_name in important_knobs:
            if knob_name in all_knobs:
                found_knobs.append(knob_name)
                # Try to get the knob type and default value
                try:
                    knob = grain[knob_name]
                    value = knob.value()
                    knob_type = type(knob).__name__
                    nuke.tprint(f"✓ {knob_name}: {knob_type} = {value}")
                except Exception as e:
                    nuke.tprint(f"✓ {knob_name}: (error reading value: {e})")
            else:
                missing_knobs.append(knob_name)
        
        nuke.tprint(f"\nFound knobs: {found_knobs}")
        nuke.tprint(f"Missing knobs: {missing_knobs}")
        
        # Look for any knobs that might control mix/intensity
        mix_like_knobs = [k for k in all_knobs if any(word in k.lower() for word in ['mix', 'intensity', 'opacity', 'strength', 'amount'])]
        if mix_like_knobs:
            nuke.tprint(f"\nPossible mix/intensity knobs: {mix_like_knobs}")
        
        # Clean up - delete the temporary node
        nuke.delete(grain)
        
        nuke.tprint("=== Debug complete ===")
        
        return found_knobs, missing_knobs, mix_like_knobs
        
    except Exception as e:
        nuke.tprint(f"Error in debug: {e}")
        return None, None, None

# Run the debug function
if __name__ == "__main__":
    debug_grain2_knobs()
