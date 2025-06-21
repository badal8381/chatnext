const path = require('path')
const {readFileSync, readdirSync} = require('fs')
const fixturesPath = path.join(__dirname, 'nextai/fixtures')

const knownCustomFields = [
    'User-chatnext_api_key',
    'User-chatnext_api_secret',
    'Web Form-form_builder_ui',
    'Contact-chatbot_disabled',
    'Web Form-section_break_yrhjz',
    'Web Form-custom_form_data',
    'Web Form-custom_form_preview',
    'Web Form-custom_preview',
    'Web Form-section_break_iydem',
    'Web Form-custom_classname',
    'Web Form-custom_css_style',
    'Web Form-custom_iframe_code_snippet',
    'Contact-is_billing_contact',
    'Contact-whatsapp_id',
    'Contact-display_name',
    'Contact-is_whatsapp_registered',
    'Contact-last_whatsapp_message_received',
    'Contact-whatsapp_unread_count',
    'Contact-persona_type',
    'Contact-custom_is_archived_contact',
    'Contact-custom_last_message_interaction',
    'User-chatnext_api_key',
    'User-chatnext_api_secret',
    'Contact-custom_email_unread_count',
    'Contact-custom_last_email_interaction_time',
    'Lead-custom_whatapp__mail',
    'Lead-custom_chat',
    'Lead-custom_whatsapp__mail_chat',
    'ToDo-custom_todo_type',
    'ToDo-custom_subject',
    'ToDo-custom_allocated_name',
    'ToDo-custom_due_datetime',
    'ToDo-custom_parent_todo',
    'ToDo-custom_events',
    'ToDo-custom_event_set',
    'ToDo-custom_interval',
    'ToDo-custom_frequency',
    'ToDo-custom_day_list',
    'ToDo-custom_occurences',
    'ToDo-custom_column_break_k71ek',
    'ToDo-custom_days',
    'ToDo-custom_ends',
    'ToDo-custom_end_date',
    'ToDo-custom_section_break_q8ezt',
    'ToDo-custom_remainders',
    'ToDo-custom_reminders_list',
    'ToDo-custom_reminders'
]

const knownFunnelNodes = [
    'wait_for_nodes_to_complete',
    'chatnext_assistant_multi_actions',
    'send_fb_conversion_offline',
    'send_fb_conversion_wa',
    'frappe_exec_dotted_path',
    'manual_trigger',
    'wait_node',
    'var_filter',
    'split_array',
    'chatgpt_message',
    'chatnext_dynamic_multi_actions',
    'chatgpt_multi_prompt',
    'send_mail',
    'send_bulk_mail',
    'whatsapp_trigger',
    'send_template_whatsapp',
    'document_event_trigger',
    'exec_python',
    'on_whatsapp_reply',
    'send_message_whatsapp',
    'cron_node',
    'chatnext_assistant_document_approval',
    'create_doctype',
    'update_doctype',
    'text_label',
    'section_label',
    'send_image_message_whatsapp',
    'send_video_message_whatsapp',
    'send_audio_message_whatsapp',
    'send_file_message_whatsapp',
    'whatsapp_question_boolean',
    'whatsapp_question_mobile',
    'whatsapp_question_single_choice',
    'text_intent_detection',
    'create_print_file',
    'whatsapp_question_raw',
    'whatsapp_question_email',
    'file_to_ocr',
    'data_to_doc',
    'whatsapp_question_file',
    'whatsapp_question_video',
    'whatsapp_question_image',
    'whatsapp_question_audio',
    'whatsapp_question_ai_qa_agent',
    'on_funnel_trigger',
    'trigger_funnel',
    'set_chatbot_status',
    'email_trigger',
    'on_email_reply',
    'reply_to_mail',
    'on_email_seen',
    'stop_current_workflow',
    'add_comment',
    'assign_user',
    'personal_whatsapp_message_action_trigger',
    'send_notification',
    'chatnext_assistant_form_question',
    'chatnext_assistant_message',
    'chatnext_assistant_trigger',
    'chatnext_assistant_text_question',
    'chatnext_assistant_ui_action',
    'chatnext_assistant_question_single_choice',
    'chatnext_assistant_close_modal',
    'add_tags_to_doc',
    'chatnext_assistant_ai_qa_agent',
    'create_google_meet_link',
    'create_zoom_meet_link',
    'call_api',
    'wait_till_date',
    'on_submit_assistant_trigger',
    'chatnext_assistant_show_file',
    'create_funnel_trigger_link',
    'chatnext_assistant_public_trigger',
    "personal_whatsapp_send_message",
    "personal_whatsapp_create_group",
    "personal_whatsapp_leave_group",
    "personal_whatsapp_remove_members_from_group",
    "personal_whatsapp_add_members_to_group",
    "personal_whatsapp_send_poll",
    "personal_whatsapp_send_media_file",
    "personal_whatsapp_trigger",
    "personal_whatsapp_select_session",
    "personal_whatsapp_text_question",
    "copy_doc_fields",
    "personal_whatsapp_ai_qa_agent"
]

const knownRoles = ['Chatnext AI User', 'Funnel Admin', 'Funnel Manager']

const knownFixtures = {
    custom_field: knownCustomFields,
    funnel_node: knownFunnelNodes,
    role: knownRoles,
}

try {
    const knownFixtureFiles = Object.keys(knownFixtures)
    for (const fixtureFile of knownFixtureFiles) {
        const fixturePath = path.join(fixturesPath, `${fixtureFile}.json`)
        const fixture = JSON.parse(readFileSync(fixturePath, 'utf8'))
        console.log(`Total ${fixtureFile}s: ${fixture.length}`)

        const fields = []
        const repeatedFields = []
        const unknownFields = []
        const missingFields = []
        for (const field of fixture) {
            if (!fields.includes(field.name)) {
                fields.push(field.name)
            } else {
                repeatedFields.push(field.name)
            }
            if (!knownFixtures[fixtureFile].includes(field.name)) {
                unknownFields.push(field.name)
            }
        }

        for (const field of knownFixtures[fixtureFile])
            if (!fields.includes(field)) missingFields.push(field)

        if (repeatedFields.length > 0) {
            throw new Error(`Repeated ${fixtureFile}s: ${repeatedFields.join(', ')}`)
        }

        if (unknownFields.length > 0) {
            throw new Error(`Unknown ${fixtureFile}s: ${unknownFields.join(', ')}`)
        }

        if (missingFields.length > 0) {
            throw new Error(`Missing ${fixtureFile}s: ${missingFields.join(', ')}`)
        }
    }
} catch (e) {
    console.error(e)
    process.exit(1)
}
