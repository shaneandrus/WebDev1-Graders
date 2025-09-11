#!/usr/bin/env python3
"""
Legacy Grader Configuration Loader

This script loads and executes legacy grader configurations that have been
converted to the new hierarchical testing framework.
"""

import json
import os
import sys
from typing import Dict, Any

def load_legacy_grader_config(config_name: str) -> Dict[str, Any]:
    """Load a legacy grader configuration from JSON file."""
    config_path = os.path.join('legacy_grader_configs', f'{config_name}.json')
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    return config

def list_available_configs() -> list:
    """List all available legacy grader configurations."""
    config_dir = 'legacy_grader_configs'
    if not os.path.exists(config_dir):
        return []
    
    configs = []
    for filename in os.listdir(config_dir):
        if filename.endswith('.json'):
            config_name = filename[:-5]  # Remove .json extension
            configs.append(config_name)
    
    return sorted(configs)

def execute_legacy_grader(config_name: str, url: str, student_name: str = "Test Student", assignment_name: str = None) -> Dict[str, Any]:
    """Execute a legacy grader configuration."""
    try:
        # Import required modules
        from test_config_serialization import TestConfigSerializer
        from hierarchical_test_framework import TestExecutor
        
        # Load configuration
        config = load_legacy_grader_config(config_name)
        
        # Deserialize test plan
        serializer = TestConfigSerializer()
        test_plan = serializer.deserialize_test_plan(config['test_plan'])
        
        # Prepare context
        context = {
            'url': url,
            'student_name': student_name,
            'assignment_name': assignment_name or config_name,
            'html_content': '',  # Will be populated by URLFetchTestNode
            'soup': None  # Will be populated by URLFetchTestNode
        }
        
        # Execute test plan
        executor = TestExecutor()
        results = executor.execute_test_plan(test_plan, context)
        
        return {
            'config_name': config_name,
            'test_plan_name': test_plan.name,
            'max_score': test_plan.max_score,
            'results': results,
            'context': context
        }
        
    except Exception as e:
        return {
            'config_name': config_name,
            'error': str(e),
            'success': False
        }

def print_results(execution_result: Dict[str, Any]):
    """Print execution results in a readable format."""
    if 'error' in execution_result:
        print(f"❌ Error executing {execution_result['config_name']}: {execution_result['error']}")
        return
    
    config_name = execution_result['config_name']
    test_plan_name = execution_result['test_plan_name']
    max_score = execution_result['max_score']
    results = execution_result['results']
    
    print(f"\n🎯 **{test_plan_name}** ({config_name})")
    print(f"📊 Max Score: {max_score}")
    print("=" * 60)
    
    if hasattr(results, 'total_score'):
        print(f"✅ Total Score: {results.total_score:.1f}/{max_score}")
        print(f"📈 Percentage: {(results.total_score/max_score)*100:.1f}%")
        print(f"⏱️  Execution Time: {results.execution_time:.2f}s")
        
        if hasattr(results, 'test_results') and results.test_results:
            print("\n📋 **Individual Test Results:**")
            for test_result in results.test_results:
                status = "✅" if test_result.passed else "❌"
                print(f"  {status} {test_result.test_name}: {test_result.score:.1f}/{test_result.max_score}")
                if test_result.message:
                    print(f"      💬 {test_result.message}")
    else:
        print(f"📊 Results: {results}")

def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 2:
        print("🔧 **Legacy Grader Configuration Loader**")
        print("\nUsage:")
        print("  python load_legacy_grader.py <config_name> <url> [student_name]")
        print("  python load_legacy_grader.py --list")
        print("\nExamples:")
        print("  python load_legacy_grader.py my_first_webpage_grader https://example.com/webpage.html")
        print("  python load_legacy_grader.py test_part_2_grader https://student.github.io/test.html 'John Doe'")
        print("  python load_legacy_grader.py --list")
        
        print("\n📁 **Available Configurations:**")
        configs = list_available_configs()
        if configs:
            for config in configs:
                print(f"  - {config}")
        else:
            print("  No configurations found in legacy_grader_configs/")
        return
    
    if sys.argv[1] == '--list':
        print("📁 **Available Legacy Grader Configurations:**")
        configs = list_available_configs()
        if configs:
            for config in configs:
                try:
                    config_data = load_legacy_grader_config(config)
                    test_plan = config_data['test_plan']
                    print(f"  📋 **{config}**")
                    print(f"      Name: {test_plan['name']}")
                    print(f"      Description: {test_plan['description']}")
                    print(f"      Max Score: {test_plan['max_score']}")
                    print()
                except Exception as e:
                    print(f"  ❌ {config} (Error loading: {e})")
        else:
            print("  No configurations found in legacy_grader_configs/")
        return
    
    config_name = sys.argv[1]
    if len(sys.argv) < 3:
        print("❌ Error: URL is required")
        print("Usage: python load_legacy_grader.py <config_name> <url> [student_name]")
        return
    
    url = sys.argv[2]
    student_name = sys.argv[3] if len(sys.argv) > 3 else "Test Student"
    
    print(f"🚀 **Executing Legacy Grader: {config_name}**")
    print(f"🌐 URL: {url}")
    print(f"👤 Student: {student_name}")
    
    result = execute_legacy_grader(config_name, url, student_name)
    print_results(result)

if __name__ == "__main__":
    main()
