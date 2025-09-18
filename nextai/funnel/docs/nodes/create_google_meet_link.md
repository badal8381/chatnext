<!-- Last Updated: 2024-12-17 16:58:19.032799 -->
# Create Google Meet Link

## Overview
The Create Google Meet Link node generates Google Meet video conferencing links programmatically through the Google Calendar API. It enables automated meeting creation and scheduling within workflows.

## Category and Type
- **Category**: Integration
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Meeting Setup

#### Meeting Title
- **Field Type**: Text field (required)
- **Description**: Meeting name/title
- **Supports**: Variables

#### Description
- **Field Type**: Textarea
- **Description**: Meeting description/agenda

#### Start Time
- **Field Type**: DateTime field (required)
- **Format**: YYYY-MM-DD HH:MM:SS

#### End Time
- **Field Type**: DateTime field (required)
- **Format**: YYYY-MM-DD HH:MM:SS

### Attendees

#### Attendee Emails
- **Field Type**: Textarea
- **Description**: Comma-separated email list
- **Supports**: Variables like {{attendee_list}}

#### Send Invitations
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Send calendar invites

### Meeting Options

#### Add to Calendar
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Create calendar event

#### Guest Permissions
- **Field Type**: Checkboxes
- **Options**:
  - Can modify event
  - Can invite others
  - Can see guest list

## Variables Usage

### Input Variables
- `{{meeting_title}}`: Dynamic title
- `{{attendees}}`: Participant emails
- `{{meeting_time}}`: Start time

### Output Variables
- `{{meet_link}}`: Google Meet URL
- `{{event_id}}`: Calendar event ID
- `{{html_link}}`: Calendar event link

## Common Use Cases

### 1. Client Meetings
```
Title: "Meeting with {{client_name}}"
Add to Calendar: true
Send Invitations: true
Include agenda in description
```

### 2. Team Sync
```
Title: "Team Sync - {{date}}"
Recurring: Weekly
Guest can see guest list
```

### 3. Training Sessions
```
Title: {{training_topic}}
Duration: 2 hours
Record meeting enabled
Send reminders
```

## Best Practices

1. **API Setup**: Configure Google API properly
2. **Permissions**: Set appropriate guest permissions
3. **Time Zones**: Handle timezone conversions
4. **Calendar Sync**: Ensure calendar integration
5. **Reminder Setup**: Configure meeting reminders
6. **Link Security**: Share links securely

## Technical Notes
- Requires Google Calendar API access
- Uses OAuth 2.0 authentication
- Creates calendar events automatically
- Supports recurring meetings
- Handles guest permissions
- Sends calendar invitations
- Manages meeting settings

---

**Last Updated:** December 17, 2024 at 04:58:19 PM
