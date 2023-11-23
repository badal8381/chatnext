// check if custom field have repeated values
const path = require('path');
const {readFileSync, readdirSync} = require("fs");
const fixturesPath = path.join(__dirname, 'nextai/fixtures');

const knownCustomFields = [
    "Web Form-form_builder_ui",
    "Contact-custom_botpress_disabled",
    "Web Form-section_break_yrhjz",
    "Web Form-custom_form_data",
    "Web Form-custom_form_preview",
    "Web Form-custom_preview",
    "Web Form-section_break_iydem",
    "Web Form-custom_classname",
    "Web Form-custom_css_style",
    "Web Form-custom_iframe_code_snippet",
    "Contact-is_billing_contact",
    "Contact-whatsapp_id",
    "Contact-display_name",
    "Contact-is_whatsapp_registered",
    "Contact-last_whatsapp_message_received",
    "Contact-whatsapp_unread_count",
    "Contact-persona_type",
    "Contact-custom_is_archived_contact",
    "Contact-custom_last_interacted",
    "User-chatnext_api_key",
    "User-chatnext_api_secret",
]

const knownFunnelNodes = [
    "Send Whatsapp",
    "Document Event Trigger",
    "Manual Trigger",
    "Wait",
    "Filter",
    "Send Mail",
    "Example Custom Action",
    "Example Custom Trigger"
]

const knownRoles = [
    "Chatnext AI User",
]

const knownFixtures = {
    'custom_field': knownCustomFields,
    'funnel_node': knownFunnelNodes,
    'role': knownRoles,
}

try {
    const knownFixtureFiles = Object.keys(knownFixtures);
    for (const fixtureFile of knownFixtureFiles) {
        const fixturePath = path.join(fixturesPath, `${fixtureFile}.json`);
        const fixture = JSON.parse(readFileSync(fixturePath, 'utf8'));
        console.log(`Total ${fixtureFile}s: ${fixture.length}`);

        const fields = []
        const repeatedFields = [];
        const unknownFields = []
        const missingFields = []
        for (const field of fixture) {
            if (!fields.includes(field.name)) {
                fields.push(field.name);
            } else {
                repeatedFields.push(field.name);
            }
            if (!knownFixtures[fixtureFile].includes(field.name)) {
                unknownFields.push(field.name)
            }
        }

        for (const field of knownFixtures[fixtureFile])
            if (!fields.includes(field))
                missingFields.push(field)

        if (repeatedFields.length > 0) {
            throw new Error(`Repeated ${fixtureFile}s: ${repeatedFields.join(', ')}`);
        }

        if (unknownFields.length > 0) {
            throw new Error(`Unknown ${fixtureFile}s: ${unknownFields.join(', ')}`);
        }

        if (missingFields.length > 0) {
            throw new Error(`Missing ${fixtureFile}s: ${missingFields.join(', ')}`);
        }
    }

    const fixtureFiles = readdirSync(fixturesPath);
    for (const fixtureFile of fixtureFiles) {
        if (knownFixtureFiles.includes(fixtureFile.replace('.json', ''))) {
            continue;
        }
        throw new Error(`Unknown fixture file: ${fixtureFile}`);
    }
} catch (e) {
    console.error(e);
    process.exit(1);
}
