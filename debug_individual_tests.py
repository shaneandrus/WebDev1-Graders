#!/usr/bin/env python3
"""
Debug script to test individual atomic test components
"""

from test_config_serialization import TestConfigSerializer
from bs4 import BeautifulSoup

def debug_individual_tests():
    """Debug individual test execution."""
    print("Debugging individual test execution...")
    
    # Load the heading HR grader configuration
    test_plan = TestConfigSerializer.load_from_file("legacy_grader_configs/heading_hr_grader.json")
    
    print(f"✅ Loaded: {test_plan.name}")
    
    # Read the perfect score test file
    test_file_path = "test_files/heading_hr_grader/perfect_score.html"
    
    with open(test_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"✅ Read test file: {test_file_path}")
    print(f"📄 Content preview: {content[:200]}...")
    
    # Create proper execution context
    soup = BeautifulSoup(content, 'html.parser')
    context = {
        'file_path': test_file_path,
        'content': content,
        'html_content': content,
        'soup': soup,
        'url': f"file://{test_file_path}",
    }
    
    print("✅ Created execution context with BeautifulSoup")
    print(f"🔍 Soup object type: {type(soup)}")
    print(f"🔍 Found tags: {[tag.name for tag in soup.find_all()][:10]}")
    
    # Test individual atomic nodes
    atomic_tests = [
        'h1_exists_test',
        'h2_exists_test', 
        'h3_exists_test',
        'hr_test',
        'p_test',
        'doctype_test',
        'html_tag_test',
        'head_tag_test',
        'body_tag_test'
    ]
    
    print(f"\n🧪 Testing {len(atomic_tests)} individual atomic tests:")
    print("=" * 60)
    
    for test_id in atomic_tests:
        if test_id in test_plan.executor.test_registry:
            test_node = test_plan.executor.test_registry[test_id]
            print(f"\n🔬 Testing: {test_node.name} ({test_id})")
            print(f"   Type: {type(test_node).__name__}")
            print(f"   Max Score: {test_node.max_score}")
            
            try:
                # Execute the individual test
                result = test_node.execute(context)
                
                status = "✅ PASS" if result.passed else "❌ FAIL"
                print(f"   Result: {status}")
                print(f"   Score: {result.score:.2f}/{result.max_score:.2f}")
                print(f"   Message: {result.message}")
                
                if hasattr(result, 'details') and result.details:
                    print(f"   Details: {result.details}")
                    
            except Exception as e:
                print(f"   ❌ ERROR: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"❌ Test {test_id} not found in registry")
    
    print("\n" + "=" * 60)
    print("🔍 Manual verification of HTML content:")
    
    # Manual checks
    has_doctype = '<!DOCTYPE html>' in content.upper()
    has_h1 = soup.find('h1') is not None
    has_h2 = soup.find('h2') is not None  
    has_h3 = soup.find('h3') is not None
    has_hr = soup.find('hr') is not None
    has_p = soup.find('p') is not None
    has_html = soup.find('html') is not None
    has_head = soup.find('head') is not None
    has_body = soup.find('body') is not None
    
    print(f"DOCTYPE: {'✅' if has_doctype else '❌'} {has_doctype}")
    print(f"H1 tag: {'✅' if has_h1 else '❌'} {has_h1}")
    print(f"H2 tag: {'✅' if has_h2 else '❌'} {has_h2}")
    print(f"H3 tag: {'✅' if has_h3 else '❌'} {has_h3}")
    print(f"HR tag: {'✅' if has_hr else '❌'} {has_hr}")
    print(f"P tag:  {'✅' if has_p else '❌'} {has_p}")
    print(f"HTML tag: {'✅' if has_html else '❌'} {has_html}")
    print(f"HEAD tag: {'✅' if has_head else '❌'} {has_head}")
    print(f"BODY tag: {'✅' if has_body else '❌'} {has_body}")

if __name__ == "__main__":
    debug_individual_tests()
