"""
Final compositing automation for CG Blend Automation
Handles automatic merge node creation and final comp assembly
"""

import nuke
import nukescripts

def create_final_merge_menu(*args):
    """Menu callback to create final merge setup"""
    try:
        # Get CG adjustment chain output and plate
        cg_node = nuke.getInput('Enter CG adjustment chain output node name:', '')
        plate_node = nuke.getInput('Enter plate node name:', '')
        
        if not cg_node or not plate_node:
            nuke.message('Both CG node and plate node names are required.')
            return
        
        result = create_final_merge(cg_node, plate_node)
        if result:
            nuke.message(f'Final merge setup created successfully.\nMerge node: {result["merge_node"].name()}')
        
    except Exception as e:
        nuke.message(f'Error creating final merge: {str(e)}')
        nuke.tprint(f'Merge Automation Error: {str(e)}')

def create_final_merge(cg_node_name, plate_node_name, merge_operation='over'):
    """
    Create final merge setup with automatic positioning
    
    Args:
        cg_node_name: Name of the processed CG node
        plate_node_name: Name of the plate node
        merge_operation: Merge operation type ('over', 'plus', 'multiply', etc.)
    
    Returns:
        dict: Contains merge node and setup info
    """
    try:
        # Validate nodes exist
        cg_node = nuke.toNode(cg_node_name)
        plate_node = nuke.toNode(plate_node_name)
        
        if not cg_node:
            raise ValueError(f"CG node '{cg_node_name}' not found")
        if not plate_node:
            raise ValueError(f"Plate node '{plate_node_name}' not found")
        
        # Create merge node
        merge_node = nuke.createNode('Merge2')
        merge_node['operation'].setValue(merge_operation)
        merge_node['label'].setValue('CG_Final_Comp')
        
        # Connect inputs: A=plate (background), B=CG (foreground)
        merge_node.setInput(0, plate_node)  # A input
        merge_node.setInput(1, cg_node)     # B input
        
        # Position merge node appropriately
        cg_x = cg_node.xpos()
        cg_y = cg_node.ypos()
        plate_x = plate_node.xpos()
        plate_y = plate_node.ypos()
        
        # Position merge below the lower node
        merge_x = (cg_x + plate_x) // 2
        merge_y = max(cg_y, plate_y) + 100
        
        merge_node.setXYpos(merge_x, merge_y)
        
        # Create viewer connection
        viewer_node = nuke.createNode('Viewer')
        viewer_node.setInput(0, merge_node)
        viewer_node.setXYpos(merge_x, merge_y + 100)
        
        # Select the merge node for easy access
        nuke.selectAll()
        nuke.invertSelection()
        merge_node['selected'].setValue(True)
        
        nuke.tprint(f'Final merge created: {merge_node.name()}')
        
        return {
            'merge_node': merge_node,
            'viewer_node': viewer_node,
            'operation': merge_operation
        }
        
    except Exception as e:
        nuke.tprint(f'Error in create_final_merge: {str(e)}')
        raise

def create_advanced_merge_setup(cg_node_name, plate_node_name, options=None):
    """
    Create advanced merge setup with multiple passes
    
    Args:
        cg_node_name: Name of the processed CG node
        plate_node_name: Name of the plate node
        options: Dict with advanced options (shadows, reflections, etc.)
    """
    if options is None:
        options = {}
    
    try:
        base_merge = create_final_merge(cg_node_name, plate_node_name)
        
        # Add shadow pass if specified
        if options.get('shadow_pass'):
            shadow_merge = nuke.createNode('Merge2')
            shadow_merge['operation'].setValue('multiply')
            shadow_merge['label'].setValue('Shadow_Pass')
            # Connect shadow pass logic here
        
        # Add reflection pass if specified
        if options.get('reflection_pass'):
            reflection_merge = nuke.createNode('Merge2')
            reflection_merge['operation'].setValue('plus')
            reflection_merge['label'].setValue('Reflection_Pass')
            # Connect reflection pass logic here
        
        return base_merge
        
    except Exception as e:
        nuke.tprint(f'Error in advanced merge setup: {str(e)}')
        raise
