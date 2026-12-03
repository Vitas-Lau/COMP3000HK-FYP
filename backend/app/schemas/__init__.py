"""Schema package: request/response contracts at the HTTP boundary.

Schemas are the only place where user input is validated. They must never
persist or log field values; validation errors returned to the client should
reference the field, not echo the submitted URL or email address.
"""
