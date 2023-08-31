// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Whatsapp Settings', {
	refresh: function(frm) {


		frm.set_intro(`<p class="text-dark my-0">You need to generate whatsapp settings to set up chatnext whatsapp.
							Please refer to the following page to set up the same:</p>
							<a class="text-primary" href="www.hybrowlabs.com/blog/setting-up-whatsapp-in-erpnext-with-chatnext" > www.hybrowlabs.com/blog/setting-up-whatsapp-in-erpnext-with-chatnext </a>`)
	
	},
	regenerate_token:(frm)=>{
		frm.call("regenerate_webhook_token")
			  .then((m) => frm.refresh());
	}
});
