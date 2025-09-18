<!-- Last Updated: 2025-03-17 10:20:13.983840 -->
# Create Print File

## Overview
The Create Print File node generates PDF files from documents using print formats. It converts Frappe documents into formatted PDF files for reports, invoices, certificates, and other printable documents.

## Category and Type
- **Category**: Document
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Generate PDF invoices
- Create report documents
- Generate certificates
- Produce printable forms
- Create document archives
- Email PDF attachments
- Generate batch documents
- Export formatted data

## Configuration Fields

### Document Selection

#### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to print
- **Source**: All doctypes with print formats

#### Document Name
- **Field Type**: Text field (required)
- **Description**: Specific document to print
- **Supports**: Variables like {{document_id}}

#### Print Format
- **Field Type**: Select dropdown
- **Description**: Print format template to use
- **Default**: Standard format for doctype
- **Source**: Available print formats for selected doctype

### Output Options

#### File Name
- **Field Type**: Text field
- **Description**: Name for generated PDF file
- **Default**: {doctype}-{name}.pdf
- **Supports**: Variables

#### Save Location
- **Field Type**: Select dropdown
- **Options**:
  - Private files
  - Public files
  - Temporary
  - Return as variable
- **Default**: Private files

#### Letterhead
- **Field Type**: Select dropdown (optional)
- **Description**: Letterhead template to use
- **Source**: Configured letterheads

### PDF Options

#### Page Size
- **Field Type**: Select dropdown
- **Options**: A4, Letter, Legal, A3
- **Default**: A4

#### Orientation
- **Field Type**: Select dropdown
- **Options**: Portrait, Landscape
- **Default**: Portrait

#### Include Attachments
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Merge document attachments into PDF

## Variables Usage

### Input Variables
- `{{doc_name}}`: Document to print
- `{{print_format_name}}`: Dynamic format selection
- `{{file_name}}`: Dynamic file naming

### Output Variables
- `{{pdf_file_path}}`: Path to generated PDF
- `{{pdf_file_url}}`: URL to access PDF
- `{{pdf_file_size}}`: File size in bytes
- `{{pdf_page_count}}`: Number of pages

## Common Use Cases

### 1. Invoice Generation
```
Doctype: Sales Invoice
Document Name: {{invoice_id}}
Print Format: Sales Invoice
File Name: Invoice-{{invoice_number}}.pdf
Save Location: Private files
```

### 2. Report Generation
```
Doctype: Custom Report
Document Name: {{report_id}}
Print Format: Detailed Report
Page Size: A4
Orientation: Landscape
```

### 3. Certificate Creation
```
Doctype: Training Certificate
Document Name: {{certificate_id}}
Print Format: Certificate Template
Letterhead: Company Letterhead
Save Location: Public files
```

### 4. Batch Document Processing
```
Loop through document list:
  Doctype: Purchase Order
  Document Name: {{current_po}}
  File Name: PO-{{po_number}}-{{date}}.pdf
```

### 5. Email Attachment Preparation
```
Doctype: Quotation
Document Name: {{quote_id}}
Print Format: Customer Quotation
Save Location: Temporary
Use output in Send Mail node
```

## Best Practices

1. **Format Selection**: Choose appropriate print formats
2. **File Naming**: Use descriptive, unique file names
3. **Storage Management**: Clean up temporary files
4. **Error Handling**: Handle missing documents gracefully
5. **Performance**: Consider file size for large documents
6. **Permissions**: Ensure proper file access permissions
7. **Template Design**: Optimize print formats for PDF
8. **Batch Processing**: Process large batches asynchronously

## Related Nodes
- **Send Mail**: To email generated PDFs
- **File to OCR**: To extract text from PDFs
- **ChatNext Assistant Show File**: To display PDFs
- **Data to Doc**: To create documents before printing

## Technical Notes
- Uses wkhtmltopdf or similar PDF engine
- Supports custom CSS in print formats
- Handles images and media embedding
- Maintains document permissions
- Supports barcode and QR code generation
- Handles multi-language content
- Preserves formatting and styles
- Supports digital signatures

---

**Last Updated:** March 17, 2025 at 10:20:13 AM
