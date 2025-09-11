"""
Example Test Creation and Demonstration

This script demonstrates how to create hierarchical test configurations
and shows the system in action.
"""

from hierarchical_test_framework import (
    TestPlan, AtomicTestNode, CompositeTestNode, TestResult, AggregationStrategy
)
from test_node_types import WebContentTestNode, RegexTestNode, HTMLValidationTestNode
from test_config_serialization import TestConfigManager, TestConfigSerializer


def create_sample_html_test() -> AtomicTestNode:
    """Create a sample HTML validation test."""
    
    def test_function(context):
        html_content = context.get('html_content', '')
        
        # Simple test: check if HTML contains a title tag
        has_title = '<title>' in html_content.lower()
        
        return TestResult(
            test_id="",
            test_name="",
            passed=has_title,
            score=100.0 if has_title else 0.0,
            max_score=100.0,
            message="Title tag found" if has_title else "Title tag missing"
        )
    
    return AtomicTestNode(
        test_function=test_function,
        name="HTML Title Check",
        description="Verify that HTML contains a title tag",
        max_score=100.0
    )


def create_sample_css_test() -> AtomicTestNode:
    """Create a sample CSS validation test."""
    
    def test_function(context):
        html_content = context.get('html_content', '')
        
        # Simple test: check if HTML contains CSS styling
        has_style = 'style=' in html_content.lower() or '<style>' in html_content.lower()
        
        return TestResult(
            test_id="",
            test_name="",
            passed=has_style,
            score=100.0 if has_style else 0.0,
            max_score=100.0,
            message="CSS styling found" if has_style else "No CSS styling found"
        )
    
    return AtomicTestNode(
        test_function=test_function,
        name="CSS Styling Check",
        description="Verify that HTML contains CSS styling",
        max_score=100.0
    )


def create_sample_test_plan() -> TestPlan:
    """Create a comprehensive sample test plan."""
    
    # Create test plan
    test_plan = TestPlan(
        name="Sample WebDev Assignment Test",
        description="A sample hierarchical test for web development assignments",
        version="1.0",
        author="Test Framework Demo"
    )
    
    # Create atomic tests
    html_title_test = create_sample_html_test()
    css_style_test = create_sample_css_test()
    
    # Create HTML validation test using specialized node
    html_validation_test = HTMLValidationTestNode(
        name="HTML Structure Validation",
        description="Validate basic HTML structure",
        required_tags=['html', 'head', 'body'],
        forbidden_tags=['font', 'center'],
        max_score=100.0
    )
    
    # Create regex test for specific patterns
    heading_test = RegexTestNode(
        name="Heading Tags Check",
        description="Check for proper heading tag usage",
        pattern=r'<h[1-6][^>]*>.*?</h[1-6]>',
        content_key='html_content',
        min_matches=1,
        max_score=50.0
    )
    
    # Create composite test for HTML structure
    html_structure_test = CompositeTestNode(
        name="HTML Structure Tests",
        description="Comprehensive HTML structure validation",
        aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE,
        max_score=100.0
    )
    
    # Add children to composite test
    html_structure_test.add_child(html_title_test)
    html_structure_test.add_child(html_validation_test)
    html_structure_test.add_child(heading_test)
    
    # Create composite test for styling
    styling_test = CompositeTestNode(
        name="CSS Styling Tests",
        description="CSS and styling validation",
        aggregation_strategy=AggregationStrategy.BOOLEAN_AND,
        max_score=100.0
    )
    
    styling_test.add_child(css_style_test)
    
    # Create root composite test
    root_test = CompositeTestNode(
        name="Complete Assignment Test",
        description="Full assignment evaluation",
        aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE,
        max_score=100.0
    )
    
    # Set weights for different aspects
    html_structure_test.weight = 0.7  # 70% weight
    styling_test.weight = 0.3         # 30% weight
    
    root_test.add_child(html_structure_test)
    root_test.add_child(styling_test)
    
    # Register all tests with the test plan
    test_plan.executor.register_test(html_title_test)
    test_plan.executor.register_test(css_style_test)
    test_plan.executor.register_test(html_validation_test)
    test_plan.executor.register_test(heading_test)
    test_plan.executor.register_test(html_structure_test)
    test_plan.executor.register_test(styling_test)
    test_plan.executor.register_test(root_test)
    
    # Add root test to plan
    test_plan.add_root_node(root_test)
    
    return test_plan


def create_web_content_test_plan() -> TestPlan:
    """Create a test plan that fetches and tests web content."""
    
    test_plan = TestPlan(
        name="Web Content Test Plan",
        description="Test plan that fetches and validates web content",
        version="1.0",
        author="Test Framework Demo"
    )
    
    # Create web content test that fetches from URL
    web_test = WebContentTestNode(
        name="Fetch and Validate Web Page",
        description="Fetch web page and perform basic validation",
        max_score=100.0
    )
    
    # Create HTML validation for the fetched content
    html_validation = HTMLValidationTestNode(
        name="Web Page HTML Validation",
        description="Validate the structure of the fetched web page",
        required_tags=['html', 'head', 'body', 'title'],
        max_score=100.0
    )
    
    # Create composite test
    web_validation_test = CompositeTestNode(
        name="Complete Web Validation",
        description="Fetch and validate web content",
        aggregation_strategy=AggregationStrategy.BOOLEAN_AND,
        max_score=100.0
    )
    
    web_validation_test.add_child(web_test)
    web_validation_test.add_child(html_validation)
    
    # Register tests
    test_plan.executor.register_test(web_test)
    test_plan.executor.register_test(html_validation)
    test_plan.executor.register_test(web_validation_test)
    
    # Add root test
    test_plan.add_root_node(web_validation_test)
    
    return test_plan


def demonstrate_test_execution():
    """Demonstrate test execution with sample data."""
    print("Creating sample test plan...")
    test_plan = create_sample_test_plan()
    
    # Sample HTML content for testing
    sample_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sample Web Page</title>
        <style>
            body { font-family: Arial, sans-serif; }
            h1 { color: blue; }
        </style>
    </head>
    <body>
        <h1>Welcome to My Website</h1>
        <p>This is a sample web page for testing.</p>
    </body>
    </html>
    """
    
    # Create test context
    context = {
        'html_content': sample_html,
        'url': 'http://example.com/test.html'
    }
    
    print("\nExecuting test plan...")
    results = test_plan.execute_plan(context)
    
    print("\nTest Results:")
    print("=" * 50)
    
    for result in results:
        print_test_result(result, 0)
    
    return test_plan, results


def print_test_result(result: TestResult, indent: int = 0):
    """Print test result with proper indentation for hierarchy."""
    indent_str = "  " * indent
    status = "PASS" if result.passed else "FAIL"
    
    print(f"{indent_str}{result.test_name}: {status}")
    print(f"{indent_str}  Score: {result.score:.1f}/{result.max_score:.1f} ({result.percentage:.1f}%)")
    print(f"{indent_str}  Message: {result.message}")
    
    if result.child_results:
        print(f"{indent_str}  Child Results:")
        for child_result in result.child_results:
            print_test_result(child_result, indent + 2)
    
    print()


def demonstrate_serialization():
    """Demonstrate test configuration serialization."""
    print("Creating and saving test configuration...")
    
    # Create test plan
    test_plan = create_sample_test_plan()
    
    # Create config manager
    config_manager = TestConfigManager("demo_configs")
    
    # Save configuration
    saved_path = config_manager.save_configuration(test_plan, "sample_test_plan")
    print(f"Configuration saved to: {saved_path}")
    
    # List configurations
    configs = config_manager.list_configurations()
    print(f"\nAvailable configurations: {len(configs)}")
    for config in configs:
        print(f"  - {config['name']} (v{config['version']}) by {config['author']}")
    
    # Load configuration
    print("\nLoading configuration...")
    loaded_plan = config_manager.load_configuration("sample_test_plan.json")
    print(f"Loaded: {loaded_plan.name}")
    
    # Validate configuration
    errors = config_manager.validate_configuration_file("sample_test_plan.json")
    if errors:
        print(f"Validation errors: {errors}")
    else:
        print("Configuration is valid!")
    
    return loaded_plan


def main():
    """Main demonstration function."""
    print("Hierarchical Test Framework Demonstration")
    print("=" * 50)
    
    # Demonstrate test execution
    test_plan, results = demonstrate_test_execution()
    
    print("\n" + "=" * 50)
    
    # Demonstrate serialization
    loaded_plan = demonstrate_serialization()
    
    print("\n" + "=" * 50)
    print("Demonstration complete!")
    
    # Optionally launch the visualization GUI
    try:
        import test_visualization_gui
        print("\nLaunching visualization GUI...")
        print("Note: Close the GUI window to continue the script.")
        
        import tkinter as tk
        root = tk.Tk()
        app = test_visualization_gui.TestVisualizationGUI(root)
        
        # Load the test plan into the GUI
        app.current_test_plan = test_plan
        app.config_label.config(text=f"Loaded: {test_plan.name}")
        app.graph_canvas.load_test_plan(test_plan)
        
        root.mainloop()
        
    except ImportError as e:
        print(f"Could not launch GUI: {e}")
    except Exception as e:
        print(f"GUI error: {e}")


if __name__ == "__main__":
    main()
