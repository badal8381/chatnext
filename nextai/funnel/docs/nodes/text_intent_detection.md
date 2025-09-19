<!-- Last Updated: 2024-08-30 20:32:51.854876 -->
# Text Intent Detection

## Overview
The Text Intent Detection node uses Natural Language Processing (NLP) to detect user intent from text. It classifies text into predefined categories, enabling intelligent routing and automated understanding of user requests in workflows.

## Category and Type
- **Category**: AI
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Classify customer inquiries
- Route messages based on intent
- Detect sentiment in text
- Categorize support tickets
- Understand user requests
- Implement chatbot logic
- Analyze feedback
- Trigger specific workflows based on intent

## Configuration Fields

### Text Input
- **Field Type**: Textarea (required)
- **Description**: Text to analyze for intent
- **Supports**: Variables like {{user_message}}

### Intent Categories
- **Field Type**: List/Multi-select
- **Description**: Predefined intent categories
- **Examples**:
  - Sales Inquiry
  - Technical Support
  - Billing Question
  - Complaint
  - Feedback

### NLP Model
- **Field Type**: Select dropdown
- **Options**:
  - Default classifier
  - Custom trained model
  - GPT-based classification
- **Default**: Default classifier

### Confidence Threshold
- **Field Type**: Number field
- **Range**: 0-1
- **Default**: 0.7
- **Description**: Minimum confidence for intent detection

### Detect Multiple Intents
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Allow multiple intent detection

### Include Entities
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Extract entities from text

## Variables Usage

### Input Variables
- `{{text_input}}`: Text to analyze
- `{{context}}`: Additional context for analysis

### Output Variables
- `{{detected_intent}}`: Primary intent detected
- `{{intent_confidence}}`: Confidence score
- `{{all_intents}}`: All detected intents with scores
- `{{entities}}`: Extracted entities (names, dates, etc.)
- `{{sentiment}}`: Sentiment analysis result

## Common Use Cases

### 1. Customer Support Routing
```
Text: {{customer_message}}
Categories: Technical, Billing, Sales, General
Route to appropriate department based on intent
```

### 2. Feedback Analysis
```
Text: {{feedback_text}}
Categories: Positive, Negative, Suggestion, Question
Trigger appropriate response workflow
```

### 3. Order Processing
```
Text: {{chat_message}}
Detect intents: Order, Cancel, Modify, Track
Extract entities: Order ID, Product names
```

### 4. FAQ Bot
```
Text: {{user_question}}
Match to FAQ categories
Return relevant answer based on intent
```

### 5. Email Classification
```
Text: {{email_body}}
Categories: Urgent, Normal, Spam, Newsletter
Route to appropriate folder
```

## Best Practices

1. **Training Data**: Use quality training data for custom models
2. **Category Definition**: Define clear, distinct categories
3. **Threshold Tuning**: Adjust confidence threshold based on use case
4. **Fallback Handling**: Handle low-confidence detections
5. **Context Usage**: Provide context for better accuracy
6. **Testing**: Test with various text inputs
7. **Monitoring**: Monitor and improve classification over time

## Related Nodes
- **ChatGPT Message**: For advanced text processing
- **Variable Filter**: For intent-based routing
- **WhatsApp AI Q&A Agent**: For conversational AI
- **Trigger Funnel**: To trigger intent-specific workflows

## Technical Notes
- Uses machine learning models for classification
- Supports multiple languages
- Can be trained on custom data
- Handles various text formats
- Provides confidence scores
- Extracts named entities
- Supports real-time processing
- Integrates with various NLP services

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
