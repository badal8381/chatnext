<!-- Last Updated: 2024-08-30 20:32:51.423608 -->
# File to OCR

## Overview
The File to OCR node extracts text from images and PDF files using Optical Character Recognition (OCR). It converts scanned documents, images with text, and non-searchable PDFs into machine-readable text for processing in workflows.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Extract text from scanned documents
- Process image-based forms
- Convert PDFs to searchable text
- Read text from photos
- Digitize paper documents
- Extract data from receipts
- Process business cards
- Analyze document images

## Configuration Fields

### File Input

#### File Source
- **Field Type**: Select dropdown (required)
- **Options**:
  - File path
  - File document
  - Variable containing file
  - URL
- **Default**: File path

#### File Path/URL
- **Field Type**: Text field (required)
- **Description**: Path, URL, or variable containing file
- **Supports**: Variables like {{file_path}}

### OCR Settings

#### OCR Language
- **Field Type**: Multi-select dropdown
- **Options**: Multiple language codes (eng, fra, deu, spa, etc.)
- **Default**: eng (English)
- **Description**: Languages to detect in document

#### OCR Engine
- **Field Type**: Select dropdown
- **Options**:
  - Tesseract (open source)
  - Google Vision API
  - AWS Textract
  - Azure Computer Vision
- **Default**: Tesseract

#### Processing Mode
- **Field Type**: Select dropdown
- **Options**:
  - Fast (lower accuracy)
  - Balanced
  - Accurate (slower)
- **Default**: Balanced

### Output Options

#### Output Format
- **Field Type**: Select dropdown
- **Options**:
  - Plain text
  - Structured JSON
  - Markdown
  - HTML
- **Default**: Plain text

#### Preserve Layout
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Maintain original text layout

#### Confidence Threshold
- **Field Type**: Number field
- **Range**: 0-100
- **Default**: 60
- **Description**: Minimum confidence for text recognition

## Variables Usage

### Input Variables
- `{{input_file}}`: File to process
- `{{ocr_languages}}`: Dynamic language selection

### Output Variables
- `{{extracted_text}}`: Extracted text content
- `{{ocr_confidence}}`: Overall confidence score
- `{{text_blocks}}`: Structured text blocks (JSON format)
- `{{detected_languages}}`: Languages found in document
- `{{page_count}}`: Number of pages processed

## Common Use Cases

### 1. Invoice Processing
```
File Source: File document
OCR Language: eng
Output Format: Structured JSON
Extract: Invoice number, date, amount, vendor
```

### 2. ID Card Reading
```
File Source: Variable ({{uploaded_id}})
OCR Language: eng
Processing Mode: Accurate
Extract: Name, ID number, expiry date
```

### 3. Receipt Scanning
```
File Source: File path
Output Format: Structured JSON
Confidence Threshold: 70
Extract: Items, prices, total, date
```

### 4. Form Digitization
```
File Source: URL
Preserve Layout: true
OCR Language: eng, spa
Output Format: Structured JSON
```

### 5. Business Card Extraction
```
File Source: Variable
OCR Engine: Google Vision API
Output Format: Structured JSON
Extract: Name, company, email, phone
```

## Best Practices

1. **Image Quality**: Ensure good image quality for better accuracy
2. **Language Selection**: Select appropriate languages
3. **Preprocessing**: Consider image enhancement before OCR
4. **Validation**: Validate extracted data
5. **Error Handling**: Handle OCR failures gracefully
6. **Performance**: Balance accuracy vs speed needs
7. **Storage**: Clean up processed files
8. **Testing**: Test with various document types

## Supported File Types
- **Images**: JPEG, PNG, GIF, BMP, TIFF
- **Documents**: PDF, DJVU
- **Scanned Files**: Any image format with text
- **Multi-page**: PDF and TIFF with multiple pages

## Related Nodes
- **Create Print File**: Generate PDFs for OCR
- **Variable Filter**: Process extracted text
- **Data to Doc**: Save extracted data
- **Text Intent Detection**: Analyze extracted text
- **ChatGPT Message**: Process text with AI

## Technical Notes
- Supports multiple OCR engines
- Handles various image formats
- Preprocesses images for better accuracy
- Supports multi-page documents
- Detects text orientation
- Handles handwritten text (limited)
- Supports multiple languages simultaneously
- Provides confidence scores per word/line

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
