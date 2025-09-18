# Funnel Workflow Documentation - Complete Index

## Overview
Complete documentation for the NextAI Funnel workflow builder system, including all 85 nodes with detailed usage guides, configuration options, and best practices.

## Quick Links
- [Architecture Overview](README.md)
- [Developer Guide](developer_guide.md)
- [Quick Reference](node_reference.md)

## Node Documentation by Category

### 🎯 Triggers (13 nodes)
Start points for workflows that respond to various events.

- [Manual Trigger](nodes/manual_trigger.md) - Start workflows manually
- [Document Event Trigger](nodes/document_event_trigger.md) - Trigger on document events
- [Email Trigger](nodes/email_trigger.md) - Trigger on email receipt
- [Cron Trigger](nodes/cron_node.md) - Scheduled workflow execution
- [On Funnel Trigger](nodes/on_funnel_trigger.md) - Chain workflows together
- [WhatsApp Trigger](nodes/whatsapp_trigger.md) - WhatsApp message triggers
- [Personal WhatsApp Trigger](nodes/personal_whatsapp_trigger.md) - Personal WhatsApp automation
- [Personal WhatsApp Message Action Trigger](nodes/personal_whatsapp_message_action_trigger.md) - WhatsApp action triggers
- [ChatNext Assistant Trigger](nodes/chatnext_assistant_trigger.md) - In-app assistant triggers
- [ChatNext Assistant Public Trigger](nodes/chatnext_assistant_public_trigger.md) - Public assistant access
- [On Submit Assistant Trigger](nodes/on_submit_assistant_trigger.md) - Document submission triggers

### 💬 ChatNext Assistant (12 nodes)
Interactive assistant capabilities for user engagement.

- [Assistant Message](nodes/chatnext_assistant_message.md) - Send assistant messages
- [Assistant Text Question](nodes/chatnext_assistant_text_question.md) - Collect text input
- [Assistant Single Choice Question](nodes/chatnext_assistant_question_single_choice.md) - Multiple choice questions
- [Assistant Multi Actions](nodes/chatnext_assistant_multi_actions.md) - Action buttons
- [Assistant Dynamic Multi Actions](nodes/chatnext_dynamic_multi_actions.md) - Dynamic action selection
- [Assistant Form Question](nodes/chatnext_assistant_form_question.md) - Complex form collection
- [Assistant AI Q&A Agent](nodes/chatnext_assistant_ai_qa_agent.md) - AI-powered conversations
- [Assistant Document Approval](nodes/chatnext_assistant_document_approval.md) - Document approval flows
- [Assistant Show File](nodes/chatnext_assistant_show_file.md) - Display files
- [Assistant UI Action](nodes/chatnext_assistant_ui_action.md) - UI interactions
- [Assistant Close Modal](nodes/chatnext_assistant_close_modal.md) - Close assistant modal
- [Set Chatbot Status](nodes/set_chatbot_status.md) - Control chatbot state

### 📱 WhatsApp Business (19 nodes)
WhatsApp Business API integration for automated messaging.

- [Send WhatsApp Message](nodes/send_message_whatsapp.md) - Send text messages
- [Send WhatsApp Template](nodes/send_template_whatsapp.md) - Pre-approved templates
- [Send WhatsApp Image](nodes/send_image_message_whatsapp.md) - Send images
- [Send WhatsApp Video](nodes/send_video_message_whatsapp.md) - Send videos
- [Send WhatsApp Audio](nodes/send_audio_message_whatsapp.md) - Send audio files
- [Send WhatsApp File](nodes/send_file_message_whatsapp.md) - Send documents
- [WhatsApp Question Raw](nodes/whatsapp_question_raw.md) - Free text questions
- [WhatsApp Question Email](nodes/whatsapp_question_email.md) - Email collection
- [WhatsApp Question Mobile](nodes/whatsapp_question_mobile.md) - Phone number collection
- [WhatsApp Question Boolean](nodes/whatsapp_question_boolean.md) - Yes/No questions
- [WhatsApp Question Single Choice](nodes/whatsapp_question_single_choice.md) - Multiple choice
- [WhatsApp Question File](nodes/whatsapp_question_file.md) - File collection
- [WhatsApp Question Image](nodes/whatsapp_question_image.md) - Image collection
- [WhatsApp Question Video](nodes/whatsapp_question_video.md) - Video collection
- [WhatsApp Question Audio](nodes/whatsapp_question_audio.md) - Audio collection
- [WhatsApp AI Q&A Agent](nodes/whatsapp_question_ai_qa_agent.md) - AI conversations
- [On WhatsApp Reply](nodes/on_whatsapp_reply.md) - Wait for replies

### 📲 Personal WhatsApp (10 nodes)
Personal WhatsApp Web automation for individual accounts.

- [Personal WhatsApp Send Message](nodes/personal_whatsapp_send_message.md) - Send messages
- [Personal WhatsApp Select Session](nodes/personal_whatsapp_select_session.md) - Manage sessions
- [Personal WhatsApp Create Group](nodes/personal_whatsapp_create_group.md) - Create groups
- [Personal WhatsApp Leave Group](nodes/personal_whatsapp_leave_group.md) - Leave groups
- [Personal WhatsApp Add Members](nodes/personal_whatsapp_add_members_to_group.md) - Add group members
- [Personal WhatsApp Remove Members](nodes/personal_whatsapp_remove_members_from_group.md) - Remove members
- [Personal WhatsApp Send Poll](nodes/personal_whatsapp_send_poll.md) - Create polls
- [Personal WhatsApp Send Media](nodes/personal_whatsapp_send_media_file.md) - Send media files
- [Personal WhatsApp Text Question](nodes/personal_whatsapp_text_question.md) - Ask questions
- [Personal WhatsApp AI Agent](nodes/personal_whatsapp_ai_qa_agent.md) - AI assistant

### ✉️ Email (7 nodes)
Email automation and management capabilities.

- [Send Mail](nodes/send_mail.md) - Send emails
- [Send Bulk Mail](nodes/send_bulk_mail.md) - Mass email campaigns
- [Reply to Mail](nodes/reply_to_mail.md) - Email replies
- [On Email Reply](nodes/on_email_reply.md) - Wait for email replies
- [On Email Seen](nodes/on_email_seen.md) - Track email opens

### 📄 Document Operations (8 nodes)
Create, update, and manage Frappe documents.

- [Create Document](nodes/create_doctype.md) - Create new documents
- [Update Document](nodes/update_doctype.md) - Update existing documents
- [Data to Document](nodes/data_to_doc.md) - Complex document operations
- [Copy Document Fields](nodes/copy_doc_fields.md) - Copy between documents
- [Create Print File](nodes/create_print_file.md) - Generate PDFs
- [Add Comment](nodes/add_comment.md) - Add document comments
- [Add Tags](nodes/add_tags_to_doc.md) - Tag documents
- [Assign User](nodes/assign_user.md) - Assign documents to users

### 🤖 AI & Processing (5 nodes)
AI-powered processing and text analysis.

- [ChatGPT Message](nodes/chatgpt_message.md) - GPT text processing
- [ChatGPT Multi Prompt](nodes/chatgpt_multi_prompt.md) - Complex AI operations
- [Text Intent Detection](nodes/text_intent_detection.md) - NLP intent analysis
- [File to OCR](nodes/file_to_ocr.md) - Extract text from images

### 🔄 Control Flow (7 nodes)
Workflow control and synchronization.

- [Trigger Funnel](nodes/trigger_funnel.md) - Start other workflows
- [Wait Node](nodes/wait_node.md) - Pause execution
- [Wait Till Date](nodes/wait_till_date.md) - Schedule resumption
- [Wait for Nodes to Complete](nodes/wait_for_nodes_to_complete.md) - Synchronize branches
- [Stop Current Workflow](nodes/stop_current_workflow.md) - Terminate workflow
- [Split Array](nodes/split_array.md) - Parallel processing

### 🔧 Utilities (9 nodes)
Data manipulation and system integration.

- [Variable Filter](nodes/var_filter.md) - Transform variables
- [Execute Python](nodes/exec_python.md) - Run Python code
- [Execute Frappe Function](nodes/frappe_exec_dotted_path.md) - Call Frappe functions
- [Call API](nodes/call_api.md) - HTTP API calls
- [Send Notification](nodes/send_notification.md) - System notifications
- [Create Funnel Trigger Link](nodes/create_funnel_trigger_link.md) - Generate trigger URLs

### 🔗 Integrations (4 nodes)
Third-party service integrations.

- [Create Zoom Link](nodes/create_zoom_meet_link.md) - Zoom meetings
- [Create Google Meet Link](nodes/create_google_meet_link.md) - Google Meet
- [Send FB Conversion Offline](nodes/send_fb_conversion_offline.md) - Facebook offline events
- [Send FB Conversion WhatsApp](nodes/send_fb_conversion_wa.md) - Facebook WhatsApp events

### 🎨 UI Elements (2 nodes)
Visual workflow organization.

- [Text Label](nodes/text_label.md) - Add text labels
- [Section Label](nodes/section_label.md) - Create sections

## Node Categories Summary

| Category | Count | Purpose |
|----------|-------|---------|
| Triggers | 13 | Workflow initiation points |
| ChatNext Assistant | 12 | Interactive assistant features |
| WhatsApp Business | 19 | Business WhatsApp automation |
| Personal WhatsApp | 10 | Personal WhatsApp automation |
| Email | 7 | Email operations |
| Document Operations | 8 | Document management |
| AI & Processing | 5 | AI and text processing |
| Control Flow | 7 | Workflow control |
| Utilities | 9 | Data and system utilities |
| Integrations | 4 | External services |
| UI Elements | 2 | Visual organization |
| **Total** | **85** | Complete workflow toolkit |

## Getting Started

1. **Understand the Basics**: Start with the [Architecture Overview](README.md)
2. **Choose Your Triggers**: Select from [Trigger nodes](triggers.md) to start workflows
3. **Build Your Flow**: Combine [Action nodes](actions.md) for processing
4. **Add Intelligence**: Use AI nodes for smart automation
5. **Test & Deploy**: Use the developer guide for best practices

## Common Workflow Patterns

### Customer Support Workflow
1. WhatsApp/Email Trigger → AI Intent Detection
2. Route based on intent → Collect information
3. Create support ticket → Send confirmation
4. Notify agent → Track resolution

### Lead Generation Workflow
1. Public trigger or form → Collect contact info
2. Validate and enrich data → Score lead
3. Route to CRM → Assign to sales
4. Send welcome email → Schedule follow-up

### Document Processing Workflow
1. Document event trigger → Extract data
2. Validate information → Transform data
3. Update related documents → Generate reports
4. Send notifications → Archive

## Support & Resources

- **Documentation**: This comprehensive guide
- **Examples**: See individual node documentation for use cases
- **Best Practices**: Each node includes best practice sections
- **Technical Notes**: Implementation details in each node doc

## Version Information
- **System**: NextAI Funnel Workflow Builder
- **Nodes**: 85 documented nodes
- **Last Updated**: Current documentation
- **Platform**: Frappe Framework

---

*This documentation covers all aspects of the Funnel workflow system. Each node is fully documented with configuration options, use cases, and best practices.*

---

**Last Updated:** 2025-09-14 11:58:01.382261
