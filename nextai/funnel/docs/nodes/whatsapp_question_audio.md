<!-- Last Updated: 2024-08-30 20:32:51.924988 -->
# WhatsApp Audio Question

## Overview
The WhatsApp Audio Question node collects audio messages or voice notes via WhatsApp. It waits for users to send audio recordings and stores them for processing.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Request for audio
- **Example**: "Please record your message"

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store audio path

### Audio Settings
- **Max Duration**: Number field (seconds)
- **Accept Voice Notes**: Checkbox (default: true)
- **Accept Audio Files**: Checkbox (default: true)

### Validation Message
- **Field Type**: Text field
- **Default**: "Please send a valid audio message"

## Common Use Cases
- Voice feedback
- Audio testimonials
- Voice commands
- Language samples
- Voice verification
- Customer complaints

## Technical Notes
- Accepts voice notes and audio files
- Supports MP3, OGG, AAC formats
- Stores audio URL and path
- Can extract audio metadata
- Duration validation available

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
