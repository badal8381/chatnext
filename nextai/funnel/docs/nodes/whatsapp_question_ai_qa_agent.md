<!-- Last Updated: 2024-08-30 20:32:51.878897 -->
# WhatsApp AI Q&A Agent

## Overview
The WhatsApp AI Q&A Agent node provides AI-powered conversational capabilities for WhatsApp. It uses natural language processing to understand user queries and provide intelligent responses, enabling sophisticated chatbot interactions.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### AI Configuration

#### AI Model
- **Field Type**: Select dropdown
- **Options**: GPT-3.5, GPT-4, Custom model
- **Default**: GPT-3.5

#### System Prompt
- **Field Type**: Textarea (required)
- **Description**: Instructions for AI behavior
- **Example**: "You are a helpful customer service agent..."

#### Knowledge Base
- **Field Type**: Multi-select
- **Description**: Reference documents for AI
- **Optional**: Can use dynamic context

### Conversation Settings

#### Max Turns
- **Field Type**: Number field
- **Default**: 10
- **Description**: Maximum conversation exchanges

#### Exit Keywords
- **Field Type**: Text field
- **Default**: "exit, quit, done"
- **Description**: Keywords to end conversation

#### Session Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store conversation

### Response Configuration

#### Response Format
- **Field Type**: Select dropdown
- **Options**: Natural, Structured, JSON
- **Default**: Natural

#### Max Response Length
- **Field Type**: Number field
- **Default**: 500 characters

## Variables Usage

### Input Variables
- `{{context}}`: Conversation context
- `{{user_profile}}`: User information
- `{{knowledge_base}}`: Reference data

### Output Variables
- `{{conversation_history}}`: Full conversation log
- `{{ai_responses}}`: AI-generated responses
- `{{extracted_data}}`: Structured data from conversation
- `{{conversation_summary}}`: AI-generated summary

## Common Use Cases

### 1. Customer Support Bot
```
System Prompt: "Help customers with product inquiries"
Knowledge Base: Product documentation
Max Turns: 20
Extract: Issue type, resolution
```

### 2. Sales Assistant
```
System Prompt: "Qualify leads and book appointments"
Knowledge Base: Product catalog, pricing
Extract: Lead score, interest level
```

### 3. FAQ Bot
```
System Prompt: "Answer frequently asked questions"
Knowledge Base: FAQ database
Response Format: Structured
```

### 4. Survey Collector
```
System Prompt: "Collect survey responses conversationally"
Extract: Survey answers in JSON
Max Turns: 15
```

### 5. Language Tutor
```
System Prompt: "Help users practice language"
Response Format: Natural with corrections
Session tracking enabled
```

## Best Practices

1. **Clear Prompts**: Write specific system prompts
2. **Knowledge Management**: Keep knowledge base updated
3. **Exit Strategy**: Provide clear exit options
4. **Context Limits**: Set appropriate conversation limits
5. **Error Handling**: Handle AI failures gracefully
6. **Data Extraction**: Define what data to extract
7. **Testing**: Test with various scenarios

## Technical Notes
- Uses OpenAI or custom LLM APIs
- Maintains conversation context
- Supports multi-turn conversations
- Extracts structured data
- Handles multiple languages
- Implements token limits
- Provides conversation summaries
- Logs all interactions

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
