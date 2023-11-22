import frappe
import json

def rin(doc, key, replacement):
    return doc[key] if key in doc else replacement

@frappe.whitelist()
def insert_contacts(**kwargs):
      print(kwargs)
      contacts = json.loads(kwargs.get("contacts"))
      for contact in contacts:
          doc = frappe.new_doc('Contact')
          doc.first_name = rin(contact,'firstName', '')
          doc.last_name = rin(contact, 'lastName', '')
          doc.middle_name = rin(contact, 'middleName', '')
          doc.company_name = rin(contact,'company','')
          doc.name = rin(contact, 'name', '')
          doc.display_name = rin(contact, 'name', '')
          doc.department = rin(contact, 'department', '')
          doc.designation = rin(contact, 'jobTitle', '')
          doc.address = rin(rin(contact,'addresses',[]),0,'')
          for email in rin(contact,'emails',[]):
              doc.append("email_ids", {
                  'email_id': rin(email,'email',''),
                  'is_primary': rin(email,'isPrimary',False)
              })
#           for phone in rin(contact,'phoneNumbers', []):
          doc.append('phone_nos',{
              'phone': rin(rin(contact,'phone',{}),'number','').replace(" ","").replace("+",""),
              'is_primary_mobile': rin(rin(contact,'phone',{}), 'isPrimary', True)
          })
          doc.whatsapp_id = rin(rin(contact,'phone',{}),"number",'').replace(" ","").replace("+","")

          doc.insert(ignore_permissions=True)

      return doc
