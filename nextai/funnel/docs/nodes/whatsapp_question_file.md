<!-- Last Updated: 2024-08-30 20:32:51.948440 -->
# WhatsApp File Question

## Overview
The WhatsApp File Question node collects file attachments via WhatsApp. It waits for users to send documents, images, or other files, validates them, and stores them for processing in the workflow.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Request for file upload
- **Example**: "Please upload your document"

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store file information

### Accepted File Types
- **Field Type**: Multi-select
- **Options**: Image, Document, Video, Audio, Any
- **Default**: Any

### Maximum File Size
- **Field Type**: Number field
- **Default**: 10MB
- **Description**: Maximum allowed file size

### Validation Message
- **Field Type**: Text field
- **Default**: "Please send a valid file"

## Common Use Cases
- Document collection
- ID verification
- Receipt uploads
- Photo submissions
- Contract signing
- Evidence collection

## Technical Notes
- Stores file URL and metadata
- Validates file type and size
- Downloads and saves files
- Returns file path variable
- Supports multiple file formats

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
