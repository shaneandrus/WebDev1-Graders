#!/usr/bin/env python3
"""
Test script to verify that nodes with max_score=0 are now allowed
"""

from hierarchical_test_framework import AtomicTestNode, CompositeTestNode

def test_zero_score_validation():
    """Test that nodes with max_score=0 pass validation."""
    print("Testing zero score validation...")
    
    # Test atomic node with max_score=0 (should pass now)
    def dummy_test_function(context):
        return {"passed": True, "score": 0.0, "max_score": 0.0, "message": "Utility test"}
    
    atomic_node = AtomicTestNode(
        name="URL Fetch Test",
        description="Fetches content from URL",
        max_score=0.0,  # This should now be allowed
        test_function=dummy_test_function
    )
    
    print(f"✅ Created atomic node: {atomic_node.name}")
    
    # Validate atomic node
    atomic_errors = atomic_node.validate()
    if atomic_errors:
        print(f"❌ Atomic node validation failed: {atomic_errors}")
    else:
        print(f"✅ Atomic node validation passed!")
    
    # Test composite node with max_score=0 (should also pass now)
    composite_node = CompositeTestNode(
        name="Utility Suite",
        description="Collection of utility tests",
        max_score=0.0  # This should now be allowed
    )
    composite_node.add_child(atomic_node)

    print(f"✅ Created composite node: {composite_node.name}")
    
    # Validate composite node
    composite_errors = composite_node.validate()
    if composite_errors:
        print(f"❌ Composite node validation failed: {composite_errors}")
    else:
        print(f"✅ Composite node validation passed!")
    
    # Test negative score (should still fail)
    try:
        bad_atomic_node = AtomicTestNode(
            name="Bad Test",
            max_score=-1.0,  # This should still fail
            test_function=dummy_test_function
        )
        
        bad_errors = bad_atomic_node.validate()
        if bad_errors:
            print(f"✅ Negative score correctly rejected: {bad_errors[0]}")
        else:
            print(f"❌ Negative score was incorrectly allowed!")
            
    except Exception as e:
        print(f"✅ Negative score handling: {e}")
    
    print("\n" + "="*50)
    print("✅ Zero score validation test completed!")

if __name__ == "__main__":
    test_zero_score_validation()
