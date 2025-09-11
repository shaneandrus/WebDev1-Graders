#!/usr/bin/env python3
"""
Test script to verify debug tree initialization
"""

from test_config_serialization import TestConfigSerializer
from hierarchical_test_framework import TestResult, CompositeTestNode

def test_debug_tree_creation():
    """Test creating initial debug tree structure."""
    print("Testing debug tree creation...")
    
    # Load the heading HR grader configuration
    test_plan = TestConfigSerializer.load_from_file("legacy_grader_configs/heading_hr_grader.json")
    
    print(f"✅ Loaded: {test_plan.name}")
    
    def create_initial_result(node):
        """Create an initial 'not started' result for a test node."""
        
        # Create child results for composite nodes
        child_results = []
        if isinstance(node, CompositeTestNode):
            for child in node.children:
                child_result = create_initial_result(child)
                child_results.append(child_result)
        
        return TestResult(
            test_id=node.node_id,
            test_name=node.name,
            passed=False,
            score=0.0,
            max_score=node.max_score,
            message="Not started",
            child_results=child_results
        )
    
    def print_result_tree(result, indent=0):
        """Print the result tree structure."""
        prefix = "  " * indent
        status = "⏳" if result.message == "Not started" else ("✓" if result.passed else "✗")
        print(f"{prefix}{status} {result.test_name}: {result.score:.1f}/{result.max_score:.1f}")
        
        for child in result.child_results:
            print_result_tree(child, indent + 1)
    
    # Create initial results for all root nodes
    print(f"\n🌳 Initial debug tree structure:")
    print("=" * 50)
    
    for root_id in test_plan.root_nodes:
        if root_id in test_plan.executor.test_registry:
            root_node = test_plan.executor.test_registry[root_id]
            initial_result = create_initial_result(root_node)
            print_result_tree(initial_result)
    
    print("\n" + "=" * 50)
    print("✅ Debug tree structure created successfully!")
    
    # Calculate total max score
    total_max_score = sum(
        test_plan.executor.test_registry[root_id].max_score 
        for root_id in test_plan.root_nodes
        if root_id in test_plan.executor.test_registry
    )
    print(f"📊 Total max score: {total_max_score:.1f}")

if __name__ == "__main__":
    test_debug_tree_creation()
