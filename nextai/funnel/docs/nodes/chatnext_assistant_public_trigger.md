<!-- Last Updated: 2024-08-30 20:32:51.030930 -->
# Public Assistant Trigger

## Overview
The Public Assistant Trigger node creates a publicly accessible entry point for ChatNext Assistant conversations. This trigger allows external users or systems to initiate funnel workflows through the ChatNext Assistant interface without requiring authentication. It's designed for public-facing conversational interfaces and automated processes.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Trigger
- **Element Type**: Trigger
- **Chatbot Node**: Yes

## When to Use It
Use this node when you need to:
- Create public entry points for customer service chats
- Allow anonymous users to start conversations
- Implement public information kiosks
- Provide support chat for website visitors
- Create accessible help systems
- Set up automated public services
- Enable guest user interactions
- Build public-facing AI assistants

## Configuration Fields

### Action Definition
- **Name of Action**: Text field (required)
  - Defines the name/identifier for this public trigger
  - Plain text format
  - Used as the node label automatically
  - Should be descriptive and unique
  - Examples: "Customer Support", "Product Inquiry", "General Help"

### Internal Fields
- **node_label**: Hidden field
  - Automatically calculated from "Name of Action"
  - System field for internal labeling
  - Not user-editable

## Variables Usage
This node doesn't create specific variables but can access context from the trigger event:

### Available Context Variables
- `{{trigger_source}}`: Source of the trigger activation
- `{{session_id}}`: Unique session identifier
- `{{timestamp}}`: When the trigger was activated
- `{{user_agent}}`: Browser/client information (if web-based)
- `{{ip_address}}`: Client IP address (if available)

### Example Usage in Subsequent Nodes
```json
{
  "welcome_message": "Welcome to {{action_name}} support!",
  "session": "{{session_id}}",
  "started_at": "{{timestamp}}"
}
```

## Common Use Cases

### 1. Customer Support Chat
```
Name of Action: "Customer Support"
```
- Provides 24/7 support access
- Handles common inquiries
- Escalates complex issues

### 2. Product Information Assistant
```
Name of Action: "Product Inquiry"
```
- Answers product questions
- Provides specifications
- Assists with selection

### 3. Service Request Portal
```
Name of Action: "Service Request"
```
- Collects service requests
- Routes to appropriate departments
- Tracks request status

### 4. General Help Desk
```
Name of Action: "General Help"
```
- Provides general information
- Directs users to resources
- Offers step-by-step guidance

### 5. Anonymous Feedback Collection
```
Name of Action: "Feedback Portal"
```
- Collects user feedback
- Processes suggestions
- Routes complaints appropriately

### 6. Public Information Kiosk
```
Name of Action: "Information Kiosk"
```
- Provides location information
- Offers service details
- Displays operating hours

## Best Practices

### Naming Convention
1. **Descriptive Names**: Use clear, meaningful names that describe the purpose
2. **Consistent Naming**: Follow organizational naming standards
3. **User-Friendly**: Names should be understandable to end users
4. **Unique Identifiers**: Avoid duplicate names across triggers

### Security Considerations
1. **Public Access**: Remember this is publicly accessible
2. **Rate Limiting**: Implement appropriate rate limiting
3. **Data Privacy**: Don't collect sensitive information without consent
4. **Input Validation**: Validate all user inputs thoroughly
5. **Monitoring**: Log and monitor public access patterns

### User Experience
1. **Clear Purpose**: Make the trigger's purpose immediately clear
2. **Welcoming Interface**: Design friendly, approachable interactions
3. **Quick Response**: Ensure fast response times for public users
4. **Fallback Options**: Provide alternatives when the system is unavailable
5. **Accessibility**: Consider users with different abilities and technologies

### Performance Optimization
1. **Resource Management**: Monitor resource usage for public endpoints
2. **Caching**: Implement caching for frequently requested information
3. **Load Balancing**: Distribute load across multiple instances if needed
4. **Error Handling**: Gracefully handle high traffic and errors

### Content Management
1. **Regular Updates**: Keep information current and accurate
2. **Content Review**: Regularly review and update responses
3. **Multi-language Support**: Consider multiple language options
4. **Cultural Sensitivity**: Ensure content is appropriate for diverse audiences

## Related Nodes
- **Assistant Message**: For sending welcome messages and information
- **Assistant Text Question**: For collecting basic information from public users
- **Assistant Form Question**: For structured data collection
- **Assistant Multi Actions**: For presenting options to public users
- **Variable Filter**: For processing public user inputs
- **Send Notification**: For alerting staff about public inquiries
- **Data to Doc**: For storing public interactions
- **Trigger Funnel**: For starting different processes based on public requests
- **ChatGPT Message**: For AI-powered responses to public queries

## Technical Notes
- Publicly accessible without authentication requirements
- Generates unique session identifiers for each interaction
- Supports high-concurrency public access
- Integrates with ChatNext Assistant interface
- Can be embedded in websites or accessed directly
- Maintains session state throughout the conversation
- Supports both web and API access methods
- Automatically handles session management and cleanup
- Can be rate-limited for security and performance
- Logs all public interactions for analysis and monitoring

## Implementation Considerations
1. **Deployment**: Ensure proper deployment in public-facing environments
2. **Monitoring**: Set up monitoring and alerting for public endpoints
3. **Scaling**: Plan for potential high-volume public usage
4. **Backup**: Implement backup systems for critical public services
5. **Documentation**: Provide clear documentation for public API usage

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
