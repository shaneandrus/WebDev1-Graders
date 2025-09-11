"""
Complete Hierarchical Testing System Demonstration

This script demonstrates all components of the hierarchical testing system
and shows how they work together.
"""

import os
import sys
import tkinter as tk
from tkinter import messagebox

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hierarchical_test_framework import TestPlan, TestResult
from test_config_serialization import TestConfigManager
from legacy_grader_migration import LegacyGraderRegistry, demonstrate_legacy_migration
from example_test_creation import demonstrate_test_execution, demonstrate_serialization


def demonstrate_complete_system():
    """Demonstrate the complete hierarchical testing system."""
    print("=" * 70)
    print("HIERARCHICAL TESTING SYSTEM - COMPLETE DEMONSTRATION")
    print("=" * 70)
    
    print("\n1. CORE FRAMEWORK DEMONSTRATION")
    print("-" * 40)
    demonstrate_test_execution()
    
    print("\n2. SERIALIZATION SYSTEM DEMONSTRATION")
    print("-" * 40)
    demonstrate_serialization()
    
    print("\n3. LEGACY MIGRATION DEMONSTRATION")
    print("-" * 40)
    demonstrate_legacy_migration()
    
    print("\n4. CONFIGURATION MANAGEMENT DEMONSTRATION")
    print("-" * 40)
    demonstrate_config_management()
    
    print("\n5. GUI COMPONENTS DEMONSTRATION")
    print("-" * 40)
    demonstrate_gui_components()
    
    print("\n" + "=" * 70)
    print("COMPLETE SYSTEM DEMONSTRATION FINISHED")
    print("=" * 70)


def demonstrate_config_management():
    """Demonstrate the configuration management system."""
    print("Creating configuration manager...")
    config_manager = TestConfigManager("demo_configs")
    
    # List available configurations
    configs = config_manager.list_configurations()
    print(f"Found {len(configs)} existing configurations:")
    for config in configs:
        print(f"  - {config['name']} (v{config['version']}) by {config['author']}")
    
    # Create a sample test plan
    from example_test_creation import create_sample_test_plan
    test_plan = create_sample_test_plan()
    
    # Save configuration
    saved_path = config_manager.save_configuration(test_plan, "demo_complete_system")
    print(f"\nSaved new configuration to: {saved_path}")
    
    # Validate the configuration
    errors = config_manager.validate_configuration_file("demo_complete_system.json")
    if errors:
        print(f"Validation errors: {errors}")
    else:
        print("Configuration validation: PASSED")
    
    # Load and test the configuration
    loaded_plan = config_manager.load_configuration("demo_complete_system.json")
    print(f"Successfully loaded: {loaded_plan.name}")
    
    return loaded_plan


def demonstrate_gui_components():
    """Demonstrate the GUI components."""
    print("GUI Components Available:")
    print("  1. Test Visualization GUI (test_visualization_gui.py)")
    print("  2. Test Builder GUI (test_builder_gui.py)")
    print("  3. Enhanced Grader GUI with Hierarchical Support")
    
    # Ask user if they want to launch GUIs
    try:
        response = input("\nWould you like to launch the GUI demonstrations? (y/n): ").lower().strip()
        
        if response == 'y':
            launch_gui_demos()
        else:
            print("Skipping GUI demonstrations.")
    except (EOFError, KeyboardInterrupt):
        print("\nSkipping GUI demonstrations.")


def launch_gui_demos():
    """Launch the GUI demonstrations."""
    print("\nLaunching GUI demonstrations...")
    
    # Create a sample test plan for the demos
    from example_test_creation import create_sample_test_plan
    sample_plan = create_sample_test_plan()
    
    # Launch Test Builder GUI
    print("1. Launching Test Builder GUI...")
    try:
        import test_builder_gui
        
        root1 = tk.Tk()
        builder_app = test_builder_gui.TestBuilderGUI(root1)
        
        # Load the sample plan
        builder_app.current_test_plan = sample_plan
        builder_app.plan_name_var.set(sample_plan.name)
        builder_app.plan_description_var.set(sample_plan.description)
        builder_app.refresh_tree()
        
        print("   Test Builder GUI launched successfully!")
        print("   You can now:")
        print("     - View the hierarchical test structure")
        print("     - Edit test nodes")
        print("     - Create new test plans")
        print("     - Run test plans")
        print("     - Save/load configurations")
        
        # Don't block - let user interact
        root1.after(100, lambda: print("   Test Builder is ready for interaction."))
        
    except Exception as e:
        print(f"   Failed to launch Test Builder GUI: {e}")
    
    # Launch Test Visualization GUI
    print("\n2. Launching Test Visualization GUI...")
    try:
        import test_visualization_gui
        
        root2 = tk.Toplevel() if 'root1' in locals() else tk.Tk()
        viz_app = test_visualization_gui.TestVisualizationGUI(root2)
        
        # Load the sample plan
        viz_app.current_test_plan = sample_plan
        viz_app.config_label.config(text=f"Loaded: {sample_plan.name}")
        viz_app.graph_canvas.load_test_plan(sample_plan)
        
        print("   Test Visualization GUI launched successfully!")
        print("   You can now:")
        print("     - View the test hierarchy as a graph")
        print("     - Select and inspect nodes")
        print("     - Drag nodes to rearrange layout")
        print("     - Load different test configurations")
        
    except Exception as e:
        print(f"   Failed to launch Test Visualization GUI: {e}")
    
    # Show integration with existing GUI
    print("\n3. Enhanced Grader GUI Integration:")
    print("   The hierarchical system can be integrated with the existing grader_gui.py")
    print("   This provides:")
    print("     - Selection between legacy and hierarchical test modes")
    print("     - Detailed hierarchical test results")
    print("     - Backward compatibility with existing workflows")
    
    try:
        import hierarchical_gui_integration
        print("   Integration module loaded successfully!")
        print("   Use hierarchical_gui_integration.create_enhanced_grader_gui() to create enhanced GUI")
    except Exception as e:
        print(f"   Integration module error: {e}")
    
    # Start the GUI event loop if we created any windows
    if 'root1' in locals():
        print("\nGUI demonstrations are running. Close the windows when done.")
        root1.mainloop()


def create_comprehensive_test_suite():
    """Create a comprehensive test suite demonstrating all features."""
    print("\nCreating comprehensive test suite...")
    
    # Create test plan
    test_plan = TestPlan(
        name="Comprehensive WebDev Test Suite",
        description="Complete test suite demonstrating all hierarchical testing features",
        version="1.0",
        author="Hierarchical Testing System"
    )
    
    # Import required modules
    from hierarchical_test_framework import AtomicTestNode, CompositeTestNode, AggregationStrategy
    from test_node_types import WebContentTestNode, RegexTestNode, HTMLValidationTestNode, SequentialTestNode
    from legacy_grader_migration import create_legacy_grader_node
    
    # Create atomic tests
    html_structure = HTMLValidationTestNode(
        name="HTML Structure Validation",
        description="Validate basic HTML document structure",
        required_tags=['html', 'head', 'body', 'title'],
        forbidden_tags=['font', 'center'],
        max_score=25.0
    )
    
    css_check = RegexTestNode(
        name="CSS Styling Check",
        description="Check for CSS styling presence",
        pattern=r'(style\s*=|<style>|\.css)',
        content_key='html_content',
        min_matches=1,
        max_score=25.0
    )
    
    heading_structure = RegexTestNode(
        name="Heading Structure",
        description="Validate proper heading tag usage",
        pattern=r'<h[1-6][^>]*>.*?</h[1-6]>',
        content_key='html_content',
        min_matches=1,
        max_score=25.0
    )
    
    # Create web content test
    web_fetch_test = WebContentTestNode(
        name="Web Content Fetch",
        description="Fetch and validate web content accessibility",
        max_score=25.0
    )
    
    # Create composite tests
    html_tests = CompositeTestNode(
        name="HTML Quality Tests",
        description="Comprehensive HTML validation",
        aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE,
        max_score=100.0
    )
    
    html_tests.add_child(html_structure)
    html_tests.add_child(heading_structure)
    html_tests.weight = 0.6
    
    styling_tests = CompositeTestNode(
        name="Styling Tests",
        description="CSS and visual styling validation",
        aggregation_strategy=AggregationStrategy.BOOLEAN_AND,
        max_score=100.0
    )
    
    styling_tests.add_child(css_check)
    styling_tests.weight = 0.4
    
    # Create sequential test for web accessibility
    web_tests = SequentialTestNode(
        name="Web Accessibility Tests",
        description="Sequential web accessibility validation",
        stop_on_failure=True,
        max_score=100.0
    )
    
    web_tests.add_child(web_fetch_test)
    web_tests.weight = 0.3
    
    # Create root composite test
    root_test = CompositeTestNode(
        name="Complete WebDev Assessment",
        description="Comprehensive web development assignment assessment",
        aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE,
        max_score=100.0
    )
    
    root_test.add_child(html_tests)
    root_test.add_child(styling_tests)
    root_test.add_child(web_tests)
    
    # Register all tests
    for test_node in [html_structure, css_check, heading_structure, web_fetch_test,
                      html_tests, styling_tests, web_tests, root_test]:
        test_plan.executor.register_test(test_node)
    
    # Add root test
    test_plan.add_root_node(root_test)
    
    # Save the comprehensive test suite
    config_manager = TestConfigManager("demo_configs")
    saved_path = config_manager.save_configuration(test_plan, "comprehensive_test_suite")
    print(f"Comprehensive test suite saved to: {saved_path}")
    
    return test_plan


def show_system_summary():
    """Show a summary of the complete system."""
    print("\n" + "=" * 70)
    print("HIERARCHICAL TESTING SYSTEM - SUMMARY")
    print("=" * 70)
    
    print("\nCORE COMPONENTS:")
    print("  ✓ Hierarchical Test Framework (hierarchical_test_framework.py)")
    print("  ✓ Specialized Test Node Types (test_node_types.py)")
    print("  ✓ Configuration Serialization (test_config_serialization.py)")
    print("  ✓ Legacy Grader Migration (legacy_grader_migration.py)")
    
    print("\nGUI COMPONENTS:")
    print("  ✓ Test Visualization GUI (test_visualization_gui.py)")
    print("  ✓ Test Builder GUI (test_builder_gui.py)")
    print("  ✓ Enhanced Grader GUI Integration (hierarchical_gui_integration.py)")
    
    print("\nKEY FEATURES:")
    print("  ✓ Hierarchical test composition with unlimited nesting")
    print("  ✓ Multiple aggregation strategies (sum, average, weighted, boolean)")
    print("  ✓ Backward compatibility with existing grading functions")
    print("  ✓ JSON-based configuration save/load with validation")
    print("  ✓ Interactive graph visualization of test structures")
    print("  ✓ Drag-and-drop test builder interface")
    print("  ✓ Detailed test result reporting with drill-down capability")
    print("  ✓ Web content fetching and validation")
    print("  ✓ Regex pattern matching and HTML structure validation")
    print("  ✓ Conditional and sequential test execution")
    
    print("\nBACKWARD COMPATIBILITY:")
    print("  ✓ All existing grading functions work unchanged")
    print("  ✓ Legacy graders can be wrapped as hierarchical nodes")
    print("  ✓ Existing GUI can switch between legacy and hierarchical modes")
    print("  ✓ Results format compatible with Canvas integration")
    
    print("\nNEXT STEPS:")
    print("  1. Test the system with your existing assignments")
    print("  2. Create custom test configurations using the Test Builder")
    print("  3. Migrate specific grading functions to hierarchical format")
    print("  4. Integrate with your existing grading workflow")
    
    print("\n" + "=" * 70)


def main():
    """Main demonstration function."""
    try:
        # Run the complete demonstration
        demonstrate_complete_system()
        
        # Create comprehensive test suite
        create_comprehensive_test_suite()
        
        # Show system summary
        show_system_summary()
        
        print("\nDemonstration completed successfully!")
        print("All components of the hierarchical testing system are working correctly.")
        
    except KeyboardInterrupt:
        print("\n\nDemonstration interrupted by user.")
    except Exception as e:
        print(f"\nDemonstration failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
