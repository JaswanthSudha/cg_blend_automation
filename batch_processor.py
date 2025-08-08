"""
Batch processing automation for multiple shots/elements
"""

import nuke
import nukescripts
import os

def show_batch_processor_ui(*args):
    """Show batch processor UI"""
    try:
        # For now, use simple dialogs. Later upgrade to PySide panel
        process_batch_simple()
    except Exception as e:
        nuke.message(f'Error in batch processor: {str(e)}')
        nuke.tprint(f'Batch Processor Error: {str(e)}')

def process_batch_simple():
    """Simple batch processing using dialogs"""
    try:
        # Get list of node pairs to process
        pairs_input = nuke.getInput('Enter CG,Plate node pairs (one per line, comma-separated):', 
                                   'CG_Element1,Plate_Read1\\nCG_Element2,Plate_Read2')
        
        if not pairs_input:
            nuke.message('No node pairs provided.')
            return
        
        # Parse input
        pairs = []
        for line in pairs_input.strip().split('\\n'):
            if ',' in line:
                cg_name, plate_name = [x.strip() for x in line.split(',', 1)]
                pairs.append((cg_name, plate_name))
        
        if not pairs:
            nuke.message('No valid node pairs found.')
            return
        
        # Process each pair
        results = []
        for i, (cg_name, plate_name) in enumerate(pairs):
            try:
                nuke.tprint(f'Processing pair {i+1}/{len(pairs)}: {cg_name}, {plate_name}')
                result = process_single_pair(cg_name, plate_name)
                results.append(result)
            except Exception as e:
                nuke.tprint(f'Error processing pair {cg_name}, {plate_name}: {str(e)}')
                results.append({'error': str(e)})
        
        # Show summary
        success_count = len([r for r in results if 'error' not in r])
        nuke.message(f'Batch processing complete.\\nSuccessful: {success_count}/{len(pairs)}')
        
    except Exception as e:
        nuke.tprint(f'Error in batch processing: {str(e)}')
        raise

def process_single_pair(cg_name, plate_name):
    """Process a single CG/plate pair through the full pipeline"""
    try:
        # Import required modules
        import cg_blend_automation.plate_analysis as plate_analysis
        import cg_blend_automation.merge_automation as merge_automation
        
        # Step 1: Create CurveTool for plate analysis
        curvetool_result = plate_analysis.add_curvetool_node()
        if not curvetool_result:
            raise ValueError("Failed to create CurveTool")
        
        curvetool_name = curvetool_result['curvetool_node'].name()
        
        # Step 2: Analyze plate (assuming region is already set)
        # Note: In real batch processing, you'd need to automate region selection
        analysis_result = plate_analysis.analyze_plate_region(curvetool_name)
        
        # Step 3: Create CG adjustment chain
        chain_result = plate_analysis.create_cg_adjustment_chain(cg_name, curvetool_name)
        
        # Step 4: Create final merge
        final_chain_node = chain_result['chain_output']
        merge_result = merge_automation.create_final_merge(
            final_chain_node.name(), plate_name
        )
        
        return {
            'cg_name': cg_name,
            'plate_name': plate_name,
            'curvetool': curvetool_name,
            'analysis': analysis_result,
            'chain_output': final_chain_node.name(),
            'merge_node': merge_result['merge_node'].name(),
            'success': True
        }
        
    except Exception as e:
        nuke.tprint(f'Error processing single pair {cg_name}, {plate_name}: {str(e)}')
        raise

def export_batch_results(results, filepath):
    """Export batch processing results to file"""
    try:
        with open(filepath, 'w') as f:
            f.write('CG Blend Automation Batch Results\\n')
            f.write('=' * 40 + '\\n\\n')
            
            for i, result in enumerate(results):
                f.write(f'Pair {i+1}:\\n')
                if 'error' in result:
                    f.write(f'  ERROR: {result["error"]}\\n')
                else:
                    f.write(f'  CG Node: {result["cg_name"]}\\n')
                    f.write(f'  Plate Node: {result["plate_name"]}\\n')
                    f.write(f'  Merge Node: {result["merge_node"]}\\n')
                    f.write(f'  Analysis: R={result["analysis"]["avg_r"]:.3f}, G={result["analysis"]["avg_g"]:.3f}, B={result["analysis"]["avg_b"]:.3f}\\n')
                f.write('\\n')
                
    except Exception as e:
        nuke.tprint(f'Error exporting batch results: {str(e)}')
