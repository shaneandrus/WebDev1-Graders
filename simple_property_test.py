#!/usr/bin/env python3
"""
Simple test to check property configuration
"""

from atomic_test_components import SingleTagExistsTestNode

def test_configurable_properties():
    """Test the configurable properties method."""
    
    # Create a test node
    test_node = SingleTagExistsTestNode(tag_name="html")
    
    print(f"Node class: {test_node.__class__.__name__}")
    print(f"Node tag_name: {test_node.tag_name}")
    
    # Test the property configuration
    property_configs = {
        'SingleTagExistsTestNode': {
            'tag_name': {
                'type': 'string',
                'label': 'Tag Name',
                'default': 'html',
                'help': 'HTML tag to validate (e.g., html, head, body, h1, img, table)'
            }
        }
    }
    
    node_class_name = test_node.__class__.__name__
    configurable_props = property_configs.get(node_class_name, {})
    
    print(f"Configurable properties for {node_class_name}: {configurable_props}")
    
    if configurable_props:
        print("✅ Properties found!")
        for prop_name, prop_config in configurable_props.items():
            print(f"  - {prop_name}: {prop_config}")
    else:
        print("❌ No properties found!")

if __name__ == "__main__":
    test_configurable_properties()
