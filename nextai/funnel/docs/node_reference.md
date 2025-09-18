# Funnel Node Quick Reference

## Complete Node List

### Triggers (12 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `manual_trigger` | Trigger | User-initiated workflow start |
| `document_event_trigger` | Trigger | Frappe document lifecycle events |
| `cron_node` | Trigger | Scheduled time-based triggers |
| `email_trigger` | Trigger | Incoming email events |
| `whatsapp_trigger` | Trigger | WhatsApp Business API messages |
| `personal_whatsapp_trigger` | Trigger | Personal WhatsApp messages |
| `personal_whatsapp_message_action_trigger` | Trigger | Personal WhatsApp action trigger |
| `chatnext_assistant_trigger` | Trigger | ChatNext assistant interactions |
| `chatnext_assistant_public_trigger` | Trigger | Public ChatNext interactions |
| `on_submit_assistant_trigger` | Trigger | Form submissions via assistant |
| `on_funnel_trigger` | Trigger | Triggered by other funnels |

### Actions - Document Operations (7 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `create_doctype` | Action | Create new Frappe documents |
| `update_doctype` | Action | Update existing documents |
| `copy_doc_fields` | Action | Copy fields between documents |
| `data_to_doc` | Action | Transform data into documents |
| `add_tags_to_doc` | Action | Add tags to documents |
| `add_comment` | Action | Add comments to documents |
| `assign_user` | Action | Assign users to documents |

### Actions - Communication (5 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `send_mail` | Action | Send email messages |
| `send_bulk_mail` | Action | Send bulk emails |
| `reply_to_mail` | Action | Reply to email threads |
| `send_notification` | Action | Send system notifications |
| `set_chatbot_status` | Action | Enable/disable chatbot for contacts |

### Actions - WhatsApp Business (7 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `send_message_whatsapp` | Action | Send text messages |
| `send_template_whatsapp` | Action | Send template messages |
| `send_image_message_whatsapp` | Action | Send images |
| `send_video_message_whatsapp` | Action | Send videos |
| `send_audio_message_whatsapp` | Action | Send audio messages |
| `send_file_message_whatsapp` | Action | Send documents |
| `send_fb_conversion_wa` | Action | Send WhatsApp FB conversions |

### Actions - Personal WhatsApp (7 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `personal_whatsapp_send_message` | Action | Send text via personal account |
| `personal_whatsapp_send_media_file` | Action | Send media files |
| `personal_whatsapp_send_poll` | Action | Create polls |
| `personal_whatsapp_create_group` | Action | Create groups |
| `personal_whatsapp_add_members_to_group` | Action | Add group members |
| `personal_whatsapp_remove_members_from_group` | Action | Remove group members |
| `personal_whatsapp_leave_group` | Action | Leave groups |
| `personal_whatsapp_select_session` | Action | Select WhatsApp session |

### Actions - AI & Processing (3 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `chatgpt_message` | Action | Single ChatGPT prompt |
| `chatgpt_multi_prompt` | Action | Multiple ChatGPT prompts |
| `text_intent_detection` | Action | Detect text intent |

### Actions - Utility (11 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `exec_python` | Action | Execute Python code |
| `frappe_exec_dotted_path` | Action | Execute Frappe functions |
| `call_api` | Action | Make HTTP API calls |
| `file_to_ocr` | Action | OCR text extraction |
| `create_print_file` | Action | Generate print files |
| `split_array` | Action | Split arrays for processing |
| `var_filter` | Action | Filter/transform variables |
| `fetch_approval_matrix` | Action | Get approval hierarchy |
| `send_fb_conversion_offline` | Action | Send offline FB conversions |
| `create_zoom_meet_link` | Action | Create Zoom meetings |
| `create_google_meet_link` | Action | Create Google Meet links |

### Actions - Control Flow (3 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `stop_current_workflow` | Action | Stop workflow execution |
| `trigger_funnel` | Action | Trigger another funnel |
| `create_funnel_trigger_link` | Action | Create trigger links |

### Actions - ChatNext Assistant (5 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `chatnext_assistant_message` | Action | Send assistant messages |
| `chatnext_assistant_show_file` | Action | Display files |
| `chatnext_assistant_ui_action` | Action | Trigger UI actions |
| `chatnext_assistant_close_modal` | Action | Close modals |
| `chatnext_assistant_trigger` | Action/Awaiting | Assistant trigger/wait |

### Actions - Visual/Documentation (2 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `section_label` | Action | Visual section separator |
| `text_label` | Action | Documentation text |

### Awaiting Actions - User Input (7 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `chatnext_assistant_text_question` | Awaiting | Text input question |
| `chatnext_assistant_question_single_choice` | Awaiting | Single choice question |
| `chatnext_assistant_form_question` | Awaiting | Form submission |
| `chatnext_assistant_multi_actions` | Awaiting | Multiple action choices |
| `chatnext_assistant_document_approval` | Awaiting | Document approval |
| `chatnext_assistant_ai_qa_agent` | Awaiting | AI Q&A session |
| `chatnext_dynamic_multi_actions` | Awaiting | Dynamic actions |

### Awaiting Actions - WhatsApp Questions (10 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `whatsapp_question_ai_qa_agent` | Awaiting | AI-powered Q&A |
| `whatsapp_question_boolean` | Awaiting | Yes/No questions |
| `whatsapp_question_email` | Awaiting | Email collection |
| `whatsapp_question_mobile` | Awaiting | Mobile number collection |
| `whatsapp_question_single_choice` | Awaiting | Choice selection |
| `whatsapp_question_image` | Awaiting | Image collection |
| `whatsapp_question_video` | Awaiting | Video collection |
| `whatsapp_question_audio` | Awaiting | Audio collection |
| `whatsapp_question_file` | Awaiting | File collection |
| `whatsapp_question_raw` | Awaiting | Any message type |

### Awaiting Actions - Personal WhatsApp (2 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `personal_whatsapp_text_question` | Awaiting | Text question |
| `personal_whatsapp_ai_qa_agent` | Awaiting | AI Q&A agent |

### Awaiting Actions - Email (2 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `on_email_reply` | Awaiting | Wait for email reply |
| `on_email_seen` | Awaiting | Wait for email read |

### Awaiting Actions - WhatsApp Events (1 node)
| Node Name | Type | Description |
|-----------|------|-------------|
| `on_whatsapp_reply` | Awaiting | Wait for WhatsApp reply |

### Awaiting Actions - Time & Synchronization (3 nodes)
| Node Name | Type | Description |
|-----------|------|-------------|
| `wait_node` | Awaiting | Simple wait/structure node |
| `wait_till_date` | Awaiting | Wait until specific date |
| `wait_for_nodes_to_complete` | Awaiting | Synchronize parallel branches |

## Node Statistics

- **Total Nodes**: 85
- **Triggers**: 11
- **Actions**: 48
- **Awaiting Actions**: 26

## Node Categories Summary

| Category | Count | Purpose |
|----------|-------|---------|
| **Triggers** | 11 | Workflow initiation points |
| **Document Operations** | 7 | CRUD operations on Frappe documents |
| **Communication** | 12 | Email and WhatsApp messaging |
| **AI Integration** | 5 | ChatGPT and intent detection |
| **User Input** | 19 | Collect user responses |
| **Utility** | 11 | Helper functions and integrations |
| **Control Flow** | 6 | Workflow control and synchronization |
| **Personal WhatsApp** | 9 | Personal account automation |
| **ChatNext Assistant** | 12 | Assistant UI and interactions |

## Common Node Patterns

### 1. Question-Answer Pattern
```
Trigger → Send Question (Awaiting) → Process Answer → Next Action
```
Examples: All `*_question` nodes

### 2. Approval Pattern
```
Trigger → Document Approval (Awaiting) → Approved/Rejected branches
```
Example: `chatnext_assistant_document_approval`

### 3. Notification Pattern
```
Trigger → Process → Send Notification → Complete
```
Examples: `send_mail`, `send_message_whatsapp`

### 4. Data Collection Pattern
```
Trigger → Multiple Questions (Awaiting) → Aggregate → Create Document
```
Examples: Form questions + `create_doctype`

### 5. Parallel Processing Pattern
```
Trigger → Split → Parallel Actions → Wait for Completion → Merge
```
Examples: `split_array` + `wait_for_nodes_to_complete`

## Node Connection Rules

### Output Handles

Standard output handles used by nodes:

| Handle Name | Purpose | Used By |
|------------|---------|---------|
| `default` | Standard success output | All nodes |
| `on_error` | Error flow | All nodes (optional) |
| `approved` | Approval granted | Approval nodes |
| `rejected` | Approval denied | Approval nodes |
| `yes` | Positive response | Boolean questions |
| `no` | Negative response | Boolean questions |
| `timeout` | Response timeout | Awaiting actions |
| `retry` | Retry flow | Actions with retry logic |
| `parallel` | Parallel execution | Split nodes |

### Connection Restrictions

1. **Triggers** can only be source nodes (no incoming connections)
2. **Awaiting Actions** pause execution until event occurs
3. **Control Flow** nodes can modify execution path
4. **Actions** execute immediately and continue

## Variable Naming Conventions

Standard variables set by node types:

| Variable | Set By | Description |
|----------|--------|-------------|
| `doc` | Document triggers/actions | Document data |
| `event` | All triggers | Event type |
| `trigger_user_id` | All triggers | User who triggered |
| `error` | Error handlers | Error information |
| `result` | Actions with output | Action result |
| `answer` | Question nodes | User response |
| `approval_decision` | Approval nodes | Approval status |
| `workflow_name` | System | Current workflow |
| `task_name` | System | Current task |

## Performance Characteristics

### Fast Nodes (< 100ms)
- Variable operations (`var_filter`, `split_array`)
- Simple updates (`add_comment`, `add_tags_to_doc`)
- Control flow (`stop_current_workflow`)

### Medium Nodes (100ms - 1s)
- Document operations (`create_doctype`, `update_doctype`)
- Email sending (`send_mail`)
- WhatsApp messages

### Slow Nodes (> 1s)
- AI operations (`chatgpt_message`)
- OCR processing (`file_to_ocr`)
- API calls (`call_api`)
- Bulk operations (`send_bulk_mail`)

### Awaiting Nodes (Variable)
- User input (seconds to hours)
- Email replies (minutes to days)
- Scheduled waits (`wait_till_date`)

## Security Levels

| Level | Nodes | Restrictions |
|-------|-------|--------------|
| **High Risk** | `exec_python`, `frappe_exec_dotted_path` | Requires admin permission |
| **Medium Risk** | `call_api`, Document operations | Requires specific permissions |
| **Low Risk** | Messaging, UI actions | Standard user permissions |
| **Safe** | Labels, wait nodes | No special permissions |

## Version Compatibility

| Node | Minimum Version | Notes |
|------|----------------|-------|
| All core nodes | v1.0.0 | Base functionality |
| ChatNext nodes | v1.2.0 | Requires ChatNext module |
| Personal WhatsApp | v1.3.0 | Requires WhatsApp Web integration |
| AI nodes | v1.4.0 | Requires OpenAI configuration |

## Debugging Tips

1. **Check Node Existence**: Verify node is in `funnel_node.json`
2. **Validate Configuration**: Check FormIO schema matches
3. **Review Permissions**: Ensure user has node permissions
4. **Monitor Task State**: Check `Funnel Task` execution status
5. **Inspect Variables**: Review workflow variables for issues
6. **Check Logs**: Review error logs for detailed traces

---

**Last Updated:** 2025-09-14 11:58:01.382261
