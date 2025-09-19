<!-- Last Updated: 2024-12-17 16:58:54.290598 -->
# Create Zoom Meeting Link

## Overview
The Create Zoom Meeting Link node generates Zoom meeting links programmatically through the Zoom API. It enables automated meeting scheduling and link generation within workflows.

## Category and Type
- **Category**: Integration
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Meeting Configuration

#### Meeting Topic
- **Field Type**: Text field (required)
- **Description**: Meeting title/topic
- **Supports**: Variables like {{meeting_subject}}

#### Meeting Type
- **Field Type**: Select dropdown
- **Options**:
  - Instant meeting
  - Scheduled meeting
  - Recurring meeting
- **Default**: Scheduled meeting

#### Start Time
- **Field Type**: DateTime field
- **Required for**: Scheduled meetings
- **Format**: YYYY-MM-DD HH:MM:SS

#### Duration
- **Field Type**: Number field
- **Default**: 60 minutes
- **Description**: Meeting duration

### Meeting Options

#### Password Required
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Require meeting password

#### Waiting Room
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Enable waiting room

#### Record Meeting
- **Field Type**: Select dropdown
- **Options**: None, Cloud, Local
- **Default**: None

#### Host Video
- **Field Type**: Checkbox
- **Default**: true

#### Participant Video
- **Field Type**: Checkbox
- **Default**: false

## Variables Usage

### Input Variables
- `{{meeting_topic}}`: Dynamic meeting topic
- `{{attendee_emails}}`: Participant emails
- `{{start_time}}`: Dynamic start time

### Output Variables
- `{{zoom_link}}`: Meeting join URL
- `{{meeting_id}}`: Zoom meeting ID
- `{{meeting_password}}`: Meeting password
- `{{host_url}}`: Host start URL

## Common Use Cases

### 1. Interview Scheduling
```
Topic: "Interview with {{candidate_name}}"
Type: Scheduled meeting
Duration: 45 minutes
Waiting Room: true
```

### 2. Webinar Creation
```
Topic: {{webinar_title}}
Type: Scheduled meeting
Record: Cloud
Registration required
```

### 3. Support Calls
```
Topic: "Support - Ticket #{{ticket_id}}"
Type: Instant meeting
Duration: 30 minutes
```

### 4. Team Meetings
```
Topic: "Daily Standup"
Type: Recurring meeting
Recurrence: Daily
Duration: 15 minutes
```

## Best Practices

1. **API Credentials**: Secure API key storage
2. **Time Zones**: Handle timezone correctly
3. **Calendar Integration**: Send calendar invites
4. **Password Security**: Use strong passwords
5. **Recording Consent**: Inform about recording
6. **Link Distribution**: Secure link sharing
7. **Fallback Options**: Handle API failures

## Technical Notes
- Requires Zoom API credentials
- Uses OAuth 2.0 authentication
- Supports Zoom Business features
- Handles rate limiting
- Creates calendar events
- Supports recurring meetings
- Manages meeting settings
- Provides join instructions

---

**Last Updated:** December 17, 2024 at 04:58:54 PM
