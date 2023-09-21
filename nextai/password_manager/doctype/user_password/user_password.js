// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

const addComment = async (doc) => {
  return new Promise((resolve, rej) => {
    frappe
      .call({
        doc,
        method: "add_comment",
        args: {
          text: `${frappe.user.name} viewed password`,
          comment_type: "Info",
        },
      })
      .then((res) => setTimeout(() => resolve(res), 600))
      .catch(rej);
  });
};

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
        button.disabled = true;
        frappe
          .call({
            method: "nextai.passwords_manager_api.get_password",
            type: "GET",
            args: { name: frm.selected_doc.name },
          })
          .then(async (res) => {
            if (res.success) {
              await addComment(frm.doc)
                .then(() => {
                  setTimeout(async () => {
                    const password = $("input[data-fieldname='password']")?.[0];
                    if (password) {
                      password.type = "text";
                      button.innerText = "Hide Password";
                      password.value = res.data.password;
                    } else {
                      const passwordField = $(
                        '[data-fieldname="password"]'
                      )?.[0];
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
                  }, 500);
                })
                .finally(() => {
                  button.disabled = false;
                });
            } else {
              button.disabled = false;
            }
          })
          .catch(() => {
            button.disabled = false;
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
