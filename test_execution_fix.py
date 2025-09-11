#!/usr/bin/env python3
"""
Test script to verify that test execution is working with the fixed context
"""

from test_config_serialization import TestConfigSerializer
from bs4 import BeautifulSoup

def test_execution_with_fixed_context():
    """Test execution with proper BeautifulSoup context."""
    print("Testing execution with fixed context...")
    
    # Load the heading HR grader configuration
    test_plan = TestConfigSerializer.load_from_file("legacy_grader_configs/heading_hr_grader.json")
    
    print(f"✅ Loaded: {test_plan.name}")
    
    # Read the perfect score test file
    test_file_path = "test_files/heading_hr_grader/perfect_score.html"
    
    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"✅ Read test file: {test_file_path}")
    except Exception as e:
        print(f"❌ Failed to read test file: {e}")
        return False
    
    # Create proper execution context (like the fixed GUI does)
    try:
        soup = BeautifulSoup(content, 'html.parser')
        context = {
            'file_path': test_file_path,
            'content': content,
            'html_content': content,
            'soup': soup,
            'url': f"file://{test_file_path}",
        }
        print("✅ Created execution context with BeautifulSoup")
    except Exception as e:
        print(f"❌ Failed to create context: {e}")
        return False
    
    # Execute the test plan
    try:
        results = test_plan.execute_plan(context)
        print(f"✅ Executed test plan, got {len(results)} results")
        
        # Display results
        total_score = 0
        total_max_score = 0
        
        for result in results:
            print(f"\n📊 Test: {result.test_name}")
            print(f"   Status: {'✓ PASS' if result.passed else '✗ FAIL'}")
            print(f"   Score: {result.score:.1f}/{result.max_score:.1f}")
            print(f"   Message: {result.message}")
            
            total_score += result.score
            total_max_score += result.max_score
            
            # Show child results if any
            if result.child_results:
                print(f"   Child Results:")
                for child in result.child_results:
                    status = '✓' if child.passed else '✗'
                    print(f"     {status} {child.test_name}: {child.score:.1f}/{child.max_score:.1f}")
        
        print(f"\n🎯 TOTAL SCORE: {total_score:.1f}/{total_max_score:.1f} ({(total_score/total_max_score)*100:.1f}%)")
        
        # Check if we got the expected perfect score
        if total_score == total_max_score:
            print("🎉 SUCCESS: Perfect score achieved!")
            return True
        else:
            print("⚠️  WARNING: Not a perfect score - some tests may have failed")
            return False
            
    except Exception as e:
        print(f"❌ Failed to execute test plan: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_execution_with_fixed_context()
    if success:
        print("\n✅ Test execution fix verified successfully!")
    else:
        print("\n❌ Test execution fix needs more work!")
