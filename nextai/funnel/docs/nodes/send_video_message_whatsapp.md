<!-- Last Updated: 2024-08-30 20:32:52.243026 -->
# Send WhatsApp Video

## Overview
The Send WhatsApp Video node sends video files via WhatsApp with optional captions. It handles video compression, format conversion, and delivery while optimizing for WhatsApp's requirements.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Video Source
- **Field Type**: Select dropdown (required)
- **Options**: File path, URL, Variable
- **Description**: Video source location

### Video Path/URL
- **Field Type**: Text field (required)
- **Description**: Path or URL to video
- **Supports**: Variables like {{video_path}}

### Caption
- **Field Type**: Textarea (optional)
- **Description**: Video caption
- **Max Length**: 1024 characters

### Recipient
- **Field Type**: Text field (required)
- **Description**: WhatsApp number
- **Format**: +1234567890

### Compression
- **Field Type**: Select dropdown
- **Options**: Auto, High quality, Compressed
- **Default**: Auto

## Common Use Cases
- Product demos
- Tutorial videos
- Event recordings
- Video messages
- Promotional content
- Support videos

## Technical Notes
- Supports MP4, AVI, MOV formats
- Auto-compresses large videos
- Maximum size: 16MB
- Converts unsupported formats
- Maintains video quality

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
