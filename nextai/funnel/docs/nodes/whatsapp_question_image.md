<!-- Last Updated: 2024-08-30 20:32:52.111415 -->
# WhatsApp Image Question

## Overview
The WhatsApp Image Question node collects image attachments via WhatsApp. It specifically requests and validates image files, storing them for processing in workflows.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Request for image
- **Example**: "Please send a photo of the item"

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store image path

### Image Requirements
- **Field Type**: Checkboxes
- **Options**:
  - Require high resolution
  - Allow multiple images
  - Auto-compress

### Maximum File Size
- **Field Type**: Number field
- **Default**: 5MB

### Validation Message
- **Field Type**: Text field
- **Default**: "Please send a valid image"

## Common Use Cases
- Photo verification
- Damage assessment
- Product photos
- ID card images
- Profile pictures
- Visual feedback

## Technical Notes
- Accepts JPEG, PNG, GIF formats
- Stores image URL and path
- Can extract image metadata
- Supports image compression
- Returns file path for processing

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
