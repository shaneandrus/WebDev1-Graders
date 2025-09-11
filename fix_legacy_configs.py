#!/usr/bin/env python3
"""
Quick script to fix the legacy grader configurations to use the correct format
"""

import json
import os

def convert_nested_to_flat_format(config):
    """Convert nested configuration format to flat format expected by serializer."""
    if "test_plan" not in config:
        return config  # Already in correct format
    
    test_plan = config["test_plan"]
    
    # Create the new flat format
    new_config = {
        "name": test_plan["name"],
        "description": test_plan["description"],
        "version": "1.0",
        "author": "Legacy Grader Migration",
        "metadata": {
            "max_score": test_plan.get("max_score", 40),
            "original_function": test_plan["name"].lower().replace(" ", "_")
        },
        "root_nodes": [],
        "nodes": {}
    }
    
    def process_node(node, parent_id=None):
        """Process a node and its children recursively."""
        node_id = node["node_id"]
        
        # Create the flat node structure
        flat_node = {
            "node_id": node_id,
            "node_type": node["node_type"],
            "name": node["name"],
            "description": node["description"],
            "max_score": node.get("max_score", 1.0)
        }
        
        # Add type-specific properties
        if node["node_type"] == "CompositeTestNode":
            flat_node["aggregation_strategy"] = node.get("aggregation_strategy", "weighted_average")
            flat_node["children"] = []
        
        # Add properties from the original node
        if "properties" in node:
            for key, value in node["properties"].items():
                flat_node[key] = value
        
        # Add direct properties (for nodes that have them at root level)
        for key, value in node.items():
            if key not in ["node_id", "node_type", "name", "description", "max_score", "children", "properties", "aggregation_strategy"]:
                flat_node[key] = value
        
        # Add to nodes dict
        new_config["nodes"][node_id] = flat_node
        
        # Process children
        if "children" in node:
            child_ids = []
            for child in node["children"]:
                child_id = process_node(child, node_id)
                child_ids.append(child_id)
            flat_node["children"] = child_ids
        
        # Add to root nodes if no parent
        if parent_id is None:
            new_config["root_nodes"].append(node_id)
        
        return node_id
    
    # Process all root nodes
    for root_node in test_plan["root_nodes"]:
        process_node(root_node)
    
    return new_config

def fix_config_file(filepath):
    """Fix a single configuration file."""
    print(f"Fixing {filepath}...")
    
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
        
        # Convert to correct format
        fixed_config = convert_nested_to_flat_format(config)
        
        # Write back to file
        with open(filepath, 'w') as f:
            json.dump(fixed_config, f, indent=2)
        
        print(f"✅ Fixed {filepath}")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing {filepath}: {e}")
        return False

def main():
    """Fix all legacy grader configuration files."""
    config_dir = "legacy_grader_configs"
    
    if not os.path.exists(config_dir):
        print(f"❌ Directory {config_dir} not found")
        return
    
    files_to_fix = []
    for filename in os.listdir(config_dir):
        if filename.endswith('.json') and filename != 'README.md':
            filepath = os.path.join(config_dir, filename)
            files_to_fix.append(filepath)
    
    if not files_to_fix:
        print("No JSON files found to fix")
        return
    
    print(f"Found {len(files_to_fix)} configuration files to fix:")
    for filepath in files_to_fix:
        print(f"  - {filepath}")
    
    print("\nFixing files...")
    
    success_count = 0
    for filepath in files_to_fix:
        if fix_config_file(filepath):
            success_count += 1
    
    print(f"\n🎉 Successfully fixed {success_count}/{len(files_to_fix)} configuration files!")

if __name__ == "__main__":
    main()
