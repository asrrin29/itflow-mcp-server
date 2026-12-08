"""Declarative specs for every ITFlow v1 API module.

The specs drive automatic generation of MCP tools: one tool per
``{module}_{function}`` pair. Field lists follow the module reference at
https://docs.itflow.org/api (ITFlow 26.12.4), and were checked against a live
26.12 install. All 197 endpoints answer, and 99 of the 105 ``read`` lookups were
confirmed to filter. ITFlow ignores a parameter it does not know, and answers a
known one with either no match or a rejected value, so either answer proves the
name. Six lookups proved nothing there: the ``archived`` filters on
``kb_articles``, ``taxes`` and ``technicians``, the ``published`` filter on
``kb_articles``, and ``type`` and ``include_archived`` on ``ticket_replies``.
They are kept as the docs describe them. No write was exercised, so no write
field name is confirmed this way.

Conventions
-----------
- ``f(name, kind, description, required=False, default=None)`` builds a field.
- ``kind`` is one of ``"int"``, ``"str"``, ``"float"``, ``"bool"``. ITFlow takes
  yes/no fields as 1 or 0, so those are declared ``int``.
- ``required`` marks fields the docs say must be present.
- ``read()`` appends ``limit``/``offset``, so no spec lists them twice.
- An update takes any of the fields its create takes, so the create tuple is
  reused instead of copied.
- ``notes`` carries what the agent must know before calling: the role area the
  key needs, a precondition such as "archive it first", or the filter a read
  endpoint insists on. ``tests/test_e2e.py`` asserts the filter notes are there,
  so a note cannot go missing while the endpoint still demands a filter.
- ``endpoint`` names the endpoint file when it is not ``{name}.php``. Only
  ``technicians/time.php`` needs it.

Not exposed, and why: contracts, calendar and trips, tags, categories, and roles
were not checked against the docs when this file was written, so their fields
would be guesses. ``files/download.php`` answers with the file itself rather than
JSON. ``asset_specs`` (an asset's per-type details) is an object, and this
server passes scalars only.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Field:
    name: str
    kind: str  # "int" | "str" | "float" | "bool"
    description: str
    required: bool = False
    default: Any = None


@dataclass(frozen=True)
class FunctionSpec:
    name: str
    description: str
    fields: tuple[Field, ...] = ()
    notes: str = ""
    method: str = "POST"  # ITFlow reads with GET and writes with POST
    path: str = ""  # endpoint file when it is not "{name}.php", e.g. "time.php"


@dataclass(frozen=True)
class ModuleSpec:
    name: str  # URL path segment, e.g. "assets"
    purpose: str
    functions: tuple[FunctionSpec, ...]


def f(name: str, kind: str, description: str, required: bool = False, default: Any = None) -> Field:
    return Field(name=name, kind=kind, description=description, required=required, default=default)


def fn(name: str, description: str, fields: tuple[Field, ...] = (), notes: str = "", method: str = "POST", path: str = "") -> FunctionSpec:
    return FunctionSpec(name, description, fields=fields, notes=notes, method=method, path=path)


PAGE: tuple[Field, ...] = (
    f("limit", "int", "Max records to return (default 50).", default=50),
    f("offset", "int", "Number of records to skip for pagination.", default=0),
)


def read(lookups: tuple[Field, ...], notes: str = "") -> FunctionSpec:
    """A read endpoint: lists records, or fetches one by id or lookup."""
    return FunctionSpec(
        "read",
        "List or fetch records. Returns up to `limit` rows (default 50); paginate with `offset`.",
        fields=lookups + PAGE,
        notes=notes,
        method="GET",
    )


CLIENT_ID = f(
    "client_id",
    "int",
    "Client the record belongs to. A key acts as its agent, so a write must name a client that agent can see. Use 0 for records that belong to no client, such as your own vendors or internal projects.",
)


def pair(id_name: str, what: str) -> tuple[Field, ...]:
    """The id plus client pair that archive/unarchive/delete/resolve take."""
    if id_name == "client_id":
        # The client's own id is also the record's id, so one field covers both.
        return (f("client_id", "int", "ID of the client.", required=True),)
    return (f(id_name, "int", f"ID of the {what}.", required=True), CLIENT_ID)


# --------------------------------------------------------------------- fields

ASSET_FIELDS: tuple[Field, ...] = (
    f("asset_name", "str", "Asset name or hostname.", required=True),
    f("asset_type", "str", "Laptop, Desktop, Server, NAS, Virtual Machine, Firewall/Router, Switch, Access Point, Modem/ONT, UPS, PDU, Printer, Phone, Mobile Phone, Tablet, Display, Camera, NVR/DVR, or Other."),
    f("asset_description", "str", "Description."),
    f("asset_make", "str", "Manufacturer."),
    f("asset_model", "str", "Model."),
    f("asset_serial", "str", "Serial number."),
    f("asset_os", "str", "Operating system."),
    f("asset_status", "str", "One of your asset statuses, such as Deployed."),
    f("asset_purchase_reference", "str", "Purchase reference."),
    f("asset_purchase_date", "str", "Purchase date, YYYY-MM-DD."),
    f("asset_warranty_expire", "str", "Warranty expiry, YYYY-MM-DD."),
    f("asset_install_date", "str", "Install date, YYYY-MM-DD."),
    f("asset_physical_location", "str", "Where it sits, as free text."),
    f("asset_notes", "str", "Notes."),
    f("asset_favorite", "int", "1 to favourite it."),
    f("asset_vendor_id", "int", "Vendor ID."),
    f("asset_location_id", "int", "One of the client's locations."),
    f("asset_contact_id", "int", "One of the client's contacts."),
    f("asset_uri", "str", "Link to it, such as its management page."),
    f("asset_uri_2", "str", "Second link."),
    f("asset_ip", "str", "Primary interface IP address."),
    f("asset_mac", "str", "Primary interface MAC address."),
    f("asset_network_id", "int", "Network for the primary interface."),
)

CREDENTIAL_FIELDS: tuple[Field, ...] = (
    f("credential_name", "str", "Name for the credential.", required=True),
    f("credential_password", "str", "The password.", required=True),
    f("credential_username", "str", "Username."),
    f("credential_uri", "str", "Where it signs in."),
    f("credential_uri_2", "str", "Second address."),
    f("credential_otp_secret", "str", "Two-step sign-in key, or its otpauth:// link."),
    f("credential_description", "str", "Description."),
    f("credential_note", "str", "Note."),
    f("credential_favorite", "int", "1 to favourite it."),
    f("credential_contact_id", "int", "The contact it belongs to."),
    f("credential_asset_id", "int", "The asset it belongs to."),
)

DOCUMENT_FIELDS: tuple[Field, ...] = (
    f("document_name", "str", "Document title.", required=True),
    f("document_content", "str", "The document as HTML. Images as data: URLs are saved as files."),
    f("document_markdown", "str", "The document in Markdown, instead of document_content."),
    f("document_description", "str", "One line on what it is."),
    f("document_folder_id", "int", "The client's folder to put it in."),
)

LICENSE_FIELDS: tuple[Field, ...] = (
    f("software_name", "str", "License name.", required=True),
    f("software_description", "str", "Description."),
    f("software_version", "str", "Version."),
    f("software_type", "str", "What it is, such as Software as a Service (SaaS)."),
    f("software_license_type", "str", "Subscription, Perpetual, ..."),
    f("software_key", "str", "Main license key."),
    f("software_seats", "int", "How many it cover. Leave out for no limit."),
    f("software_purchase_reference", "str", "Purchase reference."),
    f("software_purchase", "str", "Purchase date, YYYY-MM-DD."),
    f("software_expire", "str", "Renewal date, YYYY-MM-DD."),
    f("software_notes", "str", "Notes."),
    f("software_favorite", "int", "1 to favourite it."),
    f("software_vendor_id", "int", "One of the client's vendors."),
)

PRODUCT_FIELDS: tuple[Field, ...] = (
    f("product_name", "str", "Product or service name.", required=True),
    f("product_type", "str", "service (default) or product."),
    f("product_description", "str", "Description shown on invoice lines."),
    f("product_notes", "str", "Internal notes."),
    f("product_code", "str", "SKU."),
    f("product_vendor_part", "str", "The vendor's part number."),
    f("product_location", "str", "Where it is kept."),
    f("product_price", "float", "Price."),
    f("product_cost", "float", "What it costs you."),
    f("product_frequency", "str", "How it is billed: empty for once, or month, quarter, year."),
    f("product_seat_source", "str", "On a recurring invoice, count quantity from contacts, assets, or managed devices."),
    f("product_track_stock", "int", "1 to keep count of stock."),
    f("product_reorder_level", "int", "Reorder point."),
    f("product_reorder_qty", "int", "Reorder quantity."),
    f("product_asset_type", "str", "Asset type this product represents."),
    f("product_make", "str", "Manufacturer."),
    f("product_model", "str", "Model."),
    f("product_warranty_months", "int", "Warranty in months."),
    f("product_tax_id", "int", "Tax rate to use on lines."),
    f("product_category_id", "int", "Income category."),
    f("product_vendor_id", "int", "Vendor."),
    f("product_never_discounted", "int", "1 to exclude it from discounts."),
)

INVOICE_LINE = (
    "An invoice line: a product_id (its name, description and price come from it unless you send your own), or a name and price. Optional qty (1 if left out), description, and tax_id (a tax's id, 0 for none, or 'default' for the client's usual rate)."
)

LOCATION_FIELDS: tuple[Field, ...] = (
    f("location_name", "str", "Location name.", required=True),
    f("location_description", "str", "Description."),
    f("location_country", "str", "Country."),
    f("location_address", "str", "Street address."),
    f("location_city", "str", "City."),
    f("location_state", "str", "State or province."),
    f("location_zip", "str", "Postal code."),
    f("location_phone", "str", "Phone number."),
    f("location_phone_extension", "str", "Phone extension."),
    f("location_fax", "str", "Fax number."),
    f("location_hours", "str", "Opening hours, such as 'Mon-Fri 8-5'."),
    f("location_primary", "int", "1 to make it the client's primary location."),
    f("location_notes", "str", "Notes."),
)

NETWORK_FIELDS: tuple[Field, ...] = (
    f("network_name", "str", "Network name.", required=True),
    f("network", "str", "The network and its size, such as 192.168.30.0/24.", required=True),
    f("network_vlan", "str", "VLAN number."),
    f("network_gateway", "str", "Gateway address."),
    f("network_primary_dns", "str", "Primary DNS."),
    f("network_secondary_dns", "str", "Secondary DNS."),
    f("network_dhcp_range", "str", "DHCP range, such as 192.168.30.100-192.168.30.200."),
    f("network_location_id", "int", "One of the client's locations."),
    f("network_description", "str", "Description."),
    f("network_notes", "str", "Notes."),
)

CONTACT_FIELDS: tuple[Field, ...] = (
    f("contact_name", "str", "Contact name.", required=True),
    f("contact_email", "str", "Email, unique within the client.", required=True),
    f("contact_email_alt", "str", "Alternate email: mail from it counts as theirs. Send empty to remove it."),
    f("contact_title", "str", "Job title."),
    f("contact_department", "str", "Department."),
    f("contact_phone", "str", "Phone; digits are kept, anything else removed."),
    f("contact_extension", "str", "Phone extension."),
    f("contact_mobile", "str", "Mobile; digits are kept."),
    f("contact_primary", "int", "1 to make them the client's primary contact."),
    f("contact_important", "int", "1 to mark important."),
    f("contact_billing", "int", "1 for a billing contact."),
    f("contact_technical", "int", "1 for a technical contact."),
    f("contact_location_id", "int", "One of the client's locations."),
    f("contact_notes", "str", "Notes."),
)

VENDOR_FIELDS: tuple[Field, ...] = (
    f("vendor_name", "str", "Vendor name.", required=True),
    f("vendor_description", "str", "Description."),
    f("vendor_contact_name", "str", "Your contact there."),
    f("vendor_contact_phone", "str", "Their contact's phone."),
    f("vendor_contact_email", "str", "Their contact's email."),
    f("vendor_phone", "str", "Main phone."),
    f("vendor_extension", "str", "Phone extension."),
    f("vendor_email", "str", "Main email."),
    f("vendor_website", "str", "Website."),
    f("vendor_status_page", "str", "Status page URL."),
    f("vendor_portal", "str", "Support portal URL."),
    f("vendor_hours", "str", "Support hours."),
    f("vendor_sla", "str", "Support response times."),
    f("vendor_code", "str", "PIN or code they ask for."),
    f("vendor_account_number", "str", "Your account number with them."),
    f("vendor_notes", "str", "Notes."),
)

CLIENT_FIELDS: tuple[Field, ...] = (
    f("client_name", "str", "Client name.", required=True),
    f("client_type", "str", "Such as Healthcare."),
    f("client_website", "str", "Website."),
    f("client_referral", "str", "How they found you."),
    f("client_rate", "float", "Their hourly rate. A client's terms live on its contract, so an update leaves this alone."),
    f("client_currency_code", "str", "Such as USD. Set it: a client with no currency has none."),
    f("client_net_terms", "int", "Days they have to pay. A client's terms live on its contract."),
    f("client_tax_id_number", "str", "Their tax ID."),
    f("client_abbreviation", "str", "Up to 6 characters."),
    f("client_lead", "int", "1 for a lead, 0 for a client."),
    f("client_notes", "str", "Notes."),
    f("client_default_tax_id", "int", "Tax rate for their invoices, or 0 for your default."),
    f("client_tax_exempt", "int", "1 if they are tax exempt."),
    f("client_tax_exempt_number", "str", "Exemption certificate number."),
    f("client_tax_exempt_expires", "str", "Exemption expiry, YYYY-MM-DD."),
)

TICKET_FIELDS: tuple[Field, ...] = (
    f("ticket_subject", "str", "Ticket subject.", required=True),
    f("ticket_details", "str", "Description. HTML is kept."),
    f("ticket_priority", "str", "Low, Medium, High, or Urgent. Anything else is Medium."),
    f("ticket_contact_id", "int", "One of the client's contacts. Left out, the primary contact."),
    f("ticket_asset_id", "int", "One of the client's assets."),
    f("ticket_vendor_id", "int", "A vendor it is with."),
    f("ticket_vendor_ticket_number", "str", "The vendor's reference for it."),
    f("ticket_assigned_to", "int", "An active agent's technician_id. An assigned ticket starts Open."),
    f("ticket_billable", "int", "1 if time on it is billable."),
    f("ticket_location_id", "int", "One of the client's locations."),
    f("ticket_project_id", "int", "The project it is part of. 0 takes it off its project."),
    f("ticket_project_phase_id", "int", "The project's phase it is in."),
    f("ticket_invoice_id", "int", "One of the client's invoices it waits on."),
    f("ticket_notify", "int", "1 to tell people about it as when it is raised in ITFlow."),
)

EXPENSE_FIELDS: tuple[Field, ...] = (
    f("expense_date", "str", "The day it was paid, YYYY-MM-DD.", required=True),
    f("expense_amount", "float", "Amount.", required=True),
    f("expense_vendor_id", "int", "One of your vendors.", required=True),
    f("expense_category_id", "int", "An expense category.", required=True),
    f("expense_account_id", "int", "The account it was paid from, or personal with expense_paid_by."),
    f("expense_description", "str", "What it was for."),
    f("expense_reference", "str", "Reference."),
    f("expense_payment_method", "str", "One of your payment methods."),
    f("expense_tax_id", "int", "A tax rate included in it."),
    f("expense_tax_amount", "float", "The tax amount."),
    f("expense_billable", "int", "1 to bill it on to the client."),
    f("expense_markup", "int", "Markup percent when billed on."),
    f("expense_paid_by", "int", "With account personal, the agent who paid it."),
    f("expense_refund_of_id", "int", "Records money back on that expense."),
)

MODULES: tuple[ModuleSpec, ...] = (
    # ---------------------------------------------------------------- clients
    ModuleSpec(
        name="clients",
        purpose="Customer/company management. Delete is not implemented - use archive.",
        functions=(
            read(
                (
                    f("client_id", "int", "Get one client by ID."),
                    f("client_name", "str", "Clients with exactly this name."),
                ),
                notes="The list includes archived clients; check client_archived_at.",
            ),
            fn("create", "Create a new client. It has no locations or contacts yet; add those with the locations and contacts modules. Requires an agent allowed to create clients.", fields=(CLIENT_ID,) + CLIENT_FIELDS, notes="Needs the Clients area of the key's role."),
            fn("update", "Update a client. Only provided fields are changed. client_rate and client_net_terms belong to the client's contract and are left alone.", fields=(f("client_id", "int", "ID of the client to update.", required=True),) + CLIENT_FIELDS),
            fn("archive", "Archive a client. This also stops their recurring invoices.", fields=pair("client_id", "client")),
            fn("unarchive", "Bring an archived client back.", fields=pair("client_id", "client")),
            fn("delete", "Delete a client and everything that was only theirs. Cannot be undone.", fields=pair("client_id", "client"), notes="Needs Full on Clients, and the client must be archived first. A client whose money cleared on a reconciled statement cannot be deleted."),
        ),
    ),
    ModuleSpec(
        name="contacts",
        purpose="Individual contact management within client organizations.",
        functions=(
            read(
                (
                    f("contact_id", "int", "Get one contact by ID."),
                    f("contact_email", "str", "Contacts with exactly this email, as their email or alternate email."),
                    f("contact_phone_or_mobile", "str", "First contact with this number. Send digits only, such as 4125550101."),
                    CLIENT_ID,
                ),
                notes="The list includes archived contacts; check contact_archived_at.",
            ),
            fn("create", "Add a contact to a client.", fields=(CLIENT_ID,) + CONTACT_FIELDS, notes="Needs the Clients area of the key's role."),
            fn("update", "Update a contact. Only provided fields are changed.", fields=(f("contact_id", "int", "ID of the contact.", required=True), CLIENT_ID) + CONTACT_FIELDS),
            fn("archive", "Archive a contact. This also archives their client portal sign-in.", fields=pair("contact_id", "contact")),
            fn("unarchive", "Bring an archived contact back.", fields=pair("contact_id", "contact")),
            fn("delete", "Delete an archived contact for good.", fields=pair("contact_id", "contact"), notes="Needs Full on Clients, and the contact must be archived first."),
        ),
    ),
    ModuleSpec(
        name="contact_notes",
        purpose="The notes on a contact's page - a call, an email, a meeting.",
        functions=(
            read(
                (
                    f("contact_note_id", "int", "Get one note by ID."),
                    f("contact_id", "int", "This contact's notes, newest first."),
                    CLIENT_ID,
                ),
                notes="Archived notes are listed too. This endpoint needs contact_id or contact_note_id.",
            ),
            fn(
                "create",
                "Add a note to a contact, written by the key's agent.",
                fields=(
                    f("contact_id", "int", "The contact the note is for.", required=True),
                    f("contact_note", "str", "What was said or done.", required=True),
                    f("contact_note_type", "str", "One of your contact note types, such as Call."),
                    CLIENT_ID,
                ),
            ),
            fn("archive", "Archive a note.", fields=(f("contact_note_id", "int", "ID of the note.", required=True), CLIENT_ID)),
            fn("unarchive", "Bring an archived note back.", fields=(f("contact_note_id", "int", "ID of the note.", required=True), CLIENT_ID)),
            fn("delete", "Delete an archived note.", fields=(f("contact_note_id", "int", "ID of the note.", required=True), CLIENT_ID), notes="Needs Full on Clients, and the note must be archived first."),
        ),
    ),
    ModuleSpec(
        name="portal_invites",
        purpose="Invite someone to a client's portal, and see invites that are waiting.",
        functions=(
            read(
                (CLIENT_ID,),
                notes="Lists the client's invites nobody has accepted yet, newest first. This endpoint needs client_id.",
            ),
            fn(
                "create",
                "Invite someone to a client's portal. They choose their own password from the link, and become a contact with portal access.",
                fields=(
                    CLIENT_ID,
                    f("email", "str", "Who to invite.", required=True),
                    f("name", "str", "Their name, filled in for them."),
                    f("billing", "int", "1 to add them as a billing contact."),
                    f("technical", "int", "1 to add them as a technical contact."),
                ),
                notes="Needs mail set up. The answer's invite is invited, resent, or skipped with why.",
            ),
            fn("cancel", "Cancel a waiting invite. Its link stops working.", fields=(f("invite_id", "int", "ID of the invite.", required=True), CLIENT_ID)),
        ),
    ),

    # ------------------------------------------------------------ service desk
    ModuleSpec(
        name="tickets",
        purpose="Help desk and issue tracking.",
        functions=(
            read(
                (
                    f("ticket_id", "int", "Get one ticket, with its status name and colour."),
                    CLIENT_ID,
                ),
                notes="The list has every ticket, new through closed. ticket_status is a number: 1 New, 2 Open, 3 On Hold, 4 Resolved, 5 Closed, then any you added."
            ),
            fn(
                "create",
                "Raise a ticket. Its source is API, and no email goes out unless ticket_notify is set.",
                fields=(CLIENT_ID,) + TICKET_FIELDS,
                notes="Needs the Support area of the key's role. Leave client_id out, or send 0, for an internal ticket.",
            ),
            fn(
                "update",
                "Change a ticket. Only provided fields are changed, and a closed ticket cannot be changed. To change status, add a reply with ticket_status, or resolve or close it.",
                fields=(f("ticket_id", "int", "ID of the ticket.", required=True), CLIENT_ID) + TICKET_FIELDS,
            ),
            fn("resolve", "Resolve a ticket. Sets status to Resolved and records whether the resolution SLA was met.", fields=pair("ticket_id", "ticket")),
            fn("close", "Resolve then close a ticket, as the key's agent. A closed ticket cannot be changed any more.", fields=pair("ticket_id", "ticket")),
            fn("reopen", "Put a resolved ticket back to Open, and run its resolution SLA again. A closed ticket cannot be reopened.", fields=pair("ticket_id", "ticket")),
            fn("delete", "Delete a ticket, with its replies, tasks, attachments and history.", fields=pair("ticket_id", "ticket"), notes="Needs Full on Support. A closed ticket, or one whose time is on a timesheet waiting for approval, is kept and the call is refused."),
        ),
    ),
    ModuleSpec(
        name="ticket_replies",
        purpose="Replies and internal notes on a ticket, including the time worked on them.",
        functions=(
            read(
                (
                    f("ticket_reply_id", "int", "Get one reply by ID."),
                    f("ticket_id", "int", "This ticket's replies, oldest first."),
                    f("type", "str", "Internal (notes), Public (replies to the client), or Client (the client's own replies)."),
                    f("include_archived", "int", "1 to include archived replies."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "create",
                "Add a reply or note to a ticket, from the key's agent. This is how time gets logged.",
                fields=(
                    f("ticket_id", "int", "The ticket.", required=True),
                    f("ticket_reply", "str", "What it says. HTML is kept.", required=True),
                    f("ticket_reply_type", "str", "Internal, a note only your team sees (the default), or Public, which emails the contact and counts as the first response."),
                    f("ticket_reply_time_worked", "str", "Time to log, as HH:MM:SS."),
                    f("ticket_status", "int", "Also set the ticket's status by number. 4 resolves it once its tasks are done."),
                    CLIENT_ID,
                ),
                notes="A closed ticket takes no replies.",
            ),
            fn(
                "update",
                "Edit a reply or note. A client's own reply cannot be edited, and making a reply Public does not email it.",
                fields=(
                    f("ticket_reply_id", "int", "ID of the reply.", required=True),
                    f("ticket_reply", "str", "New text."),
                    f("ticket_reply_type", "str", "Internal or Public."),
                    f("ticket_reply_time_worked", "str", "New time worked, HH:MM:SS."),
                    CLIENT_ID,
                ),
            ),
            fn("archive", "Take a reply off the ticket. Its time worked stops counting.", fields=(f("ticket_reply_id", "int", "ID of the reply.", required=True), CLIENT_ID)),
        ),
    ),
    ModuleSpec(
        name="ticket_ccs",
        purpose="People copied in on every email about a ticket, whose replies count as the client's.",
        functions=(
            read(
                (
                    f("ticket_cc_id", "int", "Get one CC by ID."),
                    f("ticket_id", "int", "This ticket's CCs, as they were added."),
                    CLIENT_ID,
                ),
                notes="This endpoint needs ticket_id or ticket_cc_id.",
            ),
            fn(
                "create",
                "Add CCs to a ticket.",
                fields=(
                    f("ticket_id", "int", "The ticket.", required=True),
                    f("ticket_cc_email", "str", "An email address, or several as a comma-separated string.", required=True),
                    f("ticket_cc_notify", "int", "1 to email each new CC a link to the ticket now."),
                    CLIENT_ID,
                ),
                notes="Addresses already on the ticket and your own support addresses are left off. A closed ticket's CCs cannot be changed.",
            ),
            fn(
                "delete",
                "Take a CC off a ticket, by its id or by address.",
                fields=(
                    f("ticket_cc_id", "int", "ID of the CC."),
                    f("ticket_id", "int", "The ticket, with ticket_cc_email."),
                    f("ticket_cc_email", "str", "The address to remove."),
                    CLIENT_ID,
                ),
                notes="ITFlow needs Modify on Support for this, not Full.",
            ),
        ),
    ),
    ModuleSpec(
        name="tasks",
        purpose="The task checklist on a ticket.",
        functions=(
            read(
                (
                    f("task_id", "int", "Get one task by ID."),
                    f("ticket_id", "int", "This ticket's tasks, in their order."),
                    CLIENT_ID,
                ),
                notes="Each task carries its approvals. task_completion_estimate is in minutes. This endpoint needs ticket_id or task_id.",
            ),
            fn(
                "create",
                "Add a task to a ticket, at the end of the list.",
                fields=(
                    f("ticket_id", "int", "The ticket.", required=True),
                    f("task_name", "str", "What has to be done, up to 255 characters.", required=True),
                    f("task_completion_estimate", "int", "Estimated minutes."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change a task. Only provided fields are changed.",
                fields=(
                    f("task_id", "int", "ID of the task.", required=True),
                    f("task_name", "str", "New text."),
                    f("task_order", "int", "New position."),
                    f("task_completion_estimate", "int", "New estimate in minutes."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "complete",
                "Mark a task done, or not done again. The ticket gets an internal note saying so.",
                fields=(
                    f("task_id", "int", "ID of the task.", required=True),
                    f("completed", "int", "1 marks it done (the default), 0 not done."),
                    CLIENT_ID,
                ),
                notes="A task waiting on an approval, or whose approval was declined, cannot be marked done.",
            ),
            fn("delete", "Delete a task, with its approvals.", fields=pair("task_id", "task"), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="task_approvals",
        purpose="Asking for a task to be approved, by a client or by your team.",
        functions=(
            fn(
                "create",
                "Ask for a task to be approved. They are emailed a link to approve or decline it.",
                fields=(
                    f("task_id", "int", "The task.", required=True),
                    f("approval_scope", "str", "client or internal (your team).", required=True),
                    f("approval_type", "str", "From the client: any (the contact, default), technical, or billing. From your team: any, or specific."),
                    f("approval_required_user_id", "int", "With specific, the agent who has to approve it."),
                    CLIENT_ID,
                ),
            ),
            fn("approve", "Approve a pending approval, as the key's agent.", fields=(f("approval_id", "int", "ID of the approval.", required=True), CLIENT_ID)),
            fn("delete", "Take an approval off a task, whatever its status.", fields=(f("approval_id", "int", "ID of the approval.", required=True), CLIENT_ID), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="recurring_tickets",
        purpose="Scheduled tickets that raise themselves.",
        functions=(
            read(
                (
                    f("recurring_ticket_id", "int", "Get one, with its tasks, other assets and fill-ins."),
                    CLIENT_ID,
                ),
                notes="Paused ones are listed too, with recurring_ticket_paused_at set.",
            ),
            fn(
                "create",
                "Make a recurring ticket.",
                fields=(
                    CLIENT_ID,
                    f("subject", "str", "Subject. [Month], [Quarter] and the like are filled in each time.", required=True),
                    f("frequency", "str", "Three Days, Weekly, Biweekly, Monthly, Quarterly, Biannually, or Annually.", required=True),
                    f("start_date", "str", "Its first run, YYYY-MM-DD. Today if left out."),
                    f("repeat_on", "str", "Monthly to yearly ones: the weekday it repeats on, such as 3WE or -1FR."),
                    f("details", "str", "Description."),
                    f("priority", "str", "Low, Medium (default), High, or Urgent."),
                    f("billable", "int", "1 if the time on its tickets is billable. Needs Modify on Sales."),
                    f("assigned_to", "int", "The agent its tickets go to."),
                    f("contact_id", "int", "The client's contact it is for."),
                    f("asset_id", "int", "The client's asset it is for."),
                    f("ticket_template_id", "int", "A ticket template to raise its tickets from."),
                    f("category_id", "int", "A ticket category."),
                ),
                notes="tasks and fill_ins on this endpoint are lists and objects, which this server does not pass, so a recurring ticket from here carries no template tasks.",
            ),
            fn(
                "update",
                "Change a recurring ticket. Only provided fields are changed.",
                fields=(
                    f("recurring_ticket_id", "int", "ID of the recurring ticket.", required=True),
                    f("next_date", "str", "Its next run, YYYY-MM-DD. The schedule keeps to that day from then."),
                    f("subject", "str", "New subject."),
                    f("frequency", "str", "New frequency."),
                    f("details", "str", "New description."),
                    f("priority", "str", "New priority."),
                    f("assigned_to", "int", "New agent."),
                ),
            ),
            fn("raise", "Raise its ticket now, as Raise Now does. Its next run moves on.", fields=pair("recurring_ticket_id", "recurring ticket")),
            fn(
                "status",
                "Pause or resume a recurring ticket. Runs it missed while paused are not raised.",
                fields=(
                    f("recurring_ticket_id", "int", "ID of the recurring ticket.", required=True),
                    f("status", "int", "0 pauses it, 1 resumes it.", required=True),
                    CLIENT_ID,
                ),
            ),
            fn("delete", "Delete a recurring ticket. The tickets it raised stay.", fields=pair("recurring_ticket_id", "recurring ticket"), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="technicians",
        purpose="Your agents, and the time they logged.",
        functions=(
            read(
                (
                    f("technician_id", "int", "Get one agent by ID."),
                    f("archived", "int", "1 to include archived agents."),
                ),
                notes="Passwords and sign-in details are never included. Use technician_id for ticket_assigned_to.",
            ),
            fn(
                "time",
                "Time worked, by ticket and technician, for a month or a year.",
                fields=(
                    f("year", "int", "The year. This year if left out."),
                    f("month", "int", "1 to 12. Every month of the year if left out."),
                    f("technician_id", "int", "Just this agent's time."),
                    CLIENT_ID,
                ),
                notes="Each row is one technician's total on one ticket. Tickets that are not for a client are left out.",
                method="GET",
                path="time.php",
            ),
        ),
    ),
    ModuleSpec(
        name="kb_articles",
        purpose="Knowledge Base articles, written once for every client.",
        functions=(
            read(
                (
                    f("kb_article_id", "int", "Get one article, with its earlier versions."),
                    f("q", "str", "Articles with these words in the title, summary, or text."),
                    f("category_id", "int", "Articles in this Knowledge Base category."),
                    f("visibility", "str", "agents, clients, or public."),
                    f("published", "int", "1 for published only, 0 for drafts only."),
                    CLIENT_ID,
                    f("archived", "int", "1 to include archived articles."),
                ),
                notes="Articles belong to no client, so these endpoints take no client_id and an agent limited to some clients can still write them. Needs the Knowledge Base switched on.",
            ),
            fn(
                "create",
                "Write a Knowledge Base article.",
                fields=(
                    f("kb_article_title", "str", "Title, up to 200 characters.", required=True),
                    f("kb_article_markdown", "str", "The article in Markdown."),
                    f("kb_article_content", "str", "The article as HTML, instead of Markdown."),
                    f("kb_article_summary", "str", "One line on what it helps with."),
                    f("kb_article_category_id", "int", "A Knowledge Base category."),
                    f("kb_article_review_months", "int", "How often it is reviewed: 0 never, 3, 6, 12, or 24. 12 if left out."),
                    f("kb_article_published", "int", "1 to publish it. A draft if left out."),
                    f("kb_article_visibility", "str", "agents (default), clients, or public."),
                    f("kb_article_all_clients", "int", "1 for every client, with clients visibility."),
                    f("kb_article_client_ids", "int", "With clients visibility: share with this one client."),
                ),
                notes="Shared with clients, it needs kb_article_all_clients. tags and kb_article_client_tag_ids are lists and are not passed by this server.",
            ),
            fn(
                "update",
                "Change an article, keeping the version before. Only provided fields are changed.",
                fields=(
                    f("kb_article_id", "int", "ID of the article.", required=True),
                    f("kb_article_title", "str", "New title."),
                    f("kb_article_markdown", "str", "New body in Markdown."),
                    f("kb_article_content", "str", "New body as HTML."),
                    f("kb_article_summary", "str", "New summary."),
                    f("kb_article_visibility", "str", "agents, clients, or public."),
                    f("kb_article_published", "int", "1 to publish, 0 for a draft."),
                ),
                notes="An archived article has to be brought back before it is changed.",
            ),
            fn("archive", "Archive an article.", fields=(f("kb_article_id", "int", "ID of the article.", required=True),)),
            fn("unarchive", "Bring an archived article back.", fields=(f("kb_article_id", "int", "ID of the article.", required=True),)),
            fn("delete", "Delete an article for good, with its versions and files.", fields=(f("kb_article_id", "int", "ID of the article.", required=True),), notes="Needs Full on Support."),
        ),
    ),

    # --------------------------------------------------------------- projects
    ModuleSpec(
        name="projects",
        purpose="Projects: starting them, their tickets, phases, and progress.",
        functions=(
            read(
                (
                    f("project_id", "int", "Get one project, with its tickets, phases and progress stats."),
                    CLIENT_ID,
                ),
                notes="Open, completed and archived projects are all listed. project_reference is the number people see.",
            ),
            fn(
                "create",
                "Start a project, optionally raising a project template's tickets on it.",
                fields=(
                    CLIENT_ID,
                    f("project_name", "str", "Project name.", required=True),
                    f("project_description", "str", "Its scope."),
                    f("project_start", "str", "Start date, YYYY-MM-DD."),
                    f("project_due", "str", "Due date, YYYY-MM-DD. Cannot be before the start."),
                    f("project_budget_hours", "float", "The hours sold for it."),
                    f("project_manager", "int", "An active agent's technician_id."),
                    f("project_contact_id", "int", "The client contact who signs it off."),
                    f("project_template_id", "int", "A project template whose tickets to raise."),
                    f("assign_to_manager", "int", "1 gives the template's tickets to the manager."),
                ),
                notes="Needs the Support area. A project with no client (client_id 0) is internal work.",
            ),
            fn(
                "update",
                "Change a project. Only provided fields are changed. Send an empty date to clear it.",
                fields=(
                    f("project_id", "int", "ID of the project.", required=True),
                    CLIENT_ID,
                    f("project_name", "str", "New name."),
                    f("project_description", "str", "New scope."),
                    f("project_start", "str", "New start date."),
                    f("project_due", "str", "New due date."),
                    f("project_budget_hours", "float", "New budget hours."),
                    f("project_manager", "int", "New manager's technician_id."),
                    f("project_contact_id", "int", "New sign-off contact."),
                ),
                notes="An archived project cannot be changed - unarchive it first. A ticket goes on a project with ticket_project_id on tickets/update.",
            ),
            fn(
                "apply_template",
                "Raise a project template's tickets on an open project.",
                fields=(
                    f("project_id", "int", "ID of the project.", required=True),
                    f("project_template_id", "int", "The project template.", required=True),
                    f("assign_to_manager", "int", "1 gives the tickets to the project's manager."),
                    CLIENT_ID,
                ),
            ),
            fn("complete", "Mark a project complete. Only works when none of its tickets is open.", fields=pair("project_id", "project")),
            fn("reopen", "Bring a completed project back. An archived one has to be unarchived first.", fields=pair("project_id", "project")),
            fn("archive", "Archive a project. Its tickets stay as they are.", fields=pair("project_id", "project")),
            fn("unarchive", "Bring an archived project back.", fields=pair("project_id", "project")),
            fn("delete", "Delete an archived project. Its tickets stay, no longer part of a project.", fields=pair("project_id", "project"), notes="Needs Full on Support, and the project must be archived first."),
        ),
    ),

    # --------------------------------------------------------- IT documentation
    ModuleSpec(
        name="assets",
        purpose="Computer and equipment inventory management.",
        functions=(
            read(
                (
                    f("asset_id", "int", "Get one asset by ID."),
                    f("asset_type", "str", "Assets of this type, such as Server or Firewall/Router."),
                    f("asset_name", "str", "Assets with exactly this name."),
                    f("asset_serial", "str", "Assets with this serial number."),
                    f("asset_mac", "str", "The asset whose primary interface has this MAC address."),
                    f("asset_uri", "str", "Assets with this link."),
                    CLIENT_ID,
                ),
                notes="The list includes archived assets. Each comes with its primary interface, its details as asset_specs, and its RMM devices as asset_rmm (read only, from the last sync).",
            ),
            fn("create", "Add an asset.", fields=(CLIENT_ID,) + ASSET_FIELDS, notes="asset_specs (per-type details) is an object and is not passed by this server. Needs the Support area."),
            fn("update", "Change an asset. A field you do not send keeps what it has. When asset_type changes, the asset keeps only the details its new type has.", fields=(f("asset_id", "int", "ID of the asset.", required=True), CLIENT_ID) + ASSET_FIELDS),
            fn("archive", "Archive an asset. This goes in its history.", fields=pair("asset_id", "asset")),
            fn("unarchive", "Bring an archived asset back.", fields=pair("asset_id", "asset")),
            fn("delete", "Delete an asset, its network interfaces, and its place in its rack.", fields=pair("asset_id", "asset"), notes="Needs Full on Support. Credentials linked to it stay with the client."),
        ),
    ),
    ModuleSpec(
        name="asset_interfaces",
        purpose="An asset's ports and network cards, and what each is plugged into.",
        functions=(
            read(
                (
                    f("interface_id", "int", "Get one interface by ID."),
                    f("asset_id", "int", "This asset's interfaces."),
                    CLIENT_ID,
                ),
                notes="Each interface carries its network_name and connected_to: the interface at the other end of the cable, or null. This endpoint needs asset_id or interface_id.",
            ),
            fn(
                "create",
                "Add an interface to an asset.",
                fields=(
                    f("asset_id", "int", "The asset.", required=True),
                    f("interface_name", "str", "Its name or port number, such as Gi1/0/24.", required=True),
                    f("interface_type", "str", "An interface type, such as SFP+."),
                    f("interface_ip", "str", "An IP address, DHCP, or empty for none. It has to be inside its network."),
                    f("interface_network_id", "int", "One of the client's networks."),
                    f("interface_mac", "str", "Six pairs, such as 00:1A:2B:3C:4D:5E."),
                    f("interface_nat_ip", "str", "NAT address."),
                    f("interface_ipv6", "str", "IPv6 address."),
                    f("interface_vlans", "str", "Such as 'Trunk 1, 10, 20-29'."),
                    f("interface_description", "str", "Description."),
                    f("interface_notes", "str", "Notes."),
                    f("interface_primary", "int", "1 to make it the asset's primary."),
                    f("connected_to", "int", "The interface_id it is plugged into, on another of the client's assets. 0 unplugs it."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change, plug in, or unplug an interface. Only provided fields are changed.",
                fields=(
                    f("interface_id", "int", "ID of the interface.", required=True),
                    f("interface_name", "str", "New name."),
                    f("interface_type", "str", "New type."),
                    f("interface_ip", "str", "New address."),
                    f("interface_network_id", "int", "New network."),
                    f("interface_mac", "str", "New MAC."),
                    f("interface_description", "str", "New description."),
                    f("interface_primary", "int", "1 to make it the asset's primary."),
                    f("connected_to", "int", "The interface_id to plug into, or 0 to unplug."),
                    CLIENT_ID,
                ),
            ),
            fn("delete", "Delete an interface.", fields=(f("interface_id", "int", "ID of the interface.", required=True), CLIENT_ID), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="asset_notes",
        purpose="The notes on an asset's page - what was done, parts replaced, changes made.",
        functions=(
            read(
                (
                    f("asset_note_id", "int", "Get one note by ID."),
                    f("asset_id", "int", "This asset's notes, newest first."),
                    CLIENT_ID,
                ),
                notes="Archived notes are listed too. Each has the name of the agent who wrote it. This endpoint needs asset_id or asset_note_id.",
            ),
            fn(
                "create",
                "Add a note to an asset, written by the key's agent.",
                fields=(
                    f("asset_id", "int", "The asset.", required=True),
                    f("asset_note", "str", "What was done.", required=True),
                    f("asset_note_type", "str", "One of your asset note types, such as Repair."),
                    CLIENT_ID,
                ),
            ),
            fn("archive", "Archive a note.", fields=(f("asset_note_id", "int", "ID of the note.", required=True), CLIENT_ID)),
            fn("unarchive", "Bring an archived note back.", fields=(f("asset_note_id", "int", "ID of the note.", required=True), CLIENT_ID)),
            fn("delete", "Delete an archived note.", fields=(f("asset_note_id", "int", "ID of the note.", required=True), CLIENT_ID), notes="Needs Full on Support, and the note must be archived first."),
        ),
    ),
    ModuleSpec(
        name="networks",
        purpose="Network infrastructure documentation.",
        functions=(
            read(
                (
                    f("network_id", "int", "Get one network by ID."),
                    f("network_name", "str", "Networks with exactly this name."),
                    CLIENT_ID,
                ),
                notes="Archived networks are left out.",
            ),
            fn("create", "Add a network.", fields=(CLIENT_ID,) + NETWORK_FIELDS, notes="Needs the Support area."),
            fn("update", "Change a network. Only provided fields are changed.", fields=(f("network_id", "int", "ID of the network.", required=True), CLIENT_ID) + NETWORK_FIELDS, notes="Only active networks can be changed."),
            fn("archive", "Archive a network.", fields=pair("network_id", "network")),
            fn("unarchive", "Bring an archived network back.", fields=pair("network_id", "network")),
            fn("delete", "Delete an archived network. The interfaces on it stay, on no network.", fields=pair("network_id", "network"), notes="Needs Full on Support, and the network must be archived first."),
        ),
    ),
    ModuleSpec(
        name="network_ips",
        purpose="The addresses documented on a network - its address plan.",
        functions=(
            read(
                (
                    f("ip_id", "int", "Get one address by ID."),
                    f("network_id", "int", "This network's addresses, lowest first."),
                    CLIENT_ID,
                ),
                notes="This endpoint needs network_id or ip_id.",
            ),
            fn(
                "create",
                "Document an address on a network, or a run of them.",
                fields=(
                    f("network_id", "int", "The network.", required=True),
                    f("ip_address", "str", "The host part alone, such as 20 on a /24, is filled out from the subnet.", required=True),
                    f("ip_range_end", "str", "The last address of a run - up to 256 at a time."),
                    f("ip_type", "str", "Static (default), Reservation, Reserved, or Virtual."),
                    f("ip_mac", "str", "The device's MAC. A reservation needs one."),
                    f("ip_hostname", "str", "Hostname."),
                    f("ip_description", "str", "What it is for."),
                    CLIENT_ID,
                ),
                notes="An address has to be inside the network's subnet and documented on it only once.",
            ),
            fn(
                "update",
                "Change a documented address. Only provided fields are changed.",
                fields=(
                    f("ip_id", "int", "ID of the address.", required=True),
                    f("ip_type", "str", "New type."),
                    f("ip_mac", "str", "New MAC."),
                    f("ip_hostname", "str", "New hostname."),
                    f("ip_description", "str", "New description."),
                    CLIENT_ID,
                ),
            ),
            fn("delete", "Take an address off the plan.", fields=(f("ip_id", "int", "ID of the address.", required=True), CLIENT_ID), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="credentials",
        purpose="Password and login management (encrypted storage).",
        functions=(
            read(
                (
                    f("credential_id", "int", "Get one credential by ID."),
                    CLIENT_ID,
                ),
                notes="Requires the API key's decrypt password, which is supplied automatically. All operations need it. Opening the vault is slow by design, so this call takes about half a second longer.",
            ),
            fn("create", "Create a credential (the password is stored encrypted by ITFlow).", fields=(CLIENT_ID,) + CREDENTIAL_FIELDS, notes="Needs the Credentials area of the key's role. Leave client_id out for one of your own."),
            fn("update", "Update a credential. Updating the password records when it changed.", fields=(f("credential_id", "int", "ID of the credential.", required=True), CLIENT_ID) + CREDENTIAL_FIELDS),
            fn("archive", "Archive a credential.", fields=pair("credential_id", "credential")),
            fn("unarchive", "Bring an archived credential back.", fields=pair("credential_id", "credential")),
            fn("delete", "Delete an archived credential, with its shared links.", fields=pair("credential_id", "credential"), notes="Needs Full on Credentials, and the credential must be archived first."),
        ),
    ),
    ModuleSpec(
        name="software",
        purpose="Software license tracking, seats, keys, and renewals. Licenses are called 'software' in the API, so the tools are named software_*.",
        functions=(
            read(
                (
                    f("software_id", "int", "Get one license by ID."),
                    f("software_key", "str", "The license with this key - its own, or one of its keys."),
                    CLIENT_ID,
                ),
                notes="Archived licenses are left out of the list.",
            ),
            fn("create", "Add a license.", fields=(CLIENT_ID,) + LICENSE_FIELDS, notes="software_keys is a list and is not passed by this server; add keys with software_keys afterwards."),
            fn("update", "Change a license. Only provided fields are changed.", fields=(f("software_id", "int", "ID of the license.", required=True), CLIENT_ID) + LICENSE_FIELDS, notes="Only active licenses can be changed."),
            fn("archive", "Archive a license.", fields=pair("software_id", "license")),
            fn("unarchive", "Bring an archived license back.", fields=pair("software_id", "license")),
            fn("delete", "Delete an archived license, with its seats and keys.", fields=pair("software_id", "license"), notes="Needs Full on Support, and the license must be archived first."),
            fn(
                "seats",
                "Set which of the client's devices and users hold a seat. A device or user that loses its seat gives back the keys it was handed.",
                fields=(
                    f("software_id", "int", "ID of the license.", required=True),
                    f("asset_ids", "int", "One device to hold a seat; the list replaces what it had, so send each one."),
                    f("contact_ids", "int", "One user to hold a seat."),
                    CLIENT_ID,
                ),
                notes="asset_ids and contact_ids are lists; this server passes one id per call, so setting several seats needs several calls.",
            ),
            fn(
                "renew",
                "Renew a license and move its renewal date.",
                fields=(
                    f("software_id", "int", "ID of the license.", required=True),
                    f("renew_term", "str", "1m, 3m, 6m, 1y, 2y, or 3y, from its renewal date or from today once that has passed."),
                    f("renew_date", "str", "The new date, YYYY-MM-DD, instead of a term."),
                    f("purchase_reference", "str", "What it was renewed on."),
                    CLIENT_ID,
                ),
            ),
        ),
    ),
    ModuleSpec(
        name="software_keys",
        purpose="A license's individual keys, and who each is handed to.",
        functions=(
            read(
                (
                    f("software_key_id", "int", "Get one key by ID."),
                    f("software_id", "int", "This license's keys."),
                    CLIENT_ID,
                ),
                notes="Each key lists the assets and contacts it is handed to. This endpoint needs software_id or software_key_id.",
            ),
            fn(
                "update",
                "Change a key, or who it is handed to. Each new holder gets a seat if it had none.",
                fields=(
                    f("software_key_id", "int", "ID of the key.", required=True),
                    f("software_key", "str", "New key text."),
                    f("asset_ids", "int", "One device to hand it to."),
                    f("contact_ids", "int", "One user to hand it to."),
                    CLIENT_ID,
                ),
                notes="The holder lists are lists; this server passes one id per call, so handing a key to several holders needs several calls.",
            ),
            fn("delete", "Delete a key. Its seats stay.", fields=(f("software_key_id", "int", "ID of the key.", required=True), CLIENT_ID), notes="Needs Full on Support."),
        ),
    ),
    ModuleSpec(
        name="domains",
        purpose="Domain name management and renewal tracking.",
        functions=(
            read(
                (
                    f("domain_id", "int", "Get one domain by ID."),
                    f("domain_name", "str", "The domain with this name, such as example.com."),
                    CLIENT_ID,
                ),
                notes="Archived domains are left out.",
            ),
            fn(
                "create",
                "Add a domain. ITFlow looks it up as it is saved, filling in its records and WHOIS expiry.",
                fields=(
                    CLIENT_ID,
                    f("domain_name", "str", "The domain. https://www.example.com/ becomes example.com.", required=True),
                    f("domain_expire", "str", "When the registration expires, YYYY-MM-DD."),
                    f("domain_auto_renew", "int", "1 if it renews by itself."),
                    f("domain_registrar", "int", "The registrar's vendor_id."),
                    f("domain_dnshost", "int", "The DNS host's vendor_id."),
                    f("domain_webhost", "int", "The web host's vendor_id."),
                    f("domain_mailhost", "int", "The mail host's vendor_id."),
                    f("domain_description", "str", "Description."),
                    f("domain_notes", "str", "Notes."),
                ),
            ),
            fn("update", "Change a domain, look it up again, and record what changed in its history.", fields=(f("domain_id", "int", "ID of the domain.", required=True), CLIENT_ID, f("domain_expire", "str", "New expiry."), f("domain_auto_renew", "int", "1 if it renews by itself."), f("domain_registrar", "int", "Registrar vendor_id."), f("domain_dnshost", "int", "DNS host vendor_id."), f("domain_webhost", "int", "Web host vendor_id."), f("domain_mailhost", "int", "Mail host vendor_id."), f("domain_description", "str", "New description."), f("domain_notes", "str", "New notes.")), notes="Only active domains can be changed."),
            fn("archive", "Archive a domain.", fields=pair("domain_id", "domain")),
            fn("unarchive", "Bring an archived domain back.", fields=pair("domain_id", "domain")),
            fn("delete", "Delete an archived domain. It comes off the services it was on; its certificates stay, on no domain.", fields=pair("domain_id", "domain"), notes="Needs Full on Support, and the domain must be archived first."),
        ),
    ),
    ModuleSpec(
        name="certificates",
        purpose="SSL/TLS certificate management and expiration tracking.",
        functions=(
            read(
                (
                    f("certificate_id", "int", "Get one certificate by ID."),
                    f("certificate_name", "str", "Certificates with exactly this name."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "create",
                "Add a certificate. With a PEM, its issuer, dates, names and fingerprint are taken from it. With a host, ITFlow connects to it as it is saved.",
                fields=(
                    CLIENT_ID,
                    f("certificate_name", "str", "A name for it. Needed if there is no certificate_domain."),
                    f("certificate_domain", "str", "The host it is served on, such as portal.example.com, or with :8443 for another port."),
                    f("certificate_public_key", "str", "The certificate itself, as PEM."),
                    f("certificate_issued_by", "str", "Issuing authority, when there is no PEM."),
                    f("certificate_expire", "str", "Expiry, YYYY-MM-DD, when there is no PEM."),
                    f("certificate_domain_id", "int", "The client's domain it is for. Worked out from the host when left out."),
                    f("certificate_description", "str", "Description."),
                    f("certificate_notes", "str", "Notes."),
                    f("certificate_favorite", "int", "1 to favourite it."),
                ),
            ),
            fn("update", "Change a certificate. Only provided fields are changed - a PEM still has the last word on the issuer, dates and names.", fields=(f("certificate_id", "int", "ID of the certificate.", required=True), CLIENT_ID, f("certificate_name", "str", "New name."), f("certificate_domain", "str", "New host."), f("certificate_public_key", "str", "New PEM."), f("certificate_description", "str", "New description."), f("certificate_notes", "str", "New notes.")), notes="A new host is connected to as it is saved. Only active certificates can be changed."),
            fn("archive", "Archive a certificate.", fields=pair("certificate_id", "certificate")),
            fn("unarchive", "Bring an archived certificate back.", fields=pair("certificate_id", "certificate")),
            fn("delete", "Delete an archived certificate, with its history and service links.", fields=pair("certificate_id", "certificate"), notes="Needs Full on Support, and the certificate must be archived first."),
        ),
    ),
    ModuleSpec(
        name="services",
        purpose="The services a client depends on, and when they are due a review.",
        functions=(
            read(
                (
                    f("service_id", "int", "Get one service, archived or not."),
                    f("service_name", "str", "Services with exactly this name."),
                    f("review_due", "int", "1 for services whose review is due in the next 30 days or overdue, soonest first."),
                    f("archived", "int", "1 to include archived services."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "create",
                "Add a service.",
                fields=(
                    CLIENT_ID,
                    f("service_name", "str", "What the service is.", required=True),
                    f("service_importance", "str", "High, Medium (default), or Low."),
                    f("service_category", "str", "Such as Email, Backup, or Line of business."),
                    f("service_description", "str", "Description."),
                    f("service_backup", "str", "How it is backed up."),
                    f("service_notes", "str", "Notes."),
                    f("service_review_interval", "int", "How often it is reviewed, in months: 1, 3, 6, 12, 24, or 0 for no schedule."),
                    f("service_review_due", "str", "Its next review, YYYY-MM-DD."),
                ),
                notes="What it runs on and depends on is linked in ITFlow, on the service's page.",
            ),
            fn("update", "Change a service. Only provided fields are changed.", fields=(f("service_id", "int", "ID of the service.", required=True), CLIENT_ID, f("service_name", "str", "New name."), f("service_importance", "str", "New importance."), f("service_category", "str", "New category."), f("service_description", "str", "New description."), f("service_backup", "str", "New backup note."), f("service_notes", "str", "New notes."), f("service_review_interval", "int", "New review interval in months."), f("service_review_due", "str", "New next review date.")), notes="Only active services can be changed."),
            fn("archive", "Archive a service.", fields=pair("service_id", "service")),
            fn("unarchive", "Bring an archived service back.", fields=pair("service_id", "service")),
            fn("delete", "Delete an archived service, with its links and tags.", fields=pair("service_id", "service"), notes="Needs Full on Support, and the service must be archived first."),
        ),
    ),
    ModuleSpec(
        name="documents",
        purpose="Internal documentation and knowledge base articles.",
        functions=(
            read(
                (
                    f("document_id", "int", "Get one document by ID."),
                    CLIENT_ID,
                ),
                notes="Archived documents are left out. document_content is HTML; document_markdown is what a Markdown document says, as written.",
            ),
            fn("create", "Add a document.", fields=(CLIENT_ID,) + DOCUMENT_FIELDS),
            fn("update", "Change a document, keeping the version before. Only provided fields are changed.", fields=(f("document_id", "int", "ID of the document.", required=True), CLIENT_ID) + DOCUMENT_FIELDS),
            fn("archive", "Archive a document.", fields=pair("document_id", "document")),
            fn("unarchive", "Bring an archived document back.", fields=pair("document_id", "document")),
            fn("delete", "Delete an archived document, with its versions and images.", fields=pair("document_id", "document"), notes="Needs Full on Support, and the document must be archived first."),
        ),
    ),
    ModuleSpec(
        name="files",
        purpose="A client's Files - uploads, kept in folders.",
        functions=(
            read(
                (
                    f("file_id", "int", "Get one file by ID."),
                    f("folder_id", "int", "Files in this folder."),
                    CLIENT_ID,
                ),
                notes="Newest first, archived ones too. Each has its file_name, file_ext, file_size in bytes, and file_mime_type. download.php, which answers with the file itself rather than JSON, is not exposed here.",
            ),
            fn(
                "create",
                "Upload a file to a client's Files, base64-encoded.",
                fields=(
                    CLIENT_ID,
                    f("file_name", "str", "Its name with its extension, such as fw-backup.cfg.", required=True),
                    f("file_data", "str", "The file, base64-encoded.", required=True),
                    f("file_description", "str", "Description."),
                    f("folder_id", "int", "One of the client's folders. The top level if left out."),
                    f("contact_id", "int", "The client's contact to link it to."),
                    f("asset_id", "int", "The client's asset to link it to."),
                    f("software_id", "int", "The client's license to link it to."),
                    f("location_id", "int", "The client's location to link it to."),
                    f("vendor_id", "int", "The client's vendor to link it to."),
                ),
                notes="The file comes in the JSON body, so how big it can be is up to your server's post_max_size. A base64 file is a third bigger than the file; up to 500 MB.",
            ),
            fn(
                "update",
                "Rename a file, change its description, or move it to another folder.",
                fields=(
                    f("file_id", "int", "ID of the file.", required=True),
                    f("file_name", "str", "New name."),
                    f("file_description", "str", "New description."),
                    f("folder_id", "int", "New folder, or 0 for the top level."),
                    CLIENT_ID,
                ),
            ),
            fn("archive", "Archive a file.", fields=(f("file_id", "int", "ID of the file.", required=True), CLIENT_ID)),
            fn("unarchive", "Bring an archived file back.", fields=(f("file_id", "int", "ID of the file.", required=True), CLIENT_ID)),
            fn("delete", "Delete an archived file. It goes from the server too.", fields=(f("file_id", "int", "ID of the file.", required=True), CLIENT_ID), notes="Needs Full on Support, and the file must be archived first."),
        ),
    ),
    ModuleSpec(
        name="folders",
        purpose="A client's Files folders.",
        functions=(
            read(
                (
                    f("folder_id", "int", "Get one folder."),
                    CLIENT_ID,
                ),
                notes="Each folder has its parent_folder.",
            ),
            fn(
                "create",
                "Add a folder to a client's Files.",
                fields=(
                    CLIENT_ID,
                    f("folder_name", "str", "Folder name.", required=True),
                    f("parent_folder", "int", "One of the client's folders, or left out for the top level."),
                ),
            ),
            fn(
                "update",
                "Rename a folder, or move it under another one.",
                fields=(
                    f("folder_id", "int", "ID of the folder.", required=True),
                    f("folder_name", "str", "New name."),
                    f("parent_folder", "int", "New parent - never the folder itself, or one inside it."),
                    CLIENT_ID,
                ),
            ),
            fn("delete", "Delete a folder. What is in it moves up to the folder it was in.", fields=(f("folder_id", "int", "ID of the folder.", required=True), CLIENT_ID), notes="Needs Full on Support."),
        ),
    ),

    # ---------------------------------------------------------------- billing
    ModuleSpec(
        name="invoices",
        purpose="Invoice records: reading, drafting, sending, cancelling.",
        functions=(
            read(
                (
                    f("invoice_id", "int", "Get one invoice by ID."),
                    CLIENT_ID,
                ),
                notes="Every invoice is listed, whatever its status. invoice_amount is the total; the tax breakdown comes as invoice_taxes. Its payments are under the payments module.",
            ),
            fn(
                "create",
                "Make a draft invoice. It stays a draft until it is sent.",
                fields=(
                    CLIENT_ID,
                    f("items", "str", INVOICE_LINE, required=True),
                    f("date", "str", "Its date, YYYY-MM-DD. Today if left out."),
                    f("scope", "str", "What it is for."),
                    f("category_id", "int", "An income category."),
                    f("discount", "float", "An amount off it."),
                    f("discount_percent", "float", "Or a percentage of the lines off it, in its place."),
                    f("note", "str", "The note it carries."),
                ),
                notes="items is a list of objects, which this server does not pass. Make the invoice with no lines, then add them with invoice_items. Needs the Sales area.",
            ),
            fn(
                "update",
                "Change an invoice's dates, scope, category, discount or note. Only provided fields are changed. Its lines change through invoice_items.",
                fields=(
                    f("invoice_id", "int", "ID of the invoice.", required=True),
                    CLIENT_ID,
                    f("date", "str", "New date, YYYY-MM-DD."),
                    f("due", "str", "New due date, YYYY-MM-DD."),
                    f("scope", "str", "New scope."),
                    f("category_id", "int", "New income category."),
                    f("discount", "float", "New amount off, or 0 for none."),
                    f("discount_percent", "float", "New percentage off, or 0 for none."),
                    f("note", "str", "New note."),
                ),
            ),
            fn(
                "send",
                "Email an invoice, or a reminder of what is still owed on one already sent. A draft becomes Sent.",
                fields=(
                    f("invoice_id", "int", "ID of the invoice.", required=True),
                    f("contact_ids", "int", "A contact to email; left out, the primary and billing contacts."),
                    f("kind", "str", "invoice (default) or reminder."),
                    f("note", "str", "A note at the top of the email."),
                    f("attach_pdf", "int", "1 to attach the PDF, 0 not to."),
                    CLIENT_ID,
                ),
                notes="contact_ids is a list; this server passes one contact per call. A cancelled or non-billable invoice is not sent.",
            ),
            fn(
                "mark_sent",
                "Mark an invoice sent without emailing anyone.",
                fields=(
                    f("invoice_id", "int", "ID of the invoice.", required=True),
                    f("sent_method", "str", "Such as Sent by Email Client, Hand Delivered, or Shared Guest Link."),
                    f("note", "str", "A note for its history."),
                    CLIENT_ID,
                ),
            ),
            fn("cancel", "Cancel an invoice. It stays, and what it took off the shelf goes back.", fields=pair("invoice_id", "invoice")),
            fn("delete", "Delete an invoice, with its lines, history and payments.", fields=pair("invoice_id", "invoice"), notes="Needs Full on Sales. Once a payment on it has cleared on a reconciled statement it cannot be deleted - cancel it instead."),
        ),
    ),
    ModuleSpec(
        name="invoice_items",
        purpose="The lines on an invoice.",
        functions=(
            read(
                (
                    f("item_id", "int", "Get one line by ID."),
                    f("invoice_id", "int", "This invoice's lines, in their order."),
                    CLIENT_ID,
                ),
                notes="Each line comes with its tax rate's tax_name and tax_percent. This endpoint needs invoice_id or item_id.",
            ),
            fn(
                "create",
                "Add a line to an invoice. The invoice's totals are worked out afterwards.",
                fields=(
                    f("invoice_id", "int", "The invoice. It cannot be paid already.", required=True),
                    f("name", "str", "Line name, up to 200 characters.", required=True),
                    f("qty", "int", "Quantity, more than 0.", required=True),
                    f("price", "float", "The price of one."),
                    f("description", "str", "Line description."),
                    f("tax_id", "str", "A tax's id, 0 for no tax, or 'default' for the rate the client or product usually has."),
                    f("product_id", "int", "The product it is. A tracked product has the quantity taken from stock."),
                    f("item_order", "int", "Where it goes among the lines."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change a line. Only provided fields are changed. The invoice's totals are worked out again.",
                fields=(
                    f("item_id", "int", "ID of the line.", required=True),
                    f("name", "str", "New name."),
                    f("qty", "int", "New quantity."),
                    f("price", "float", "New price."),
                    f("description", "str", "New description."),
                    f("tax_id", "str", "New tax id, 0, or 'default'."),
                    CLIENT_ID,
                ),
                notes="The lines of a paid, cancelled or non-billable invoice cannot change.",
            ),
            fn("delete", "Take a line off an invoice.", fields=pair("item_id", "line"), notes="Needs Full on Sales. A tracked product's stock is put back."),
        ),
    ),
    ModuleSpec(
        name="quotes",
        purpose="Sales quotes: drafting, sending, accepting, and invoicing.",
        functions=(
            read(
                (
                    f("quote_id", "int", "Get one quote by ID."),
                    CLIENT_ID,
                ),
                notes="Each quote comes with its tax breakdown. On a quote with monthly lines, those sums are for the one-time part and quote_monthly_amount is the monthly total.",
            ),
            fn(
                "create",
                "Make a draft quote. It stays a draft until it is sent.",
                fields=(
                    CLIENT_ID,
                    f("items", "str", INVOICE_LINE + " Each line may also carry frequency: billed once if left out, or month, quarter, year.", required=True),
                    f("date", "str", "Its date, YYYY-MM-DD. Today if left out."),
                    f("expire", "str", "The day it runs out. 30 days on if left out."),
                    f("scope", "str", "What it is for."),
                    f("category_id", "int", "An income category."),
                    f("discount", "float", "An amount off it."),
                    f("discount_percent", "float", "Or a percentage off it."),
                    f("note", "str", "The note it carries."),
                ),
                notes="items is a list of objects, which this server does not pass. Make the quote with no lines, then add them with quote_items. Needs the Sales area.",
            ),
            fn(
                "update",
                "Change a quote's dates, scope, category, discount or note. Only provided fields are changed.",
                fields=(
                    f("quote_id", "int", "ID of the quote.", required=True),
                    CLIENT_ID,
                    f("date", "str", "New date."),
                    f("expire", "str", "New expiry."),
                    f("scope", "str", "New scope."),
                    f("category_id", "int", "New income category."),
                    f("discount", "float", "New amount off."),
                    f("discount_percent", "float", "New percentage off."),
                    f("note", "str", "New note."),
                ),
            ),
            fn("send", "Email a quote to the client. A draft becomes Sent.", fields=(f("quote_id", "int", "ID of the quote.", required=True), f("contact_ids", "int", "A contact to email; left out, the primary contact."), f("note", "str", "A note at the top."), f("attach_pdf", "int", "1 to attach the PDF."), CLIENT_ID)),
            fn("mark_sent", "Mark a quote sent without emailing anyone.", fields=(f("quote_id", "int", "ID of the quote.", required=True), f("sent_method", "str", "How it was sent."), f("note", "str", "A note for its history."), CLIENT_ID)),
            fn("accept", "Record that the client accepted the quote, as the button on its page does.", fields=pair("quote_id", "quote")),
            fn("decline", "Record that the client declined the quote.", fields=pair("quote_id", "quote")),
            fn(
                "invoice",
                "Turn an accepted quote into invoices: its one-time lines on a new draft invoice, and its recurring lines on a recurring invoice for each frequency.",
                fields=(
                    f("quote_id", "int", "ID of the quote.", required=True),
                    f("date", "str", "The invoice's date. Today if left out."),
                    f("first_period", "int", "1 puts the recurring lines on the invoice too, billing their first period now."),
                    CLIENT_ID,
                ),
                notes="The recurring object, which says where each frequency's lines go, is not passed by this server; each frequency gets a new recurring invoice.",
            ),
            fn("delete", "Delete a quote, with its lines and history.", fields=pair("quote_id", "quote"), notes="Needs Full on Sales."),
        ),
    ),
    ModuleSpec(
        name="quote_items",
        purpose="The lines on a quote.",
        functions=(
            read(
                (
                    f("item_id", "int", "Get one line by ID."),
                    f("quote_id", "int", "This quote's lines, in their order."),
                    CLIENT_ID,
                ),
                notes="Each line comes with its tax rate's tax_name and tax_percent. This endpoint needs quote_id or item_id.",
            ),
            fn(
                "create",
                "Add a line to a quote.",
                fields=(
                    f("quote_id", "int", "The quote.", required=True),
                    f("name", "str", "Line name.", required=True),
                    f("qty", "int", "Quantity."),
                    f("price", "float", "The price of one."),
                    f("description", "str", "Line description."),
                    f("tax_id", "str", "A tax's id, 0, or 'default'."),
                    f("product_id", "int", "The product it is."),
                    f("frequency", "str", "Billed once if left out, or month, quarter, year."),
                    f("item_order", "int", "Where it goes among the lines."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change a line. Only provided fields are changed.",
                fields=(
                    f("item_id", "int", "ID of the line.", required=True),
                    f("name", "str", "New name."),
                    f("qty", "int", "New quantity."),
                    f("price", "float", "New price."),
                    f("description", "str", "New description."),
                    f("tax_id", "str", "New tax id."),
                    f("frequency", "str", "New frequency."),
                    CLIENT_ID,
                ),
                notes="A quote that has been accepted, declined or invoiced keeps its lines.",
            ),
            fn("delete", "Take a line off a quote.", fields=pair("item_id", "line"), notes="Needs Full on Sales."),
        ),
    ),
    ModuleSpec(
        name="products",
        purpose="Your product and service catalog. Products belong to no client.",
        functions=(
            read(
                (f("product_id", "int", "Get one product by ID."),),
                notes="The list includes archived products. Products are not a client's, so client_id does not apply.",
            ),
            fn("create", "Add a product or service.", fields=PRODUCT_FIELDS, notes="Needs the Sales area. A key whose agent can see only some clients cannot change products."),
            fn("update", "Change a product. Only provided fields are changed.", fields=(f("product_id", "int", "ID of the product.", required=True),) + PRODUCT_FIELDS),
            fn("archive", "Archive a product - it is no longer offered on new lines.", fields=(f("product_id", "int", "ID of the product.", required=True),)),
            fn("unarchive", "Bring an archived product back.", fields=(f("product_id", "int", "ID of the product.", required=True),)),
            fn("delete", "Delete an archived product. Its stock and price history go with it; lines it is on keep their text and amounts.", fields=(f("product_id", "int", "ID of the product.", required=True),), notes="Needs Full on Sales, and the product must be archived first."),
        ),
    ),
    ModuleSpec(
        name="payments",
        purpose="Money in on invoices.",
        functions=(
            read(
                (
                    f("payment_id", "int", "Get one payment by ID."),
                    f("invoice_id", "int", "This invoice's payments."),
                    CLIENT_ID,
                ),
                notes="Each payment comes with its invoice's number and the account_name it went into. Needs Financial on the key's role, with Read on Sales to see the invoices.",
            ),
            fn(
                "create",
                "Record a payment on an invoice. The invoice becomes Partial or Paid.",
                fields=(
                    f("invoice_id", "int", "The invoice. It has to be sent and still owed on.", required=True),
                    f("amount", "float", "What was paid - no more than is owed. All that is owed if left out."),
                    f("date", "str", "When, YYYY-MM-DD. Today if left out."),
                    f("account_id", "int", "The account it went into. Your default payment account if left out."),
                    f("payment_method", "str", "One of your payment methods. Your default if left out."),
                    f("reference", "str", "A check number or transaction ID."),
                    f("email_receipt", "int", "1 emails a receipt, 0 does not. Left out, it goes when ITFlow sends mail."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change a payment. The invoice is paid, part paid or owing again to match.",
                fields=(
                    f("payment_id", "int", "ID of the payment.", required=True),
                    f("date", "str", "New date."),
                    f("amount", "float", "New amount, no more than the invoice's total with its other payments."),
                    f("account_id", "int", "New account."),
                    f("payment_method", "str", "New method."),
                    f("reference", "str", "New reference."),
                    CLIENT_ID,
                ),
                notes="A payment that cleared on a reconciled statement keeps its date, amount and account, and cannot be deleted.",
            ),
            fn("send", "Email a payment's receipt again to the client's primary and billing contacts.", fields=pair("payment_id", "payment")),
            fn("delete", "Delete a payment. The invoice is owing again by that much.", fields=pair("payment_id", "payment"), notes="Needs Full on Financial. A card payment is not refunded by deleting it."),
        ),
    ),
    ModuleSpec(
        name="recurring_invoices",
        purpose="Invoices that raise themselves on a schedule.",
        functions=(
            read(
                (
                    f("recurring_invoice_id", "int", "Get one, with its lines as items."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "update",
                "Change a recurring invoice. Only provided fields are changed. Its lines change through recurring_invoice_items.",
                fields=(
                    f("recurring_invoice_id", "int", "ID of the recurring invoice.", required=True),
                    f("frequency", "str", "month, quarter, or year."),
                    f("next_date", "str", "Its next run, YYYY-MM-DD. The day of the month it bills on moves with it."),
                    f("scope", "str", "New scope, shown on each invoice."),
                    f("note", "str", "New note."),
                    f("category_id", "int", "New income category."),
                    f("discount", "float", "New amount off each one."),
                    f("discount_percent", "float", "New percentage off each one."),
                    f("auto_send", "int", "1 emails each invoice it makes; 0 leaves them drafts."),
                    CLIENT_ID,
                ),
            ),
            fn(
                "status",
                "Pause or resume a recurring invoice. Resumed with its next run already past, it will not run until next_date is moved on.",
                fields=(
                    f("recurring_invoice_id", "int", "ID of the recurring invoice.", required=True),
                    f("status", "int", "0 pauses it, 1 resumes it.", required=True),
                    CLIENT_ID,
                ),
            ),
            fn("delete", "Delete a recurring invoice, with its lines, history and autopay. The invoices it made stay.", fields=pair("recurring_invoice_id", "recurring invoice"), notes="Needs Full on Sales."),
        ),
    ),
    ModuleSpec(
        name="locations",
        purpose="Client office and site locations.",
        functions=(
            read(
                (
                    f("location_id", "int", "Get one location by ID."),
                    CLIENT_ID,
                ),
                notes="Archived locations are left out.",
            ),
            fn("create", "Add a location to a client.", fields=(CLIENT_ID,) + LOCATION_FIELDS),
            fn("update", "Change a location. Only provided fields are changed.", fields=(f("location_id", "int", "ID of the location.", required=True), CLIENT_ID) + LOCATION_FIELDS, notes="Only active locations can be changed."),
            fn("archive", "Archive a location.", fields=pair("location_id", "location")),
            fn("unarchive", "Bring an archived location back.", fields=pair("location_id", "location")),
            fn("delete", "Delete an archived location. It comes off everything that was there, such as contacts, assets and tickets.", fields=pair("location_id", "location"), notes="Needs Full on Clients, and the location must be archived first."),
        ),
    ),
    ModuleSpec(
        name="vendors",
        purpose="Vendor and supplier records. A vendor belongs to a client, or to no client as one of your own.",
        functions=(
            read(
                (
                    f("vendor_id", "int", "Get one vendor by ID."),
                    CLIENT_ID,
                ),
                notes="Archived vendors are left out. client_id 0 lists your own suppliers.",
            ),
            fn("create", "Add a vendor. Leave client_id out for one of your own.", fields=(CLIENT_ID,) + VENDOR_FIELDS),
            fn("update", "Change a vendor. Only provided fields are changed.", fields=(f("vendor_id", "int", "ID of the vendor.", required=True), CLIENT_ID) + VENDOR_FIELDS, notes="Only active vendors can be changed. client_id is the vendor's client, or 0 for one of your own."),
            fn("archive", "Archive a vendor.", fields=pair("vendor_id", "vendor")),
            fn("unarchive", "Bring an archived vendor back.", fields=pair("vendor_id", "vendor")),
            fn("delete", "Delete an archived vendor. Its tickets, licenses, assets and domains stay, with no vendor.", fields=pair("vendor_id", "vendor"), notes="Needs Full on Clients, and the vendor must be archived first. A vendor with expenses booked to it cannot be deleted - it stays archived."),
        ),
    ),
    ModuleSpec(
        name="expenses",
        purpose="Business expenses, and money back on them.",
        functions=(
            read(
                (
                    f("expense_id", "int", "Get one expense by ID."),
                    CLIENT_ID,
                ),
                notes="client_id 0 lists expenses that are not a client's (overhead). Needs Financial on the key's role.",
            ),
            fn("create", "Record an expense, or money back on one.", fields=(CLIENT_ID,) + EXPENSE_FIELDS),
            fn("update", "Change an expense. Only provided fields are changed; its tax stays unless you send expense_tax_id or expense_tax_amount. expense_client_id moves it to another client, or to overhead with 0.", fields=(f("expense_id", "int", "ID of the expense.", required=True), CLIENT_ID) + EXPENSE_FIELDS, notes="An expense cleared on a reconciled statement cannot be changed or deleted."),
            fn("delete", "Delete an expense, with its receipt.", fields=pair("expense_id", "expense"), notes="Needs Full on Financial."),
        ),
    ),
    ModuleSpec(
        name="taxes",
        purpose="Your tax rates. Read only.",
        functions=(
            read(
                (
                    f("tax_id", "int", "Get one rate by ID, archived or not."),
                    f("archived", "int", "1 to include archived rates."),
                ),
                notes="tax_percent is the whole rate and tax_components its parts; a part that compounds is charged on top of the parts before it. Use a rate's tax_id as tax_id on an invoice line, or 'default'.",
            ),
        ),
    ),
)


def module_names() -> tuple[str, ...]:
    return tuple(m.name for m in MODULES)


def get_module(name: str) -> ModuleSpec | None:
    for m in MODULES:
        if m.name == name:
            return m
    return None


def all_functions() -> tuple[tuple[ModuleSpec, FunctionSpec], ...]:
    out: list[tuple[ModuleSpec, FunctionSpec]] = []
    for m in MODULES:
        for f_ in m.functions:
            out.append((m, f_))
    return tuple(out)
