#!/usr/bin/env python3
"""
Test script to validate SingleTagExistsTestNode functionality
"""

from atomic_test_components import SingleTagExistsTestNode
from bs4 import BeautifulSoup

def test_single_tag_exists():
    """Test the SingleTagExistsTestNode with various HTML tags."""
    
    # Test HTML content
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Page</title>
    </head>
    <body>
        <h1>Main Heading</h1>
        <p>This is a paragraph.</p>
        <img src="test.jpg" alt="Test Image">
        <table>
            <tr><td>Cell 1</td><td>Cell 2</td></tr>
        </table>
    </body>
    </html>
    """
    
    soup = BeautifulSoup(html_content, 'html.parser')
    context = {
        'html_content': html_content,
        'soup': soup
    }
    
    # Test cases: (tag_name, should_pass, description)
    test_cases = [
        ('html', True, 'HTML tag should exist'),
        ('head', True, 'HEAD tag should exist'),
        ('body', True, 'BODY tag should exist'),
        ('h1', True, 'H1 tag should exist'),
        ('p', True, 'P tag should exist'),
        ('img', True, 'IMG tag should exist'),
        ('table', True, 'TABLE tag should exist'),
        ('h2', False, 'H2 tag should not exist'),
        ('form', False, 'FORM tag should not exist'),
        ('video', False, 'VIDEO tag should not exist'),
    ]
    
    print("Testing SingleTagExistsTestNode...")
    print("=" * 50)
    
    for tag_name, should_pass, description in test_cases:
        # Create test node
        test_node = SingleTagExistsTestNode(
            tag_name=tag_name,
            name=f"{tag_name} Test",
            description=f"Test for {tag_name} tag",
            max_score=5.0
        )

        # Run test
        result = test_node.execute(context)
        
        # Check result
        passed = result.passed
        score = result.score
        feedback = result.message
        
        # Validate expected outcome
        test_passed = (passed == should_pass)
        expected_score = 5.0 if should_pass else 0.0
        score_correct = (score == expected_score)
        
        # Print result
        status = "✅ PASS" if (test_passed and score_correct) else "❌ FAIL"
        print(f"{status} | {tag_name:8} | {description}")
        print(f"      Expected: passed={should_pass}, score={expected_score}")
        print(f"      Actual:   passed={passed}, score={score}")
        print(f"      Feedback: {feedback}")
        print()
    
    print("Testing complete!")

if __name__ == "__main__":
    test_single_tag_exists()
