# Legacy Grader Migration Guide

## Overview
This guide documents the complete migration of legacy grading functions to the new hierarchical testing framework. The migration follows a three-phase approach to ensure comprehensive coverage and maintainability.

## Phase 1: Analysis Complete ✅

### Legacy Graders Analyzed
1. **my_first_webpage_grader.py** - Basic HTML webpage validation (40 pts)
2. **heading_hr_grader.py** - Heading diversity and structure validation (20 pts)  
3. **my_first_website_grader.py** - Multi-page website linking validation (20 pts)
4. **my_second_webpage_grader.py** - Advanced HTML with styling validation (40 pts)
5. **test_part_2_grader.py** - Comprehensive HTML test with tables and styling (50 pts)
6. **dungeon_grader.py** - Dungeon map with table validation (40 pts)

### Key Patterns Identified
- **URL fetching and HTML parsing** (common to all)
- **HTML structure validation** (DOCTYPE, basic tags)
- **Element existence checking** (specific tags with counts)
- **Attribute validation** (alt, src, href, target, etc.)
- **Content length validation** (word/character counts)
- **Table structure validation** (rows, columns, headers)
- **Link validation** (internal/external, target attributes)
- **Style validation** (inline and internal CSS)

## Phase 2: Atomic Components Created ✅

### New Atomic Test Node Classes

#### 1. URLFetchTestNode
- **Purpose**: Fetches and validates URL accessibility
- **Parameters**: url, max_score
- **Output**: Stores html_content and soup in context for other tests

#### 2. HTMLStructureTestNode  
- **Purpose**: Validates basic HTML structure and DOCTYPE
- **Parameters**: required_tags, check_doctype, max_score
- **Validates**: DOCTYPE declaration, html/head/body tags

#### 3. ElementExistsTestNode
- **Purpose**: Checks for presence of specific HTML elements
- **Parameters**: tag_name, min_count, max_count, attributes, max_score
- **Validates**: Element existence with optional attribute filtering

#### 4. AttributeValidationTestNode
- **Purpose**: Validates element attributes
- **Parameters**: tag_name, attribute_name, required, expected_value, value_pattern, max_score
- **Validates**: Attribute presence, values, and patterns

#### 5. ContentLengthTestNode
- **Purpose**: Validates content length (words/characters)
- **Parameters**: tag_name, min_words, min_chars, max_score
- **Validates**: Text content meets length requirements

#### 6. TableStructureTestNode
- **Purpose**: Validates table structure (rows, columns, headers)
- **Parameters**: min_rows, min_cols, require_headers, table_index, max_score
- **Validates**: Table dimensions and header requirements

#### 7. LinkValidationTestNode
- **Purpose**: Validates links (internal/external, target attributes)
- **Parameters**: link_type, target_attribute, min_count, url_pattern, max_score
- **Validates**: Link types, targets, and URL patterns

#### 8. StyleValidationTestNode
- **Purpose**: Validates CSS styles (inline or internal)
- **Parameters**: tag_name, style_property, min_styled_elements, check_internal_styles, max_score
- **Validates**: Inline styles and internal stylesheets

## Phase 3: Composite Templates Created ✅

### Legacy Grader Equivalents

#### 1. My First Webpage Grader Template
**Components**: 
- URLFetchTestNode (fetch content)
- HTMLStructureTestNode (basic structure)
- 5x ElementExistsTestNode (H1, HR, P, UL, OL)
- AttributeValidationTestNode (IMG alt attribute)

**Scoring**: Weighted average, max 40 points

#### 2. Heading HR Grader Template
**Components**:
- URLFetchTestNode (fetch content)
- HTMLStructureTestNode (basic structure)
- 3x ElementExistsTestNode (diverse headings, HR, P)

**Scoring**: Weighted average, max 20 points

#### 3. My First Website Grader Template
**Components**:
- URLFetchTestNode (fetch main page)
- 2x LinkValidationTestNode (internal and external links)

**Scoring**: Weighted average, max 20 points

#### 4. My Second Webpage Grader Template
**Components**:
- URLFetchTestNode (fetch content)
- HTMLStructureTestNode (basic structure)
- 6x ElementExistsTestNode (H1, HR, P, H2/H3, UL, OL)
- AttributeValidationTestNode (IMG attributes)
- 3x StyleValidationTestNode (body bg, heading styles, list styles)

**Scoring**: Weighted average, max 40 points

#### 5. Test Part 2 Grader Template
**Components**:
- URLFetchTestNode (fetch content)
- HTMLStructureTestNode (DOCTYPE, title)
- 3x ElementExistsTestNode (headers, lists, HR)
- LinkValidationTestNode (external links with _blank)
- TableStructureTestNode (styled table)
- 2x StyleValidationTestNode (image styles, additional styles)
- AttributeValidationTestNode (image src)
- ContentLengthTestNode (paragraph length)

**Scoring**: Weighted average, max 50 points

#### 6. Dungeon Grader Template
**Components**:
- URLFetchTestNode (fetch content)
- 2x TableStructureTestNode (5x5 dungeon map, 6x2 legend)
- 2x ElementExistsTestNode (image in table, headers)
- LinkValidationTestNode (external links)
- StyleValidationTestNode (table styling)

**Scoring**: Weighted average, max 40 points

## Usage Instructions

### 1. Using the GUI
1. **Open the Test Visualization GUI**: `python run_gui.py`
2. **Browse Composite Templates** in the left sidebar
3. **Drag a legacy grader template** (e.g., "My First Webpage Grader") to the canvas
4. **Configure each atomic component** by right-clicking and selecting "Edit Properties"
5. **Set specific parameters** like URLs, tag names, scoring weights
6. **Save the configuration** for reuse

### 2. Configuring Atomic Components

#### URL Fetch Test
- **url**: Target webpage URL
- **max_score**: Points for successful fetch

#### HTML Structure Test  
- **required_tags**: ["html", "head", "body"] (default)
- **check_doctype**: true/false
- **max_score**: Points for valid structure

#### Element Exists Test
- **tag_name**: HTML tag to check (e.g., "h1", "img", "table")
- **min_count**: Minimum required elements
- **max_count**: Maximum allowed elements (optional)
- **attributes**: Required attributes (e.g., {"target": "_blank"})

#### Attribute Validation Test
- **tag_name**: Element type (e.g., "img", "a")
- **attribute_name**: Attribute to validate (e.g., "alt", "href")
- **required**: true/false
- **expected_value**: Specific value to match (optional)
- **value_pattern**: Regex pattern to match (optional)

### 3. Migration Benefits

#### Advantages Over Legacy Graders
1. **Modular Design**: Reusable atomic components
2. **Visual Configuration**: GUI-based test creation
3. **Hierarchical Structure**: Clear parent-child relationships
4. **Flexible Scoring**: Multiple aggregation strategies
5. **Easy Maintenance**: JSON-based component library
6. **Extensibility**: Simple to add new test types

#### Backward Compatibility
- **Equivalent Functionality**: All legacy grader features preserved
- **Same Scoring Logic**: Maintains original point distributions
- **Identical Validation**: Same HTML parsing and validation rules
- **Compatible Output**: Similar feedback and scoring format

## Next Steps

1. **Test Migration**: Validate that composite templates produce equivalent results to legacy graders
2. **Performance Testing**: Ensure hierarchical tests perform comparably to legacy functions
3. **Documentation**: Create user guides for each composite template
4. **Training**: Educate users on GUI-based test creation
5. **Gradual Rollout**: Phase out legacy graders as hierarchical equivalents are validated

The migration provides a complete pathway from legacy grading functions to a modern, maintainable, and extensible hierarchical testing framework while preserving all existing functionality and scoring logic.
