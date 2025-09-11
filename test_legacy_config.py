#!/usr/bin/env python3
"""
Test script to verify legacy grader configuration format
"""

import json
from test_config_serialization import TestConfigSerializer

def test_legacy_config(config_file):
    """Test loading a legacy configuration file."""
    try:
        print(f"Testing configuration: {config_file}")
        
        # Load the configuration
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        print("✅ JSON loaded successfully")
        
        # Validate the structure
        required_fields = ['name', 'description', 'root_nodes', 'nodes']
        for field in required_fields:
            if field not in config:
                print(f"❌ Missing required field: {field}")
                return False
            else:
                print(f"✅ Found required field: {field}")
        
        # Try to deserialize
        serializer = TestConfigSerializer()
        test_plan = serializer.deserialize_test_plan(config)
        
        print(f"✅ Test plan deserialized successfully!")
        print(f"   Name: {test_plan.name}")
        print(f"   Description: {test_plan.description}")
        print(f"   Root nodes: {len(test_plan.root_nodes)}")
        print(f"   Total nodes: {len(test_plan.executor.test_registry)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    # Test multiple configurations
    configs_to_test = [
        "legacy_grader_configs/my_first_webpage_grader.json",
        "legacy_grader_configs/my_second_webpage_grader.json",
        "legacy_grader_configs/dungeon_grader.json",
        "legacy_grader_configs/heading_hr_grader.json",
        "legacy_grader_configs/test_part_2_grader.json",
        "legacy_grader_configs/my_first_website_grader.json"
    ]

    all_success = True
    for config_file in configs_to_test:
        print(f"\n{'='*60}")
        success = test_legacy_config(config_file)
        if not success:
            all_success = False

    print(f"\n{'='*60}")
    if all_success:
        print("🎉 All configurations are valid and ready to use!")
    else:
        print("💥 Some configurations need to be fixed!")
