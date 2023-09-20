import frappe
import json
from werkzeug.wrappers import Response
from frappe import PermissionError


@frappe.whitelist()
def get_user_passwords(**kwargs):
    kwargs = frappe._dict(kwargs)

    try:
        data_array = frappe.get_all("User Password", fields=['username', 'password', 'domain', "name"])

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
            single_data = frappe.get_doc("User Password", kwargs.name)
            visible_password = single_data.get_password()

            user = frappe.get_user()

            single_data.add_comment(text=f"{user.name} viewed password")
            single_data.save()

            response = Response(json.dumps({'success': True, 'data':
                {'name': single_data.name, 'password': visible_password}
                                            }), status=200, mimetype='application/json')
            return response
        except PermissionError as e:
            print("Permission Error:")
            print(e)
            return Response(json.dumps({'success': False, 'data': None, "msg": "Permission error"}),
                            status=400, mimetype='application/json')
        except Exception as e:
            print("Exception:", e)
            print(e)
            return Response(json.dumps({'success': False, 'data': None, 'msg': e}),
                            status=400, mimetype='application/json')

    else:
        return Response(json.dumps({'success': False, 'data': None, 'msg': 'param \'name\' should not be empty'}),
                        status=400, mimetype='application/json')

    return
