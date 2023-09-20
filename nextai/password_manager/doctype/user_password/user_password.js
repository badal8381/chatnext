// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("User Password", {
  refresh: (frm) => {
    if (frappe.user.name !== frm.doc.owner) {
      const button = $("div[data-fieldname='show_password']")?.[0];
      const password = $("input[data-fieldname='domain']")?.[0];
      const username = $("input[data-fieldname='username']")?.[0];
      const domain = $("input[data-fieldname='password']")?.[0];

      // Remove Show Password button if doc is not shared with the user
      const sharedWith = frm.get_docinfo?.()?.shared;
      if (!sharedWith.map((d) => d.user).includes(frappe.user.name)) {
        button.remove();
      }

      if (password) password.disabled = true;

      if (username) username.disabled = true;

      if (domain) domain.disabled = true;
    }
  },
  show_password: (frm) => {
    const sharedWith = frm.get_docinfo?.()?.shared;

    if (
      sharedWith.map((d) => d.user).includes(frappe.user.name) ||
      frappe.user.name === frm.doc.owner
    ) {
      const button = $("button[data-fieldname='show_password']")[0];
      if (button.innerText === "Show Password") {
        frappe
          .call({
            method: "nextai.passwords_manager_api.get_password",
            type: "GET",
            args: { name: frm.selected_doc.name },
          })
          .then((res) => {
            if (res.success) {
              const password = $("input[data-fieldname='password']")?.[0];
              if (password) {
                password.type = "text";
                button.innerText = "Hide Password";
                frm.set_value("password", res.data.password);
              } else {
                const passwordField = $('[data-fieldname="password"]')?.[0];
                if (passwordField) {
                  const textDiv = $(
                    "div>div.control-input-wrapper>div.control-value",
                    passwordField
                  )?.[0];
                  if (textDiv) {
                    textDiv.innerHTML = res.data.password;
                    button.innerText = "Hide Password";
                  }
                }
              }
            }
          });
      } else {
        const password = $("input[data-fieldname='password']")?.[0];
        if (password) {
          password.type = "password";
        } else {
          const passwordField = $('[data-fieldname="password"]')?.[0];
          if (passwordField) {
            const textDiv = $(
              "div>div.control-input-wrapper>div.control-value",
              passwordField
            )?.[0];
            if (textDiv) {
              textDiv.innerHTML = "*".repeat(textDiv.innerHTML.length);
            }
          }
        }

        button.innerText = "Show Password";
      }
    }
  },
});
