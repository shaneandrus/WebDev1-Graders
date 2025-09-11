#!/usr/bin/env python3
"""
Debug script to check hierarchy loading
"""

import json
from test_config_serialization import TestConfigSerializer
from hierarchical_test_framework import CompositeTestNode

def debug_hierarchy(config_file):
    """Debug the hierarchy loading process."""
    print(f"Debugging hierarchy for: {config_file}")
    
    try:
        # Load the configuration
        test_plan = TestConfigSerializer.load_from_file(config_file)
        
        print(f"\n✅ Test plan loaded: {test_plan.name}")
        print(f"📊 Root nodes: {len(test_plan.root_nodes)}")
        print(f"🔧 Total registered nodes: {len(test_plan.executor.test_registry)}")
        
        print(f"\n📋 Root node IDs: {test_plan.root_nodes}")
        
        # Check each root node
        for root_id in test_plan.root_nodes:
            if root_id in test_plan.executor.test_registry:
                root_node = test_plan.executor.test_registry[root_id]
                print(f"\n🌳 Root Node: {root_id}")
                print(f"   Type: {type(root_node).__name__}")
                print(f"   Name: {root_node.name}")
                
                if isinstance(root_node, CompositeTestNode):
                    print(f"   Children count: {len(root_node.children)}")
                    print(f"   Children IDs: {[child.node_id for child in root_node.children]}")
                    
                    # Check each child
                    for i, child in enumerate(root_node.children):
                        print(f"     Child {i+1}: {child.node_id} ({type(child).__name__}) - {child.name}")
                        
                        if isinstance(child, CompositeTestNode):
                            print(f"       Grandchildren: {len(child.children)}")
                            for j, grandchild in enumerate(child.children):
                                print(f"         Grandchild {j+1}: {grandchild.node_id} ({type(grandchild).__name__}) - {grandchild.name}")
                else:
                    print(f"   Atomic node - no children")
            else:
                print(f"❌ Root node {root_id} not found in registry!")
        
        # Check all registered nodes
        print(f"\n📝 All registered nodes:")
        for node_id, node in test_plan.executor.test_registry.items():
            node_type = type(node).__name__
            children_count = len(node.children) if isinstance(node, CompositeTestNode) else 0
            print(f"   {node_id}: {node_type} - {node.name} (children: {children_count})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Test the first configuration
    success = debug_hierarchy("legacy_grader_configs/my_first_webpage_grader.json")
    
    if success:
        print("\n🎉 Hierarchy debugging complete!")
    else:
        print("\n💥 Hierarchy debugging failed!")
