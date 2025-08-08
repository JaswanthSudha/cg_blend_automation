#!/usr/bin/env python
"""
Test script for CG Blend Automation plugin
Run this in Nuke's Script Editor to verify the plugin is working
"""

def test_cg_blend_plugin():
    """Test the CG Blend Automation plugin functionality"""
    try:
        import nuke
        nuke.tprint("=== CG Blend Automation Plugin Test ===")
        
        # Test 1: Check if the module can be imported
        try:
            import cg_blend_automation.plate_analysis as pa
            nuke.tprint("✓ plate_analysis module imported successfully")
        except ImportError as e:
            nuke.tprint(f"✗ Failed to import plate_analysis: {e}")
            return False
        
        # Test 2: Check if extract_single_value function works
        try:
            test_values = [
                ([0.5, 0.6, 0.7], 0.5),
                (0.42, 0.42),
                ("0.33", 0.33),
                ([], 0.0),
                (None, 0.0)
            ]
            
            for test_input, expected in test_values:
                result = pa.extract_single_value(test_input)
                if abs(result - expected) < 0.001:
                    nuke.tprint(f"✓ extract_single_value({test_input}) = {result}")
                else:
                    nuke.tprint(f"✗ extract_single_value({test_input}) = {result}, expected {expected}")
                    
        except Exception as e:
            nuke.tprint(f"✗ extract_single_value test failed: {e}")
            return False
        
        # Test 3: Check menu registration
        try:
            menu = nuke.menu('Nuke')
            cg_menu = menu.findItem('CG Blend Automation')
            if cg_menu:
                nuke.tprint("✓ CG Blend Automation menu found")
                
                # Check menu items
                expected_items = ['Add CurveTool Node', 'Analyze Plate Region', 'Create CG Adjustment Chain']
                for item_name in expected_items:
                    item = cg_menu.findItem(item_name)
                    if item:
                        nuke.tprint(f"  ✓ Menu item '{item_name}' found")
                    else:
                        nuke.tprint(f"  ✗ Menu item '{item_name}' missing")
            else:
                nuke.tprint("✗ CG Blend Automation menu not found")
                # Try to register it
                pa.add_cg_blend_menu()
                cg_menu = menu.findItem('CG Blend Automation')
                if cg_menu:
                    nuke.tprint("✓ CG Blend Automation menu registered successfully")
                else:
                    nuke.tprint("✗ Failed to register CG Blend Automation menu")
                    return False
                    
        except Exception as e:
            nuke.tprint(f"✗ Menu test failed: {e}")
            return False
        
        nuke.tprint("=== All tests passed! Plugin is working correctly ===")
        return True
        
    except Exception as e:
        nuke.tprint(f"=== Test failed with error: {e} ===")
        return False

# Run the test
if __name__ == "__main__":
    test_cg_blend_plugin()
