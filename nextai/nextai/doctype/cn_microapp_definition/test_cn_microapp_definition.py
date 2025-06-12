# Copyright (c) 2025, Hybrowlabs Technologies and Contributors
# See license.txt

# import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase


# On IntegrationTestCase, the doctype test records and all
# link-field test record dependencies are recursively loaded
# Use these module variables to add/remove to/from that list
EXTRA_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]
IGNORE_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]


class UnitTestCNMicroappDefinition(UnitTestCase):
	"""
	Unit tests for CNMicroappDefinition.
	Use this class for testing individual functions and methods.
	"""

	pass


class IntegrationTestCNMicroappDefinition(IntegrationTestCase):
	"""
	Integration tests for CNMicroappDefinition.
	Use this class for testing interactions between multiple components.
	"""

	pass
