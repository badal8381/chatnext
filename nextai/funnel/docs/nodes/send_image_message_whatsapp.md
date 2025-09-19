<!-- Last Updated: 2024-08-30 20:32:52.219395 -->
# Send WhatsApp Image

## Overview
The Send WhatsApp Image node sends images via WhatsApp with optional captions. It handles image formatting, compression, and delivery while maintaining quality and supporting various image formats.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Image Source
- **Field Type**: Select dropdown (required)
- **Options**: File path, URL, Variable
- **Description**: Image source location

### Image Path/URL
- **Field Type**: Text field (required)
- **Description**: Path or URL to image
- **Supports**: Variables like {{image_path}}

### Caption
- **Field Type**: Textarea (optional)
- **Description**: Image caption text
- **Max Length**: 1024 characters
- **Supports**: Variables and emojis

### Recipient
- **Field Type**: Text field (required)
- **Description**: WhatsApp number
- **Format**: +1234567890

## Common Use Cases
- Product images
- Order confirmations
- Visual instructions
- QR codes
- Infographics
- Receipts
- Certificates

## Technical Notes
- Supports JPEG, PNG, GIF formats
- Auto-compresses large images
- Maximum file size: 5MB
- Maintains aspect ratio
- Supports caption formatting

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
