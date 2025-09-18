<!-- Last Updated: 2024-08-30 20:32:52.197551 -->
# Send WhatsApp Audio

## Overview
The Send WhatsApp Audio node sends audio files and voice messages via WhatsApp. It supports various audio formats and handles encoding for optimal delivery.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Audio Source
- **Field Type**: Select dropdown (required)
- **Options**: File path, URL, Variable
- **Description**: Audio source location

### Audio Path/URL
- **Field Type**: Text field (required)
- **Description**: Path or URL to audio file
- **Supports**: Variables like {{audio_path}}

### Recipient
- **Field Type**: Text field (required)
- **Description**: WhatsApp number
- **Format**: +1234567890

### Audio Type
- **Field Type**: Select dropdown
- **Options**: Voice note, Audio file
- **Default**: Audio file

## Common Use Cases
- Voice messages
- Audio instructions
- Podcast clips
- Music files
- Voice notifications
- Audio alerts

## Technical Notes
- Supports MP3, OGG, AAC, M4A
- Maximum size: 16MB
- Auto-converts formats
- Optimizes for WhatsApp
- Preserves audio quality

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
