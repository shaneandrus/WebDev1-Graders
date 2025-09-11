#!/usr/bin/env python3
"""
Debug script to test property configuration
"""

from atomic_test_components import SingleTagExistsTestNode, ElementCountTestNode

def test_property_config():
    """Test the property configuration logic."""
    
    # Test SingleTagExistsTestNode
    node1 = SingleTagExistsTestNode(tag_name="html")
    print(f"Node 1 class: {node1.__class__.__name__}")
    print(f"Node 1 type: {type(node1)}")
    print(f"Node 1 MRO: {[cls.__name__ for cls in node1.__class__.__mro__]}")
    
    # Test ElementCountTestNode  
    node2 = ElementCountTestNode(tag_name="h1", count_type="minimum", count_value=1)
    print(f"Node 2 class: {node2.__class__.__name__}")
    print(f"Node 2 type: {type(node2)}")
    print(f"Node 2 MRO: {[cls.__name__ for cls in node2.__class__.__mro__]}")
    
    # Test property configuration
    property_configs = {
        'SingleTagExistsTestNode': {
            'tag_name': {
                'type': 'string',
                'label': 'Tag Name',
                'default': 'html',
                'help': 'HTML tag to validate'
            }
        },
        'ElementCountTestNode': {
            'tag_name': {
                'type': 'string',
                'label': 'Tag Name',
                'default': 'h1',
                'help': 'HTML tag to count'
            },
            'count_type': {
                'type': 'choice',
                'label': 'Count Type',
                'choices': ['minimum', 'maximum'],
                'default': 'minimum',
                'help': 'Whether to check minimum or maximum count'
            },
            'count_value': {
                'type': 'integer',
                'label': 'Count Value',
                'default': 1,
                'help': 'The count value to check against'
            }
        }
    }
    
    # Test property lookup
    for node in [node1, node2]:
        node_class_name = node.__class__.__name__
        configurable_props = property_configs.get(node_class_name, {})
        print(f"\nNode: {node_class_name}")
        print(f"Properties found: {len(configurable_props)}")
        for prop_name, prop_config in configurable_props.items():
            print(f"  - {prop_name}: {prop_config['type']} ({prop_config['label']})")

if __name__ == "__main__":
    test_property_config()
