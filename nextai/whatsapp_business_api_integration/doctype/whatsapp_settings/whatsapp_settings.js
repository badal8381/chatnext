// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

const generateRandomString = (length = 20) => {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_'
    let string = ""
    for (let i = 0; i < length; i++) {
        string += letters[Math.floor(Math.random() * letters.length)]
    }
    return string
}

frappe.ui.form.on('Whatsapp Settings', {
    refresh: function (frm) {
        const webHookUrl = `${window.location.origin}/api/method/nextai.api.webhook.whatsapp.handle`
        frm.whatsapp_webhook_url = webHookUrl
        frm.webhook_verify_token = frm?.selected_doc?.webhook_verify_token
        frm.set_intro(`
      <p class="text-dark my-0">
          You need to generate whatsapp settings to set up chatnext whatsapp. Please refer to the following page to set up the same:
        <a class="text-primary" href="https://www.hybrowlabs.com/blog/setting-up-whatsapp-in-erpnext-with-chatnext" >
            www.hybrowlabs.com/blog/setting-up-whatsapp-in-erpnext-with-chatnext
        </a>
      </p>
      <p class="text-dark my-0">
        Weebkook url required to receive events for whatsapp:
        <u>${webHookUrl}</u>
      </p>
    `)
    },
    regenerate_token_copy_to_clipboard: (frm) => {
        const verifyToken = generateRandomString()
        frm.set_value("webhook_verify_token", verifyToken)
        navigator.clipboard.writeText(verifyToken)
            .then(r => frappe.show_alert({
                message: 'Verify Token copied to clip board',
                indicator: "green"
            }, 2))
            .catch(r => frappe.show_alert({
                message: 'cannot copy to clip board',
                indicator: "red"
            }, 5))
    },
    copy_token_to_clipboard: (frm) => {
        navigator.clipboard.writeText(frm.selected_doc.webhook_verify_token)
            .then(r => frappe.show_alert({
                message: 'Verify Token copied to clip board',
                indicator: "green"
            }, 2))
            .catch(r => frappe.show_alert({
                message: 'cannot copy to clip board',
                indicator: "red"
            }, 5))
    },
    copy_webhook_link_to_clipboard: (frm) => {
        navigator.clipboard.writeText(frm.whatsapp_webhook_url)
            .then(r => frappe.show_alert({
                message: 'Webhook Url copied to clip board',
                indicator: "green"
            }, 2))
            .catch(r => frappe.show_alert({
                message: 'cannot copy to clip board',
                indicator: "red"
            }, 5))
    }
});
