"""
Phase 2: Refactored Atomic Test Components for Legacy Grader Migration

This module contains atomic test node classes that follow the single responsibility principle.
Each atomic test validates exactly one specific aspect of the HTML content.
"""

from hierarchical_test_framework import AtomicTestNode, TestResult
from bs4 import BeautifulSoup
import requests
import re
import time
from typing import List, Dict, Any, Optional
from datetime import datetime


class BaseAtomicTestNode(AtomicTestNode):
    """Base class for atomic test components that implement run_test method."""

    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute the test by calling run_test and converting result format."""
        start_time = datetime.now()

        try:
            # Call the run_test method implemented by subclasses
            test_result = self.run_test(context)

            # Convert the dictionary result to TestResult object
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=test_result.get('passed', False),
                score=test_result.get('score', 0.0),
                max_score=self.max_score,
                message=test_result.get('feedback', 'No feedback provided'),
                details=test_result.get('details', {})
            )

        except Exception as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Test execution failed: {str(e)}",
                details={'error': str(e)}
            )

        end_time = datetime.now()
        result.execution_time = (end_time - start_time).total_seconds()
        return result

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Override this method in subclasses to implement the actual test logic."""
        raise NotImplementedError("Subclasses must implement run_test method")


class URLFetchTestNode(BaseAtomicTestNode):
    """Atomic test for fetching URL content and making it available in context."""

    def __init__(self, url: str, name: str = "URL Fetch Test",
                 description: str = "Fetches URL content", max_score: float = 0.0):
        super().__init__(name=name, description=description, max_score=max_score)
        self.url = url
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        try:
            response = requests.get(self.url, verify=False, timeout=10)
            response.raise_for_status()
            content = response.text
            soup = BeautifulSoup(content, 'html.parser')
            
            # Store parsed content in context for other tests
            context['html_content'] = content
            context['soup'] = soup
            context['url'] = self.url
            
            return {
                'passed': True,
                'score': self.max_score,
                'feedback': f"Successfully fetched content from {self.url}",
                'details': {'content_length': len(content)}
            }
        except Exception as e:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"Failed to fetch URL {self.url}: {str(e)}",
                'details': {'error': str(e)}
            }


class DOCTYPETestNode(BaseAtomicTestNode):
    """Atomic test for validating HTML5 DOCTYPE declaration."""

    def __init__(self, name: str = "DOCTYPE Test",
                 description: str = "Validates HTML5 DOCTYPE declaration", max_score: float = 2.0):
        super().__init__(name=name, description=description, max_score=max_score)
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        content = context.get('html_content', '')
        
        if not content:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for DOCTYPE validation",
                'details': {}
            }
        
        has_doctype = '<!DOCTYPE HTML>' in content.upper()
        
        return {
            'passed': has_doctype,
            'score': self.max_score if has_doctype else 0.0,
            'feedback': "HTML5 DOCTYPE declaration found" if has_doctype else "Missing HTML5 DOCTYPE declaration",
            'details': {'doctype_present': has_doctype}
        }


class SingleTagExistsTestNode(AtomicTestNode):
    """Atomic test for validating existence of exactly one HTML tag type."""

    def __init__(self, tag_name: str = "html", **kwargs):
        super().__init__(**kwargs)
        self.tag_name = tag_name

    def execute(self, context: Dict[str, Any]) -> 'TestResult':
        """Execute single tag existence test."""
        from hierarchical_test_framework import TestResult
        import time

        start_time = time.time()

        try:
            soup = context.get('soup')

            if not soup:
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=False,
                    score=0.0,
                    max_score=self.max_score,
                    message="No HTML content available for tag validation",
                    execution_time=time.time() - start_time
                )

            # Check for existence of exactly one tag type
            element = soup.find(self.tag_name)
            passed = element is not None

            # Strict binary scoring: full points or zero points
            score = self.max_score if passed else 0.0

            if passed:
                message = f"Found {self.tag_name} element"
            else:
                message = f"Missing {self.tag_name} element"

            return TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=passed,
                score=score,
                max_score=self.max_score,
                message=message,
                details={'tag_name': self.tag_name, 'element_found': passed},
                execution_time=time.time() - start_time
            )

        except Exception as e:
            return TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Error during tag validation: {str(e)}",
                execution_time=time.time() - start_time
            )


class ElementCountTestNode(BaseAtomicTestNode):
    """Atomic test for validating element count (minimum or maximum)."""

    def __init__(self, tag_name: str, count_type: str, count_value: int,
                 attributes: Optional[Dict[str, str]] = None, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 4.0):
        name = name or f"{tag_name.upper()} {count_type.title()} Count Test"
        description = description or f"Validates {count_type} count of {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.count_type = count_type  # "minimum" or "maximum"
        self.count_value = count_value
        self.attributes = attributes or {}
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')
        
        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for element count validation",
                'details': {}
            }
        
        # Find elements with optional attribute filtering
        if self.attributes:
            elements = soup.find_all(self.tag_name, attrs=self.attributes)
        else:
            elements = soup.find_all(self.tag_name)
        
        count = len(elements)
        
        if self.count_type == "minimum":
            passed = count >= self.count_value
            feedback = f"Found {count} {self.tag_name} elements, expected at least {self.count_value}"
        elif self.count_type == "maximum":
            passed = count <= self.count_value
            feedback = f"Found {count} {self.tag_name} elements, expected at most {self.count_value}"
        else:
            passed = False
            feedback = f"Invalid count type: {self.count_type}"
        
        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'found_count': count, 'count_type': self.count_type, 'count_value': self.count_value}
        }


class AttributeExistsTestNode(BaseAtomicTestNode):
    """Atomic test for validating that an attribute exists on elements."""

    def __init__(self, tag_name: str, attribute_name: str, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"{tag_name.upper()} {attribute_name} Exists Test"
        description = description or f"Validates {attribute_name} attribute exists on {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.attribute_name = attribute_name
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')
        
        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for attribute validation",
                'details': {}
            }
        
        elements = soup.find_all(self.tag_name)
        if not elements:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"No {self.tag_name} elements found",
                'details': {}
            }
        
        elements_with_attr = [elem for elem in elements if elem.get(self.attribute_name)]
        passed = len(elements_with_attr) > 0
        
        feedback = f"Found {len(elements_with_attr)} {self.tag_name} elements with {self.attribute_name} attribute"
        if not passed:
            feedback = f"No {self.tag_name} elements have {self.attribute_name} attribute"
        
        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'total_elements': len(elements), 'elements_with_attribute': len(elements_with_attr)}
        }


class AttributeValueTestNode(AtomicTestNode):
    """Atomic test for validating that an attribute has a specific value."""
    
    def __init__(self, tag_name: str, attribute_name: str, expected_value: str,
                 name: Optional[str] = None, description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"{tag_name.upper()} {attribute_name} Value Test"
        description = description or f"Validates {attribute_name} attribute has expected value on {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.attribute_name = attribute_name
        self.expected_value = expected_value
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')
        
        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for attribute validation",
                'details': {}
            }
        
        elements = soup.find_all(self.tag_name)
        if not elements:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"No {self.tag_name} elements found",
                'details': {}
            }
        
        matching_elements = [elem for elem in elements if elem.get(self.attribute_name) == self.expected_value]
        passed = len(matching_elements) > 0
        
        feedback = f"Found {len(matching_elements)} {self.tag_name} elements with {self.attribute_name}='{self.expected_value}'"
        if not passed:
            feedback = f"No {self.tag_name} elements have {self.attribute_name}='{self.expected_value}'"
        
        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'total_elements': len(elements), 'matching_elements': len(matching_elements)}
        }


class AttributePatternTestNode(AtomicTestNode):
    """Atomic test for validating that an attribute matches a regex pattern."""
    
    def __init__(self, tag_name: str, attribute_name: str, pattern: str,
                 name: Optional[str] = None, description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"{tag_name.upper()} {attribute_name} Pattern Test"
        description = description or f"Validates {attribute_name} attribute matches pattern on {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.attribute_name = attribute_name
        self.pattern = pattern
    
    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')
        
        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for attribute validation",
                'details': {}
            }
        
        elements = soup.find_all(self.tag_name)
        if not elements:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"No {self.tag_name} elements found",
                'details': {}
            }
        
        matching_elements = []
        for elem in elements:
            attr_value = elem.get(self.attribute_name)
            if attr_value and re.search(self.pattern, attr_value):
                matching_elements.append(elem)
        
        passed = len(matching_elements) > 0
        
        feedback = f"Found {len(matching_elements)} {self.tag_name} elements with {self.attribute_name} matching pattern"
        if not passed:
            feedback = f"No {self.tag_name} elements have {self.attribute_name} matching pattern '{self.pattern}'"
        
        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'total_elements': len(elements), 'matching_elements': len(matching_elements), 'pattern': self.pattern}
        }


class WordCountTestNode(AtomicTestNode):
    """Atomic test for validating minimum word count in element content."""

    def __init__(self, tag_name: str, min_words: int, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"{tag_name.upper()} Word Count Test"
        description = description or f"Validates minimum word count in {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.min_words = min_words

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for word count validation",
                'details': {}
            }

        elements = soup.find_all(self.tag_name)
        if not elements:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"No {self.tag_name} elements found",
                'details': {}
            }

        valid_elements = []
        for element in elements:
            text = element.get_text().strip()
            word_count = len(text.split()) if text else 0

            if word_count >= self.min_words:
                valid_elements.append({
                    'text': text[:50] + '...' if len(text) > 50 else text,
                    'word_count': word_count
                })

        passed = len(valid_elements) > 0

        if passed:
            feedback = f"Found {len(valid_elements)} {self.tag_name} elements with at least {self.min_words} words"
        else:
            feedback = f"No {self.tag_name} elements have at least {self.min_words} words"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'valid_elements': valid_elements, 'total_elements': len(elements), 'min_words': self.min_words}
        }


class CharacterCountTestNode(AtomicTestNode):
    """Atomic test for validating minimum character count in element content."""

    def __init__(self, tag_name: str, min_chars: int, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"{tag_name.upper()} Character Count Test"
        description = description or f"Validates minimum character count in {tag_name} elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.min_chars = min_chars

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for character count validation",
                'details': {}
            }

        elements = soup.find_all(self.tag_name)
        if not elements:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"No {self.tag_name} elements found",
                'details': {}
            }

        valid_elements = []
        for element in elements:
            text = element.get_text().strip()
            char_count = len(text)

            if char_count >= self.min_chars:
                valid_elements.append({
                    'text': text[:50] + '...' if len(text) > 50 else text,
                    'char_count': char_count
                })

        passed = len(valid_elements) > 0

        if passed:
            feedback = f"Found {len(valid_elements)} {self.tag_name} elements with at least {self.min_chars} characters"
        else:
            feedback = f"No {self.tag_name} elements have at least {self.min_chars} characters"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'valid_elements': valid_elements, 'total_elements': len(elements), 'min_chars': self.min_chars}
        }


class TableRowCountTestNode(AtomicTestNode):
    """Atomic test for validating table row count."""

    def __init__(self, min_rows: int, table_index: int = 0, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"Table Row Count Test"
        description = description or f"Validates table has minimum number of rows"
        super().__init__(name=name, description=description, max_score=max_score)
        self.min_rows = min_rows
        self.table_index = table_index

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for table validation",
                'details': {}
            }

        tables = soup.find_all('table')
        if len(tables) <= self.table_index:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"Table {self.table_index + 1} not found (only {len(tables)} tables exist)",
                'details': {}
            }

        table = tables[self.table_index]
        rows = table.find_all('tr')
        row_count = len(rows)

        passed = row_count >= self.min_rows

        if passed:
            feedback = f"Table {self.table_index + 1} has {row_count} rows (minimum {self.min_rows})"
        else:
            feedback = f"Table {self.table_index + 1} has {row_count} rows, expected at least {self.min_rows}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'row_count': row_count, 'min_rows': self.min_rows, 'table_index': self.table_index}
        }


class TableColumnCountTestNode(AtomicTestNode):
    """Atomic test for validating table column count."""

    def __init__(self, min_cols: int, table_index: int = 0, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"Table Column Count Test"
        description = description or f"Validates table has minimum number of columns"
        super().__init__(name=name, description=description, max_score=max_score)
        self.min_cols = min_cols
        self.table_index = table_index

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for table validation",
                'details': {}
            }

        tables = soup.find_all('table')
        if len(tables) <= self.table_index:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"Table {self.table_index + 1} not found (only {len(tables)} tables exist)",
                'details': {}
            }

        table = tables[self.table_index]
        rows = table.find_all('tr')

        if not rows:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"Table {self.table_index + 1} has no rows",
                'details': {}
            }

        # Use first row to determine column count
        first_row_cells = rows[0].find_all(['td', 'th'])
        col_count = len(first_row_cells)

        passed = col_count >= self.min_cols

        if passed:
            feedback = f"Table {self.table_index + 1} has {col_count} columns (minimum {self.min_cols})"
        else:
            feedback = f"Table {self.table_index + 1} has {col_count} columns, expected at least {self.min_cols}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'col_count': col_count, 'min_cols': self.min_cols, 'table_index': self.table_index}
        }


class TableHeaderTestNode(AtomicTestNode):
    """Atomic test for validating table has header cells."""

    def __init__(self, table_index: int = 0, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"Table Header Test"
        description = description or f"Validates table has header cells (th)"
        super().__init__(name=name, description=description, max_score=max_score)
        self.table_index = table_index

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for table validation",
                'details': {}
            }

        tables = soup.find_all('table')
        if len(tables) <= self.table_index:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': f"Table {self.table_index + 1} not found (only {len(tables)} tables exist)",
                'details': {}
            }

        table = tables[self.table_index]
        headers = table.find_all('th')
        header_count = len(headers)

        passed = header_count > 0

        if passed:
            feedback = f"Table {self.table_index + 1} has {header_count} header cells"
        else:
            feedback = f"Table {self.table_index + 1} has no header cells (th)"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'header_count': header_count, 'table_index': self.table_index}
        }


class LinkTypeTestNode(AtomicTestNode):
    """Atomic test for validating link type (internal or external)."""

    def __init__(self, link_type: str, min_count: int = 1, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 5.0):
        name = name or f"{link_type.title()} Link Test"
        description = description or f"Validates presence of {link_type} links"
        super().__init__(name=name, description=description, max_score=max_score)
        self.link_type = link_type  # "internal" or "external"
        self.min_count = min_count

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for link validation",
                'details': {}
            }

        links = soup.find_all('a', href=True)
        valid_links = []

        for link in links:
            href = link.get('href', '')

            if self.link_type == "external" and href.startswith(('http://', 'https://')):
                valid_links.append(href)
            elif self.link_type == "internal" and not href.startswith(('http://', 'https://')):
                valid_links.append(href)

        passed = len(valid_links) >= self.min_count

        feedback = f"Found {len(valid_links)} {self.link_type} links"
        if not passed:
            feedback += f", expected at least {self.min_count}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'valid_links': valid_links, 'total_links': len(links), 'link_type': self.link_type}
        }


class LinkTargetTestNode(AtomicTestNode):
    """Atomic test for validating link target attribute."""

    def __init__(self, target_value: str, min_count: int = 1, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"Link Target Test"
        description = description or f"Validates links have target='{target_value}'"
        super().__init__(name=name, description=description, max_score=max_score)
        self.target_value = target_value
        self.min_count = min_count

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for link validation",
                'details': {}
            }

        links = soup.find_all('a', href=True)
        matching_links = [link for link in links if link.get('target') == self.target_value]

        passed = len(matching_links) >= self.min_count

        feedback = f"Found {len(matching_links)} links with target='{self.target_value}'"
        if not passed:
            feedback += f", expected at least {self.min_count}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'matching_links': len(matching_links), 'total_links': len(links), 'target_value': self.target_value}
        }


class InlineStyleTestNode(AtomicTestNode):
    """Atomic test for validating inline styles on elements."""

    def __init__(self, tag_name: Optional[str] = None, style_property: Optional[str] = None,
                 min_count: int = 1, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"Inline Style Test"
        description = description or f"Validates inline styles on elements"
        super().__init__(name=name, description=description, max_score=max_score)
        self.tag_name = tag_name
        self.style_property = style_property
        self.min_count = min_count

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for style validation",
                'details': {}
            }

        if self.tag_name:
            elements = soup.find_all(self.tag_name, style=True)
        else:
            elements = soup.find_all(style=True)

        styled_elements = []
        for element in elements:
            style_attr = element.get('style', '')
            if not self.style_property or self.style_property in style_attr:
                styled_elements.append({
                    'tag': element.name,
                    'style': style_attr[:50] + '...' if len(style_attr) > 50 else style_attr
                })

        passed = len(styled_elements) >= self.min_count

        feedback = f"Found {len(styled_elements)} elements with inline styles"
        if not passed:
            feedback += f", expected at least {self.min_count}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'styled_elements': styled_elements, 'style_property': self.style_property}
        }


class InternalStyleTestNode(AtomicTestNode):
    """Atomic test for validating internal stylesheets."""

    def __init__(self, min_count: int = 1, name: Optional[str] = None,
                 description: Optional[str] = None, max_score: float = 3.0):
        name = name or f"Internal Style Test"
        description = description or f"Validates internal stylesheets"
        super().__init__(name=name, description=description, max_score=max_score)
        self.min_count = min_count

    def run_test(self, context: Dict[str, Any]) -> Dict[str, Any]:
        soup = context.get('soup')

        if not soup:
            return {
                'passed': False,
                'score': 0.0,
                'feedback': "No HTML content available for style validation",
                'details': {}
            }

        style_tags = soup.find_all('style')
        style_count = len(style_tags)

        passed = style_count >= self.min_count

        feedback = f"Found {style_count} internal style tags"
        if not passed:
            feedback += f", expected at least {self.min_count}"

        return {
            'passed': passed,
            'score': self.max_score if passed else 0.0,
            'feedback': feedback,
            'details': {'style_count': style_count, 'min_count': self.min_count}
        }
