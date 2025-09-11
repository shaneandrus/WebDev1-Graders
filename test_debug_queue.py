#!/usr/bin/env python3
"""
Test script to verify debug queue building functionality
"""

from test_config_serialization import TestConfigSerializer
from hierarchical_test_framework import CompositeTestNode

def test_debug_queue_building():
    """Test the debug queue building logic."""
    print("Testing debug queue building...")
    
    # Load a test configuration
    test_plan = TestConfigSerializer.load_from_file("legacy_grader_configs/heading_hr_grader.json")
    
    print(f"✅ Loaded: {test_plan.name}")
    print(f"📊 Root nodes: {test_plan.root_nodes}")
    print(f"🔧 Total nodes: {len(test_plan.executor.test_registry)}")
    
    # Build execution queue (similar to GUI logic)
    execution_queue = []
    
    def add_node_to_queue(node_id):
        """Recursively add nodes to execution queue."""
        if node_id in test_plan.executor.test_registry:
            node = test_plan.executor.test_registry[node_id]
            
            # Check if it's a composite node (has children)
            if isinstance(node, CompositeTestNode) and node.children:
                # For composite nodes, add children first, then the composite
                for child in node.children:
                    add_node_to_queue(child.node_id)
                execution_queue.append(node_id)
            else:
                # Add atomic nodes to queue
                execution_queue.append(node_id)
    
    # Start with root nodes
    for root_id in test_plan.root_nodes:
        add_node_to_queue(root_id)
    
    print(f"\n🎯 Debug execution queue ({len(execution_queue)} steps):")
    for i, node_id in enumerate(execution_queue, 1):
        node = test_plan.executor.test_registry[node_id]
        node_type = "🔧 Atomic" if not isinstance(node, CompositeTestNode) else "📦 Composite"
        print(f"  Step {i:2d}: {node_type} - {node.name} ({node_id})")
    
    return execution_queue

if __name__ == "__main__":
    queue = test_debug_queue_building()
    print(f"\n✅ Debug queue built successfully with {len(queue)} steps!")
