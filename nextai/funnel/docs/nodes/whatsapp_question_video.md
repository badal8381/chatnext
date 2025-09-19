<!-- Last Updated: 2024-08-30 20:32:51.971822 -->
# WhatsApp Video Question

## Overview
The WhatsApp Video Question node collects video attachments via WhatsApp. It requests video files from users, validates them, and stores them for processing in workflows.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Request for video
- **Example**: "Please record a video message"

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store video path

### Video Requirements
- **Field Type**: Configuration options
- **Max Duration**: Number field (seconds)
- **Max File Size**: Number field (MB)
- **Default**: 16MB

### Validation Message
- **Field Type**: Text field
- **Default**: "Please send a valid video"

## Common Use Cases
- Video testimonials
- Video verification
- Instructional videos
- Problem demonstration
- Video messages
- Evidence collection

## Technical Notes
- Accepts MP4, AVI, MOV formats
- Stores video URL and path
- Validates duration and size
- Can extract video metadata
- Supports compression options

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
