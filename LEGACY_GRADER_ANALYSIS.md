# Phase 1: Legacy Grader Analysis and Documentation

## Overview
This document analyzes the existing legacy grading functions to understand their structure, validation logic, and scoring criteria. This analysis will inform the creation of atomic test components and composite templates in the hierarchical testing framework.

## 1. My First Webpage Grader (`my_first_webpage_grader.py`)

### Purpose
Grades a basic HTML webpage about favorite cereal with specific content requirements.

### Test Flow Diagram
```
URL Fetch → HTML Parse → Basic Structure Check → Content Validation → Image Validation → Score Calculation
    ↓            ↓              ↓                    ↓                   ↓              ↓
  (3 pts)    (Parse HTML)   (DOCTYPE, html,     (H1, HR, P,        (IMG with alt,    (Max 40 pts)
                             head, body +       UL≥3, OL≥3)        heading before)
                             indentation)
```

### Validation Components
1. **Basic Structure Validation (3 pts)**
   - DOCTYPE declaration present
   - HTML, HEAD, BODY tags present
   - Proper indentation check

2. **Content Elements (6 pts)**
   - H1 heading for favorite cereal
   - HR horizontal rule
   - P paragraph describing cereal

3. **Unordered List Validation (4 pts)**
   - UL tag present
   - At least 3 LI items

4. **Ordered List Validation (4 pts)**
   - OL tag present
   - At least 3 LI items

5. **Image Validation (4 pts)**
   - IMG tag with alt attribute
   - Heading before image

### Dependencies
- URL fetching capability
- HTML parsing
- Element existence checking
- Attribute validation
- Content counting

## 2. Heading HR Grader (`heading_hr_grader.py`)

### Purpose
Batch grader for HTML files focusing on heading diversity and basic structure.

### Test Flow Diagram
```
File Extract → URL Check → HTML Parse → Heading Validation → Structure Check → Score Calculation
     ↓           ↓           ↓              ↓                   ↓              ↓
  (Zip files)  (Reject    (Parse HTML)   (≥3 different      (DOCTYPE, html,   (Max 20 pts)
               URLs)                      heading types,      head, body +
                                         HR, P)              indentation)
```

### Validation Components
1. **File Type Validation**
   - Reject image submissions
   - Reject URL submissions (localhost/external)

2. **Heading Diversity (5 pts)**
   - At least 3 different heading tags (H1-H6)

3. **Required Elements (10 pts)**
   - HR horizontal rule (5 pts)
   - P paragraph tag (5 pts)

4. **Basic Structure (5 pts)**
   - DOCTYPE, HTML, HEAD, BODY tags
   - Proper indentation

### Dependencies
- File extraction from ZIP
- URL detection and validation
- HTML parsing
- Element type counting
- Structure validation

## 3. My First Website Grader (`my_first_website_grader.py`)

### Purpose
Grades a multi-page website focusing on internal and external linking.

### Test Flow Diagram
```
URL Fetch → Link Discovery → Page Crawling → Internal Link Validation → External Link Validation → Score
    ↓            ↓              ↓                    ↓                        ↓                  ↓
  (Main page)  (Find internal  (Fetch linked    (Bi-directional         (External link      (Max 20 pts)
               links)          pages)           linking, same tab)       new tab, absolute)
```

### Validation Components
1. **Internal Link Validation (13 pts)**
   - Links between pages exist
   - Bi-directional linking
   - Links open in same tab
   - Internal domain validation

2. **External Link Validation (7 pts)**
   - External link present
   - Opens in new tab (_blank)
   - Absolute URL path
   - Link accessibility check

### Dependencies
- Multi-page crawling
- URL parsing and validation
- Link relationship analysis
- Target attribute checking
- Domain comparison logic

## 4. My Second Webpage Grader (`my_second_webpage_grader.py`)

### Purpose
Grades an HTML page with focus on structure, content variety, images, and inline styling.

### Test Flow Diagram
```
URL Fetch → HTML Parse → Structure Check → Content Validation → Image Validation → Style Validation → Score
    ↓           ↓              ↓                ↓                   ↓                  ↓               ↓
  (Fetch)   (Parse HTML)   (DOCTYPE, html,   (H1, HR, P,        (≥3 imgs with     (Body bg-color,  (Max 40 pts)
                           head, body)       ≥2 smaller         alt, border       heading styles,
                                            headings,          img, YouTube      list styles,
                                            UL, OL)            logo 80px)        ≥2 borders)
```

### Validation Components
1. **File Structure (4 pts)**
   - DOCTYPE, HTML, HEAD, BODY tags

2. **HTML Content (12 pts)**
   - H1 largest heading
   - HR horizontal rule
   - P paragraph
   - At least 2 smaller headings (H2/H3)
   - UL unordered list
   - OL ordered list

3. **Image Requirements (12 pts)**
   - At least 3 images with alt attributes
   - Border image present
   - YouTube logo with 80px width

4. **Inline Styling (12 pts)**
   - Body background color
   - At least 3 headings with styles
   - List styling (UL or OL)
   - At least 2 elements with border property

### Dependencies
- HTML structure validation
- Content element counting
- Image attribute checking
- Inline style parsing
- CSS property validation

## 5. Test Part 2 Grader (`test_part_2_grader.py`)

### Purpose
Comprehensive HTML test with advanced styling, tables, and content organization.

### Test Flow Diagram
```
URL Fetch → HTML Parse → Theme Setup → Header Links → Table Validation → Image Styles → Lists & HR → Paragraph → Final Touches → Organization
    ↓           ↓           ↓            ↓              ↓                 ↓              ↓            ↓           ↓              ↓
  (Fetch)   (Parse +     (DOCTYPE,    (Headers +     (Table ≥4 rows,   (IMG with     (≥2 lists,   (≥5 word   (Special      (Body, head,
            styles)      title)       ≥2 links       ≥12 cells,        styles)       HR)          paragraph) char, ≥3     html tags)
                                     _blank)         styles)                                                    styles)
```

### Validation Components
1. **Theme Setup (4 pts)**
   - HTML5 DOCTYPE
   - Title tag present

2. **Header with Links (6 pts)**
   - Header tags (H1/H2/H3)
   - At least 2 links opening in new tab

3. **Styled Table (10 pts)**
   - Table with ≥4 rows, ≥12 cells
   - Table styling (inline or internal)

4. **Image with Styles (6 pts)**
   - Image with src attribute
   - Image styling applied

5. **Lists & Horizontal Rule (10 pts)**
   - At least 2 lists (UL/OL)
   - Horizontal rule present

6. **Concluding Paragraph (5 pts)**
   - Paragraph with ≥5 words

7. **Final Touches (5 pts)**
   - Special character entity
   - At least 3 additional styles

8. **Organization (4 pts)**
   - Proper HTML structure

### Dependencies
- HTML5 validation
- Internal/inline style parsing
- Table structure analysis
- Link target validation
- Content length checking
- Special character detection

## 6. Dungeon Grader (`dungeon_grader.py`)

### Purpose
Grades a dungeon map webpage with specific table requirements and styling.

### Test Flow Diagram
```
URL Fetch → HTML Parse → First Table Validation → Second Table Validation → Heading Check → Score
    ↓           ↓              ↓                      ↓                        ↓              ↓
  (Fetch)   (Parse HTML)   (5x5 table, IMG,       (6x2 table, TH           (H1/H2/H3      (Max 40 pts)
                           external link,          header row)              before table)
                           styles)
```

### Validation Components
1. **First Table - Dungeon Map (25 pts)**
   - 5x5 table structure (10 pts)
   - Image inside table (5 pts)
   - External link (5 pts)
   - Background/font styling (5 pts)

2. **Second Table - Legend (10 pts)**
   - 6x2 table structure (5 pts)
   - TH header row (5 pts)

3. **Heading Structure (5 pts)**
   - Heading before second table

### Dependencies
- Table structure validation
- Image presence checking
- External link validation
- Style attribute parsing
- Element relationship analysis

## Summary of Common Patterns

### Atomic Test Components Needed
1. **URL Fetching & Parsing**
2. **HTML Structure Validation** (DOCTYPE, html, head, body)
3. **Element Existence Checking** (specific tags)
4. **Element Counting** (minimum/maximum counts)
5. **Attribute Validation** (alt, src, href, target, etc.)
6. **Content Length Validation** (word count, character count)
7. **Style Property Checking** (inline styles, CSS properties)
8. **Link Validation** (internal/external, target attributes)
9. **Table Structure Validation** (rows, columns, headers)
10. **Image Validation** (src, alt, dimensions)
11. **List Validation** (UL/OL with minimum items)
12. **Text Pattern Matching** (special characters, specific content)

### Composite Templates Needed
1. **Basic HTML Structure Suite**
2. **Content Element Validation Suite**
3. **Image Validation Suite**
4. **Link Validation Suite**
5. **Table Validation Suite**
6. **Style Validation Suite**
7. **Complete Webpage Validation Suite**

This analysis provides the foundation for Phase 2: Creating atomic test components that can be combined into composite templates replicating each legacy grader's functionality.
