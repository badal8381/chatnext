<!-- Last Updated: 2024-08-30 20:32:51.288701 -->
# ChatNext Assistant AI Q&A Agent

## Overview
The ChatNext Assistant AI Q&A Agent node enables AI-powered question and answer interactions within the ChatNext assistant interface. This node allows workflows to engage in intelligent conversations with users, gather information, provide assistance, and guide users through complex processes using AI agents.

**Category**: ChatNext Assistant
**Type**: Action Node (can also be used as Awaiting Action)
**Label**: Assistant QA Agent

## When to Use
Use the ChatNext Assistant AI Q&A Agent node when you need to:
- Create interactive AI-powered conversations in ChatNext
- Gather information from users through natural conversation
- Provide intelligent customer support
- Guide users through complex processes
- Answer questions based on context and knowledge base
- Qualify leads through conversational interfaces
- Perform intelligent data collection
- Create chatbot experiences within workflows
- Handle multi-turn conversations
- Provide personalized assistance based on user context

## Configuration Fields

### 1. Select AI Agent
**Field Type**: Select (Dropdown with search)
**Required**: Yes
**Default**: Empty
**Data Source**: `/api/method/nextai.funnel.doctype.funnel_task.chat_agent_apis.get_ai_assistant_list`

**Description**: Choose the AI assistant agent to handle the conversation.

**How It Works**:
- Fetches list of available AI assistants from the system
- Each assistant has specific capabilities and training
- The selected assistant determines conversation style and knowledge
- Different assistants may have different permissions and access

**Available Agents**:
The dropdown dynamically loads available AI agents which may include:
- General Support Agent
- Technical Support Specialist
- Sales Assistant
- HR Assistant
- Finance Assistant
- Custom trained agents

**Selection Considerations**:
- Choose agent based on conversation purpose
- Consider agent's training and expertise
- Match agent to user's expected needs
- Check agent availability and permissions

**Variable Usage**:
```
{{agent_id}}
{{default_assistant}}
{{department_agent}}
```

### 2. First Message To Send AI (optional)
**Field Type**: Auto-Complete Custom Component
**Required**: No
**Default**: Empty

**Description**: The initial message to send to the user when the conversation starts. This sets the context and tone for the interaction.

**How It Works**:
- Sent automatically when conversation begins
- Can include variables for personalization
- Sets user expectations
- Provides context for the conversation

**Variable Usage**:
Build dynamic greetings using variables:
```
Hello {{user_name}}, I'm here to help you with {{issue_type}}.
Based on your account, I can see you're inquiring about {{product_name}}.
How can I assist you today?
```

**Message Examples**:

**Customer Support**:
```
Hi {{customer_name}}! I'm your AI assistant for today.
I can help you with:
- Order status and tracking
- Product information
- Technical support
- Returns and refunds

What would you like help with?
```

**Lead Qualification**:
```
Welcome! I'm here to understand your needs better.
Could you tell me about your current challenges with {{service_area}}?
```

**Technical Assistance**:
```
Hello! I'm the technical support AI.
I see you're experiencing issues with {{system_name}}.
Let me help you troubleshoot this step by step.
```

**HR Onboarding**:
```
Welcome to {{company_name}}, {{employee_name}}!
I'm here to guide you through the onboarding process.
Let's start with getting your workspace set up.
```

**Best Practices**:
- Keep initial message welcoming and clear
- State the AI's purpose and capabilities
- Include relevant context from workflow
- Set expectations for the conversation
- Use professional but friendly tone

### 3. Variable To Store Output
**Field Type**: Text Field
**Required**: Yes
**Default**: Empty

**Description**: The variable name where the conversation output and collected data will be stored.

**How It Works**:
- Stores the complete conversation transcript
- Includes user responses and AI messages
- May contain extracted data and insights
- Available for use in subsequent workflow nodes

**Naming Conventions**:
- Use descriptive names: `support_conversation`, `lead_qualification`
- Avoid spaces and special characters
- Consider prefixing: `ai_conversation_data`
- Be consistent across workflows

**Output Structure**:
The stored variable typically contains:
```javascript
{
  "conversation": [
    {
      "role": "assistant",
      "message": "Hello, how can I help?",
      "timestamp": "2024-01-15T10:00:00Z"
    },
    {
      "role": "user",
      "message": "I need help with my order",
      "timestamp": "2024-01-15T10:00:30Z"
    }
  ],
  "extracted_data": {
    "issue_type": "order_inquiry",
    "order_number": "ORD-12345",
    "sentiment": "neutral"
  },
  "summary": "Customer inquired about order status",
  "resolution": "Provided tracking information",
  "duration": 300,
  "messages_count": 8
}
```

## Variables Available

### Input Variables
The node can access all workflow variables:
- `{{doc}}` - Current document context
- `{{user}}` - User information
- `{{trigger_data}}` - Data from workflow trigger
- Custom variables from previous nodes
- Session and context data

### Output Variables
Stored in the specified variable name:
- **conversation**: Full conversation transcript
- **extracted_data**: Structured data from conversation
- **summary**: AI-generated conversation summary
- **user_intent**: Identified user intent
- **resolution_status**: How the conversation ended
- **follow_up_required**: Boolean for follow-up needs

## Common Use Cases

### 1. Customer Support Automation
**Agent**: Customer Support AI
**First Message**:
```
Hello! I'm here to help with your support request.
Your ticket #{{ticket_id}} has been created.
Please describe your issue in detail.
```
**Variable**: customer_support_data

**Workflow**:
1. Receive support request
2. Start AI conversation
3. Gather issue details
4. Provide solutions or escalate
5. Log conversation

### 2. Lead Qualification
**Agent**: Sales Assistant AI
**First Message**:
```
Hi {{lead_name}}, thanks for your interest in our {{product_category}}.
I'd like to understand your needs better to recommend the best solution.
What's your primary use case?
```
**Variable**: lead_qualification_data

**Process**:
- Gather requirements
- Assess budget and timeline
- Identify decision makers
- Score and qualify lead
- Route to appropriate sales team

### 3. Employee Onboarding
**Agent**: HR Assistant AI
**First Message**:
```
Welcome to {{company_name}}, {{new_employee}}!
I'll help you complete your onboarding.
Let's start with your personal information verification.
```
**Variable**: onboarding_conversation

**Steps**:
- Verify personal details
- Explain company policies
- Guide through forms
- Answer questions
- Schedule orientations

### 4. Technical Troubleshooting
**Agent**: Technical Support AI
**First Message**:
```
I'll help diagnose your technical issue.
System: {{system_name}}
Error: {{error_code}}
When did this issue first occur?
```
**Variable**: troubleshooting_session

### 5. Product Recommendations
**Agent**: Shopping Assistant AI
**First Message**:
```
Hi! I'll help you find the perfect {{product_type}}.
What features are most important to you?
```
**Variable**: product_recommendation_data

## Best Practices

### 1. Agent Selection
- **Match Expertise**: Choose agent trained for the task
- **Consider Context**: Use appropriate agent for user type
- **Check Availability**: Ensure agent is active
- **Test Thoroughly**: Verify agent responses

### 2. First Message Design
- **Be Welcoming**: Start with friendly greeting
- **Set Context**: Explain purpose clearly
- **Guide User**: Suggest next steps
- **Include Personalization**: Use available user data

### 3. Variable Management
- **Clear Naming**: Use descriptive variable names
- **Structure Data**: Organize output for easy access
- **Handle Errors**: Plan for conversation failures
- **Extract Key Data**: Parse important information

### 4. Conversation Flow
- **Natural Language**: Keep interactions conversational
- **Progressive Disclosure**: Don't overwhelm with questions
- **Confirmation**: Verify important information
- **Graceful Exit**: Provide clear conclusion

## Advanced Configuration

### Dynamic Agent Selection
Use variables to select agents dynamically:
```
Agent: {{department}}_support_agent
Agent: {{language}}_assistant
Agent: {{skill_level}}_technical_ai
```

### Contextual First Messages
Build context-aware greetings:
```
{{time_greeting}}, {{user.name}}!
{{previous_interaction ? "Welcome back" : "Nice to meet you"}}!
I see you're calling about {{last_topic || "getting started"}}.
```

### Multi-Language Support
Configure for different languages:
```
First Message: {{user.language == "es" ? "Hola" : "Hello"}}...
Agent: multilingual_support_ai
```

## Integration Examples

### With Other ChatNext Nodes
```
AI Q&A Agent → Show Document → Get Confirmation → Process Request
```

### With Data Nodes
```
Fetch Customer Data → AI Q&A Agent → Update CRM → Send Summary
```

### With Conditional Logic
```
AI Q&A Agent → Evaluate Intent → Route to Department → Assign Agent
```

## Error Handling

### Common Issues

1. **Agent Not Available**
   - Solution: Have fallback agent configured
   - Check agent service status

2. **Conversation Timeout**
   - Solution: Set appropriate timeout values
   - Implement re-engagement logic

3. **Invalid User Input**
   - Solution: AI should handle gracefully
   - Guide user to valid inputs

4. **Context Loss**
   - Solution: Maintain session state
   - Refresh context periodically

### Recovery Strategies
```
Try: Start AI conversation
If agent unavailable:
  → Use fallback agent
  → Or route to human agent
If timeout:
  → Save partial data
  → Offer to continue later
```

## Performance Considerations

1. **Response Time**: AI responses may take 1-3 seconds
2. **Concurrent Conversations**: Limited by AI service capacity
3. **Context Window**: Long conversations may exceed limits
4. **Token Usage**: Each message consumes AI tokens
5. **Session Management**: Active sessions consume resources

## Security and Privacy

1. **Data Handling**: Conversations may contain sensitive information
2. **User Authentication**: Verify user identity when needed
3. **PII Protection**: Mask sensitive data in logs
4. **Compliance**: Ensure GDPR/privacy compliance
5. **Audit Trail**: Log conversations appropriately

## Limitations

1. **No Voice Support**: Text-based conversations only
2. **Context Limits**: Long conversations may lose context
3. **Real-time Constraints**: Not suitable for instant responses
4. **Language Support**: Limited to AI agent's training
5. **Complex Logic**: May struggle with complex business rules

## Related Nodes

- **ChatNext Assistant Message**: For one-way messages
- **ChatNext Assistant Text Question**: For simple text input
- **ChatNext Assistant Multi Actions**: For action selection
- **ChatNext Assistant Form Question**: For structured data collection
- **ChatGPT Message**: For backend AI processing

## Tips for Success

1. **Train Agents Well**: Provide good training data
2. **Test Conversations**: Run through common scenarios
3. **Monitor Performance**: Track conversation success rates
4. **Iterate and Improve**: Refine based on user feedback
5. **Provide Fallbacks**: Always have backup options
6. **Set Clear Expectations**: Tell users it's AI
7. **Keep Context Relevant**: Don't overload with information
8. **Handle Edge Cases**: Plan for unexpected inputs

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
