import frappe
import json
from werkzeug.wrappers import Response


@frappe.whitelist()
def get_user_passwords(**kwargs):
    kwargs = frappe._dict(kwargs)

    try:
        data_array = frappe.get_all("User Passwords", fields=['username', 'password', 'domain', "name"])
        # for data in data_array:
        #     single_data = frappe.get_doc("User Passwords", data.name)

        #     data.password = single_data.get_password()

        response = Response(json.dumps({'success': True, 'data': data_array}), status=200, mimetype='application/json')
        return response
    except Exception as e:
        print("Exception:")
        print(e)

    return


@frappe.whitelist(methods=["GET"])
def get_password(**kwargs):
    kwargs = frappe._dict(kwargs)
    name = kwargs.get('name')
    if name and name.strip():

        try:
            single_data = frappe.get_doc("User Passwords", kwargs.name)

            response = Response(json.dumps({'success': True, 'data':
                {'name': single_data.name, 'password': single_data.get_password()}
                                            }), status=200, mimetype='application/json')
            return response
        except Exception as e:
            print("Exception:")
            print(e)

    else:
        return Response(json.dumps({'success': False, 'data': None, 'msg': 'param \'name\' should not be empty'}),
                        status=400, mimetype='application/json')

    return
