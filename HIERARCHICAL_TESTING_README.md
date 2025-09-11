# Hierarchical Testing System for WebDev1 Grading Tool

## Overview

This hierarchical testing system provides a flexible, graph-based testing framework that allows for hierarchical composition of tests while maintaining backward compatibility with existing individual grading functions.

## 🎯 Key Features

### Core System
- **Hierarchical Test Composition**: Create nested test structures with unlimited depth
- **Multiple Aggregation Strategies**: Sum, average, weighted average, boolean AND/OR, majority, custom
- **Backward Compatibility**: All existing grading functions work unchanged
- **Dependency Management**: Define test dependencies and execution order
- **JSON Configuration**: Save/load test configurations with validation

### GUI Components
- **Test Visualization**: Interactive graph view with curved connections and vertical layout
  - Smooth curved lines connecting parent and child nodes
  - Vertical hierarchical arrangement for clear structure visualization
  - Enhanced node styling with shadows, type indicators, and improved readability
  - Interactive node selection and detailed information panels
- **Test Builder**: Drag-and-drop interface for creating and editing test configurations
- **Enhanced Grader GUI**: Integrated hierarchical testing in existing workflow
- **Detailed Results**: Drill-down capability for test result analysis

### Advanced Testing
- **Web Content Testing**: Fetch and validate web pages
- **Regex Pattern Matching**: Flexible content validation
- **HTML Structure Validation**: Comprehensive HTML document checking
- **Conditional Testing**: Execute tests based on conditions
- **Sequential Testing**: Stop-on-failure execution patterns

## 📁 File Structure

### Core Framework
- `hierarchical_test_framework.py` - Core classes and test execution engine
- `test_node_types.py` - Specialized test node implementations
- `test_config_serialization.py` - Configuration save/load with JSON validation

### GUI Applications
- `test_visualization_gui.py` - Interactive graph visualization of test structures
- `test_builder_gui.py` - Test configuration builder interface
- `hierarchical_gui_integration.py` - Integration with existing grader_gui.py

### Migration and Examples
- `legacy_grader_migration.py` - Wrapper system for existing grading functions
- `example_test_creation.py` - Examples and demonstrations
- `complete_system_demo.py` - Comprehensive system demonstration

## 🚀 Quick Start

### 1. Run the Complete Demonstration
```bash
python complete_system_demo.py
```

### 2. Launch the Test Builder GUI
```bash
python test_builder_gui.py
```

### 3. Launch the Test Visualization GUI
```bash
python test_visualization_gui.py
```

### 4. Create a Simple Test Plan
```python
from hierarchical_test_framework import TestPlan, AtomicTestNode, CompositeTestNode
from test_node_types import HTMLValidationTestNode

# Create test plan
plan = TestPlan(name="My Test Plan", description="Example test plan")

# Create HTML validation test
html_test = HTMLValidationTestNode(
    name="HTML Structure Check",
    required_tags=['html', 'head', 'body'],
    max_score=100.0
)

# Register and add as root
plan.executor.register_test(html_test)
plan.add_root_node(html_test)

# Execute with sample data
context = {'html_content': '<html><head></head><body></body></html>'}
results = plan.execute_plan(context)
```

## 🔧 Integration with Existing System

### Legacy Grader Migration
Existing grading functions can be automatically wrapped:

```python
from legacy_grader_migration import create_legacy_grader_node

# Wrap existing grader
legacy_node = create_legacy_grader_node(
    module_name="my_first_webpage_grader",
    function_name="grade_my_first_webpage",
    name="My First Webpage Grader"
)
```

### Enhanced GUI Integration
Add hierarchical testing to existing grader_gui.py:

```python
from hierarchical_gui_integration import add_hierarchical_support_to_gui

# Enhance existing GUI
enhanced_gui = add_hierarchical_support_to_gui(existing_gui_instance)
```

## 📊 Test Node Types

### AtomicTestNode
Basic test node that executes a single test function.

### CompositeTestNode
Parent node that aggregates results from child nodes using various strategies:
- **Sum**: Add all child scores
- **Average**: Average of all child scores  
- **Weighted Average**: Weighted average based on child weights
- **Boolean AND**: All children must pass
- **Boolean OR**: At least one child must pass
- **Majority**: Majority of children must pass

### WebContentTestNode
Fetches web content from URLs and validates accessibility.

### RegexTestNode
Performs regex pattern matching on content.

### HTMLValidationTestNode
Validates HTML structure with required/forbidden tags and attributes.

### ConditionalTestNode
Executes children only if conditions are met.

### SequentialTestNode
Executes children in sequence with optional stop-on-failure.

## 💾 Configuration Management

### Save Test Configuration
```python
from test_config_serialization import TestConfigManager

manager = TestConfigManager()
saved_path = manager.save_configuration(test_plan, "my_config")
```

### Load Test Configuration
```python
loaded_plan = manager.load_configuration("my_config.json")
```

### Validate Configuration
```python
errors = manager.validate_configuration_file("my_config.json")
```

## 🎨 GUI Usage

### Test Builder
1. Launch `python test_builder_gui.py`
2. Create new test plan or open existing
3. Add nodes using the "Add Node" button
4. Configure node properties in the editor dialog
5. Build hierarchical structure by selecting parent nodes
6. Save configuration for reuse

### Test Visualization
1. Launch `python test_visualization_gui.py`
2. Load test configuration using "Load Configuration" button
3. View interactive graph representation with:
   - **Curved connection lines** for better visual flow
   - **Vertical hierarchical layout** for clear parent-child relationships
   - **Enhanced node styling** with shadows and type indicators
   - **Improved spacing** for better readability
4. Click nodes to see details in the left panel
5. Double-click nodes for detailed information
6. Drag nodes to rearrange layout (maintains connections)
7. Use the node details panel to understand test structure and properties

### Enhanced Grader GUI
1. Use existing grader_gui.py workflow
2. Select "Hierarchical Tests" mode
3. Choose test plan from dropdown
4. Run grading as normal
5. View detailed hierarchical results

## 🔄 Migration Strategy

### Phase 1: Parallel Operation
- Keep existing grading functions unchanged
- Create hierarchical versions alongside legacy versions
- Test both systems with same data to verify compatibility

### Phase 2: Enhanced Testing
- Add new hierarchical tests for improved validation
- Combine legacy graders with new atomic tests
- Use weighted aggregation to balance old and new approaches

### Phase 3: Full Migration
- Replace legacy graders with hierarchical equivalents
- Maintain backward compatibility through wrapper system
- Migrate all assignments to hierarchical format

## 📈 Benefits

### For Educators
- **Flexible Grading**: Create custom test combinations for different assignments
- **Detailed Feedback**: Hierarchical results show exactly where students succeed/fail
- **Reusable Components**: Build test libraries for common validation patterns
- **Visual Design**: Graph-based test design is intuitive and maintainable

### For Students
- **Better Feedback**: Detailed breakdown of test results
- **Clear Requirements**: Hierarchical structure shows assignment components
- **Consistent Grading**: Standardized test execution across assignments

### For Developers
- **Maintainable Code**: Modular test design reduces code duplication
- **Extensible Framework**: Easy to add new test types and aggregation strategies
- **Backward Compatibility**: Existing code continues to work unchanged
- **Configuration-Driven**: Tests defined in JSON rather than hardcoded

## 🛠️ Dependencies

- Python 3.7+
- tkinter (for GUI components)
- beautifulsoup4 (for HTML parsing)
- requests (for web content fetching)
- jsonschema (for configuration validation)

## 📝 Example Configurations

The system includes several example configurations:
- `demo_configs/sample_test_plan.json` - Basic hierarchical test
- `demo_configs/comprehensive_test_suite.json` - Full-featured test suite
- Legacy migrations for all existing grading functions

## 🔍 Testing and Validation

Run the complete test suite:
```bash
python complete_system_demo.py
```

This will:
1. Test core framework functionality
2. Validate serialization system
3. Test legacy grader migration
4. Demonstrate GUI components
5. Create comprehensive test configurations

## 🎯 Next Steps

1. **Test with Real Data**: Use your existing assignment submissions
2. **Create Custom Tests**: Build test configurations for your specific needs
3. **Integrate Gradually**: Start with one assignment and expand
4. **Customize GUI**: Modify interfaces to match your workflow
5. **Extend Framework**: Add new test node types as needed

## 📞 Support

The hierarchical testing system is designed to be self-documenting and includes comprehensive examples. All components include detailed docstrings and error handling.

For questions about specific functionality, refer to:
- Individual module docstrings
- Example configurations in `demo_configs/`
- Demonstration scripts for usage patterns
