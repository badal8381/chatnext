<!-- Last Updated: 2024-08-30 20:32:51.143957 -->
# Assistant Preview File

## Overview
The Assistant Preview File node displays files to users within the ChatNext Assistant interface. This node allows users to preview documents, images, and other file types directly in the conversation without requiring separate downloads. It supports both file path references and File document references, with optional download functionality.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Show documents to users during conversations
- Display images, PDFs, or other media files
- Provide file previews before download
- Share generated reports or certificates
- Show attachment contents in context
- Display reference materials
- Present visual content like charts or diagrams
- Allow users to review files before taking action

## Configuration Fields

### File Reference
- **File Doc Name or Path**: Text field (required)
  - Can be either:
    - Direct file path (e.g., `/files/document.pdf`)
    - File document name from Frappe File doctype
  - Supports variable interpolation like `{{file_path}}`
  - Plain text format input

### File Source Type
- **Open File Doc**: Checkbox
  - Default: false (uses file path)
  - When enabled: Treats input as File document name
  - When disabled: Treats input as direct file path
  - Description: "When checked it would open the File doc instead of file path"

### Download Options
- **Enable Download**: Checkbox
  - Default: false
  - When enabled: Shows download button with file preview
  - When disabled: Preview only, no download option
  - Allows users to save files locally

## Variables Usage

### Input Variables
- `{{file_path}}`: Dynamic file path or document name
- `{{document_name}}`: Reference to document attachments
- `{{generated_file}}`: Path to dynamically created files
- `{{attachment_url}}`: URL to file attachments

### Example Variable Usage
```
File Doc Name or Path: {{generated_report_path}}
Open File Doc: true
Enable Download: true
```

Or for direct file paths:
```
File Doc Name or Path: /files/{{user_id}}/certificate_{{certificate_id}}.pdf
Open File Doc: false
Enable Download: true
```

## Common Use Cases

### 1. Document Review and Approval
```
File Path: {{document_for_review}}
Open File Doc: true
Enable Download: false
```
- Display contracts, proposals, or reports for review
- Allow users to read content before approval/rejection

### 2. Certificate or Report Generation
```
File Path: {{generated_certificate}}
Open File Doc: false
Enable Download: true
```
- Show generated certificates, invoices, or reports
- Allow users to download their documents

### 3. Reference Material Display
```
File Path: /files/help/{{topic}}_guide.pdf
Open File Doc: false
Enable Download: false
```
- Display help documents, manuals, or guides
- Provide contextual reference materials

### 4. Image Gallery or Portfolio
```
File Path: {{product_image}}
Open File Doc: true
Enable Download: false
```
- Show product images, portfolio items, or galleries
- Display visual content in conversations

### 5. Attachment Preview
```
File Path: {{email_attachment}}
Open File Doc: true
Enable Download: true
```
- Preview email attachments before action
- Allow download of important attachments

### 6. Invoice or Receipt Display
```
File Path: {{invoice_file}}
Open File Doc: true
Enable Download: true
```
- Display billing documents
- Allow customers to download receipts

## Best Practices

### File Management
1. **File Paths**: Use absolute paths or proper File document references
2. **File Validation**: Ensure files exist before attempting to display
3. **File Size**: Consider file size limitations for preview
4. **File Types**: Test with different file formats (PDF, images, documents)
5. **Permissions**: Verify user has access to view the file

### User Experience
1. **Loading States**: Handle file loading gracefully
2. **Error Handling**: Provide clear messages if files can't be displayed
3. **Mobile Optimization**: Ensure files display properly on mobile devices
4. **Accessibility**: Provide alternative text for images when possible
5. **Performance**: Optimize large files for quick loading

### Security Considerations
1. **Access Control**: Verify user permissions before showing files
2. **File Validation**: Validate file types and content
3. **Path Sanitization**: Sanitize file paths to prevent directory traversal
4. **Sensitive Content**: Be careful with confidential documents
5. **Download Logging**: Log file downloads for audit purposes

### Variable Usage
1. **Dynamic Paths**: Use variables for flexible file references
2. **Error Fallbacks**: Consider default files if variables are empty
3. **Path Validation**: Validate variable content before use
4. **Null Handling**: Handle cases where file variables might be null

## Related Nodes
- **Create Print File**: For generating files to display
- **Assistant Message**: For providing context about files
- **Assistant Multi Actions**: For actions after file preview
- **Data to Doc**: For creating File documents
- **File to OCR**: For processing file content
- **Send File Message WhatsApp**: For file sharing on WhatsApp
- **Assistant Form Question**: For collecting feedback about files
- **Variable Filter**: For processing file-related variables
- **Create Doctype**: For creating structured file references

## Technical Notes
- Supports various file formats (PDF, images, documents, etc.)
- File preview capabilities depend on browser support
- Large files may require streaming or chunked loading
- File document references integrate with Frappe's File system
- Download functionality respects file permissions
- Supports both embedded preview and modal display
- Automatically handles file type detection
- Integrates with Frappe's file security system
- Supports file thumbnails for quick preview
- Can handle both public and private files based on permissions

## File Format Support
- **PDF**: Full preview with pagination
- **Images**: Direct display (JPEG, PNG, GIF, WebP)
- **Documents**: Preview available for Word, Excel (browser dependent)
- **Text Files**: Direct text display
- **Videos**: Video player integration
- **Audio**: Audio player for supported formats
- **Archives**: File listing for ZIP files (preview dependent)

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
