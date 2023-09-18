// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("User Password", {
  refresh: (frm) => {
    if (frappe.user.name !== frm.doc.owner) {
      const button = $("div[data-fieldname='show_password']")?.[0];
      const password = $("input[data-fieldname='domain']")[0];
      const username = $("input[data-fieldname='username']")[0];
      const domain = $("input[data-fieldname='password']")[0];

      button.remove();

      password.disabled = true;
      username.disabled = true;
      domain.disabled = true;
    }
  },
  show_password: (frm) => {
    const button = $("button[data-fieldname='show_password']")[0];
    if (button.innerText === "Show Password") {
      frappe
        .call({
          method: "nextai.passwords_manager_api.get_password",
          type: "GET",
          args: { name: frm.selected_doc.name },
        })
        .then((res) => {
          const password = $("input[data-fieldname='password']")[0];
          password.type = "text";
          button.innerText = "Hide Password";
          frm.set_value("password", res.data.password);
        });
    } else {
      const password = $("input[data-fieldname='password']")[0];
      password.type = "password";

      button.innerText = "Show Password";
    }
  },
});
