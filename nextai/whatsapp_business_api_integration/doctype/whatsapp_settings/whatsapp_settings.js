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
    const webHookUrl = `${window.location.origin}/api/method/nextai.api.webhook.handle`
    frm.whatsapp_webhook_url = webHookUrl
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
  regenerate_token: (frm) => {
    // frm.call("regenerate_webhook_token")
    //   .then((m) => frm.refresh());
    frm.set_value("webhook_verify_token", generateRandomString())
  },
  copy_webhook_link_to_clipboard: (frm) => {
    navigator.clipboard.writeText(frm.whatsapp_webhook_url)
      .then(r => frappe.show_alert('Webhook Url copied to clip board', 2))
      .catch(r => frappe.show_alert('cannot copy to clip board', 5))
  }
});
