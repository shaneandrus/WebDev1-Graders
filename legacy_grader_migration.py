"""
Legacy Grader Migration

This module provides functionality to wrap existing grading functions
into the hierarchical test framework while maintaining backward compatibility.
"""

from typing import Dict, List, Any, Callable, Tuple
import importlib
import inspect

from hierarchical_test_framework import (
    TestPlan, AtomicTestNode, CompositeTestNode, TestResult, AggregationStrategy
)
from test_node_types import WebContentTestNode


class LegacyGraderWrapper(AtomicTestNode):
    """Wrapper that adapts legacy grading functions to the hierarchical system."""
    
    def __init__(self, 
                 legacy_function: Callable,
                 function_name: str,
                 **kwargs):
        super().__init__(**kwargs)
        self.legacy_function = legacy_function
        self.function_name = function_name
        
        # Analyze the function signature to understand its parameters
        self.signature = inspect.signature(legacy_function)
        self.parameter_names = list(self.signature.parameters.keys())
    
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute the legacy grading function with proper parameter mapping."""
        try:
            # Map context to function parameters
            function_args = []
            function_kwargs = {}
            
            # Common parameter mappings
            param_mapping = {
                'url': context.get('url', ''),
                'student_name': context.get('student_name', 'Unknown'),
                'assignment_name': context.get('assignment_name', self.name),
                'html_content': context.get('html_content', ''),
                'file_path': context.get('file_path', ''),
                'content': context.get('html_content', '')
            }
            
            # Build arguments based on function signature
            for param_name in self.parameter_names:
                if param_name in param_mapping:
                    function_args.append(param_mapping[param_name])
                elif param_name in context:
                    function_args.append(context[param_name])
                else:
                    # Use default value if available
                    param = self.signature.parameters[param_name]
                    if param.default != inspect.Parameter.empty:
                        function_args.append(param.default)
                    else:
                        function_args.append(None)
            
            # Call the legacy function
            result = self.legacy_function(*function_args)
            
            # Parse the result based on common return patterns
            if isinstance(result, tuple) and len(result) == 2:
                # Pattern: (score, feedback_list)
                score, feedback = result
                if isinstance(feedback, list):
                    feedback_text = "; ".join(feedback) if feedback else "Good job!"
                else:
                    feedback_text = str(feedback) if feedback else "Good job!"
                
                passed = score >= self.pass_threshold
                
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=passed,
                    score=float(score),
                    max_score=self.max_score,
                    message=feedback_text,
                    details={
                        'legacy_function': self.function_name,
                        'raw_result': result
                    }
                )
            
            elif isinstance(result, (int, float)):
                # Pattern: just a score
                score = float(result)
                passed = score >= self.pass_threshold
                
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=passed,
                    score=score,
                    max_score=self.max_score,
                    message=f"Score: {score}",
                    details={
                        'legacy_function': self.function_name,
                        'raw_result': result
                    }
                )
            
            else:
                # Unknown result format - treat as success if truthy
                passed = bool(result)
                score = self.max_score if passed else 0.0
                
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=passed,
                    score=score,
                    max_score=self.max_score,
                    message=f"Result: {result}",
                    details={
                        'legacy_function': self.function_name,
                        'raw_result': result
                    }
                )
                
        except Exception as e:
            return TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Legacy function error: {str(e)}",
                details={
                    'legacy_function': self.function_name,
                    'error': str(e)
                }
            )


def create_legacy_grader_node(module_name: str, function_name: str, **kwargs) -> LegacyGraderWrapper:
    """Create a test node that wraps a legacy grading function."""
    try:
        # Import the module
        module = importlib.import_module(module_name)
        
        # Get the function
        if hasattr(module, function_name):
            legacy_function = getattr(module, function_name)
        else:
            raise ValueError(f"Function {function_name} not found in module {module_name}")
        
        # Create wrapper node
        node_name = kwargs.get('name', f"{function_name.replace('_', ' ').title()}")
        node_description = kwargs.get('description', f"Legacy grader: {function_name}")
        
        return LegacyGraderWrapper(
            legacy_function=legacy_function,
            function_name=function_name,
            name=node_name,
            description=node_description,
            **{k: v for k, v in kwargs.items() if k not in ['name', 'description']}
        )
        
    except Exception as e:
        raise ValueError(f"Failed to create legacy grader node: {str(e)}")


def migrate_my_first_webpage_grader() -> TestPlan:
    """Create a hierarchical test plan for 'my first webpage' assignment."""
    
    test_plan = TestPlan(
        name="My First Webpage - Hierarchical",
        description="Hierarchical test plan for the 'My First Webpage' assignment",
        version="1.0",
        author="Legacy Migration System"
    )
    
    # Create the main legacy grader wrapper
    main_grader = create_legacy_grader_node(
        module_name="my_first_webpage_grader",
        function_name="grade_my_first_webpage",
        name="My First Webpage Grader",
        description="Complete grading logic for My First Webpage assignment",
        max_score=100.0
    )
    
    # Create additional atomic tests for specific checks
    html_structure_test = WebContentTestNode(
        name="HTML Structure Check",
        description="Verify basic HTML structure is present",
        max_score=25.0
    )
    
    # Create composite test that combines legacy and new tests
    comprehensive_test = CompositeTestNode(
        name="Comprehensive My First Webpage Test",
        description="Complete evaluation using both legacy and new testing approaches",
        aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE,
        max_score=100.0
    )
    
    # Set weights
    main_grader.weight = 0.8  # 80% weight for legacy grader
    html_structure_test.weight = 0.2  # 20% weight for additional checks
    
    # Build hierarchy
    comprehensive_test.add_child(main_grader)
    comprehensive_test.add_child(html_structure_test)
    
    # Register all nodes
    test_plan.executor.register_test(main_grader)
    test_plan.executor.register_test(html_structure_test)
    test_plan.executor.register_test(comprehensive_test)
    
    # Set as root
    test_plan.add_root_node(comprehensive_test)
    
    return test_plan


def migrate_my_second_webpage_grader() -> TestPlan:
    """Create a hierarchical test plan for 'my second webpage' assignment."""
    
    test_plan = TestPlan(
        name="My Second Webpage - Hierarchical",
        description="Hierarchical test plan for the 'My Second Webpage' assignment",
        version="1.0",
        author="Legacy Migration System"
    )
    
    # Create the main legacy grader wrapper
    main_grader = create_legacy_grader_node(
        module_name="my_second_webpage_grader",
        function_name="grade_my_second_webpage",
        name="My Second Webpage Grader",
        description="Complete grading logic for My Second Webpage assignment",
        max_score=100.0
    )
    
    # Register and set as root
    test_plan.executor.register_test(main_grader)
    test_plan.add_root_node(main_grader)
    
    return test_plan


def migrate_my_first_website_grader() -> TestPlan:
    """Create a hierarchical test plan for 'my first website' assignment."""
    
    test_plan = TestPlan(
        name="My First Website - Hierarchical",
        description="Hierarchical test plan for the 'My First Website' assignment",
        version="1.0",
        author="Legacy Migration System"
    )
    
    # Create the main legacy grader wrapper
    main_grader = create_legacy_grader_node(
        module_name="my_first_website_grader",
        function_name="grade_my_first_website",
        name="My First Website Grader",
        description="Complete grading logic for My First Website assignment",
        max_score=100.0
    )
    
    # Register and set as root
    test_plan.executor.register_test(main_grader)
    test_plan.add_root_node(main_grader)
    
    return test_plan


def migrate_dungeon_grader() -> TestPlan:
    """Create a hierarchical test plan for dungeon assignment."""
    
    test_plan = TestPlan(
        name="Dungeon Map - Hierarchical",
        description="Hierarchical test plan for the Dungeon Map assignment",
        version="1.0",
        author="Legacy Migration System"
    )
    
    # Create the main legacy grader wrapper
    main_grader = create_legacy_grader_node(
        module_name="dungeon_grader",
        function_name="grade_dungeon_map",
        name="Dungeon Map Grader",
        description="Complete grading logic for Dungeon Map assignment",
        max_score=100.0
    )
    
    # Register and set as root
    test_plan.executor.register_test(main_grader)
    test_plan.add_root_node(main_grader)
    
    return test_plan


def migrate_html_test_grader() -> TestPlan:
    """Create a hierarchical test plan for HTML test assignment."""
    
    test_plan = TestPlan(
        name="HTML Test Part 2 - Hierarchical",
        description="Hierarchical test plan for the HTML Test Part 2 assignment",
        version="1.0",
        author="Legacy Migration System"
    )
    
    # Create the main legacy grader wrapper
    main_grader = create_legacy_grader_node(
        module_name="test_part_2_grader",
        function_name="grade_html_test_part_2",
        name="HTML Test Part 2 Grader",
        description="Complete grading logic for HTML Test Part 2 assignment",
        max_score=100.0
    )
    
    # Register and set as root
    test_plan.executor.register_test(main_grader)
    test_plan.add_root_node(main_grader)
    
    return test_plan


class LegacyGraderRegistry:
    """Registry for managing legacy grader migrations."""
    
    def __init__(self):
        self.migrations = {
            "my_first_webpage": migrate_my_first_webpage_grader,
            "my_second_webpage": migrate_my_second_webpage_grader,
            "my_first_website": migrate_my_first_website_grader,
            "dungeon": migrate_dungeon_grader,
            "html_test": migrate_html_test_grader
        }
    
    def get_available_migrations(self) -> List[str]:
        """Get list of available legacy grader migrations."""
        return list(self.migrations.keys())
    
    def migrate_grader(self, grader_name: str) -> TestPlan:
        """Migrate a specific legacy grader to hierarchical format."""
        if grader_name not in self.migrations:
            raise ValueError(f"No migration available for grader: {grader_name}")
        
        return self.migrations[grader_name]()
    
    def migrate_all_graders(self) -> Dict[str, TestPlan]:
        """Migrate all available legacy graders."""
        migrated_plans = {}
        
        for grader_name in self.migrations:
            try:
                migrated_plans[grader_name] = self.migrate_grader(grader_name)
            except Exception as e:
                print(f"Failed to migrate {grader_name}: {str(e)}")
        
        return migrated_plans


def demonstrate_legacy_migration():
    """Demonstrate the legacy grader migration system."""
    print("Legacy Grader Migration Demonstration")
    print("=" * 50)
    
    registry = LegacyGraderRegistry()
    
    print("Available legacy graders:")
    for grader_name in registry.get_available_migrations():
        print(f"  - {grader_name}")
    
    print("\nMigrating 'my_first_webpage' grader...")
    try:
        migrated_plan = registry.migrate_grader("my_first_webpage")
        print(f"Successfully migrated: {migrated_plan.name}")
        
        # Test the migrated plan
        sample_context = {
            'url': 'http://example.com/test.html',
            'student_name': 'TestStudent',
            'assignment_name': 'my_first_webpage',
            'html_content': '<html><head><title>Test</title></head><body><h1>Hello</h1></body></html>'
        }
        
        print("\nExecuting migrated test plan...")
        results = migrated_plan.execute_plan(sample_context)
        
        for result in results:
            print(f"Result: {result.test_name}")
            print(f"  Passed: {result.passed}")
            print(f"  Score: {result.score}/{result.max_score}")
            print(f"  Message: {result.message}")
            
            if result.child_results:
                print("  Child Results:")
                for child in result.child_results:
                    print(f"    - {child.test_name}: {child.score}/{child.max_score}")
        
    except Exception as e:
        print(f"Migration failed: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Migration demonstration complete!")


if __name__ == "__main__":
    demonstrate_legacy_migration()
