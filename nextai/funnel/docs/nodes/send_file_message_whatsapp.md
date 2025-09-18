<!-- Last Updated: 2024-08-30 20:32:52.267337 -->
# Send WhatsApp File

## Overview
The Send WhatsApp File node sends document files via WhatsApp. It supports various document formats including PDF, DOC, XLS, and others, with optional captions.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### File Source
- **Field Type**: Select dropdown (required)
- **Options**: File path, URL, Variable
- **Description**: File source location

### File Path/URL
- **Field Type**: Text field (required)
- **Description**: Path or URL to file
- **Supports**: Variables like {{file_path}}

### File Name
- **Field Type**: Text field (optional)
- **Description**: Display name for file
- **Default**: Original file name

### Caption
- **Field Type**: Textarea (optional)
- **Description**: File description
- **Max Length**: 1024 characters

### Recipient
- **Field Type**: Text field (required)
- **Description**: WhatsApp number
- **Format**: +1234567890

## Common Use Cases
- PDF invoices
- Excel reports
- Word documents
- Contracts
- Presentations
- CSV data files

## Technical Notes
- Supports PDF, DOC, DOCX, XLS, XLSX, PPT, PPTX, CSV
- Maximum size: 100MB
- Preserves file format
- Shows file preview
- Maintains file name

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
