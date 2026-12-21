"""Data models for the apartment management system."""

import json

from pydantic import BaseModel


class Parameters(BaseModel):
    """Configuration parameters for the apartment management system.

    Attributes
    ----------
    apartments_json_path : str
        Path to the JSON file containing apartment data.
    tenants_json_path : str
        Path to the JSON file containing tenant data.
    transfers_json_path : str
        Path to the JSON file containing financial transfer data.
    bills_json_path : str
        Path to the JSON file containing bill data.
    tenants_blacklist_json_path : str
        Path to the JSON file containing blacklisted tenants.
    apartment_events_json_path : str
        Path to the JSON file containing apartment events.
    max_transfer_pln : float
        Maximum allowed transfer amount in PLN.
    max_refund_pln : float
        Maximum allowed refund amount in PLN.

    """

    apartments_json_path: str = "data/apartments.json"
    tenants_json_path: str = "data/tenants.json"
    transfers_json_path: str = "data/transfers.json"
    bills_json_path: str = "data/bills.json"
    tenants_blacklist_json_path: str = "data/tenants_blacklist.json"
    apartment_events_json_path: str = "data/apartment_events.json"

    max_transfer_pln: float = 4500.0
    max_refund_pln: float = 2500.0


class Room(BaseModel):
    """A room model in the apartment.

    Attributes
    ----------
    name : str
        The name or identifier of the room.
    area_m2 : float
        The area of the room in square meters.

    """

    name: str
    area_m2: float


class Apartment(BaseModel):
    """An apartment model containing details about the apartment and its rooms.

    Attributes
    ----------
    key : str
        Unique identifier for the apartment.
    name : str
        The name or title of the apartment.
    location : str
        The geographical location or address of the apartment.
    area_m2 : float
        Total area of the apartment in square meters.
    rooms : Dict[str, Room]
        Dictionary of rooms in the apartment, keyed by room identifier.

    """

    key: str
    name: str
    location: str
    area_m2: float
    rooms: dict[str, Room]

    @staticmethod
    def from_json_file(file_path: str) -> dict[str, "Apartment"]:
        """Load apartments from a JSON file and return a dictionary of Apartment instances.

        Args:
        ----
        file_path : str
            Path to the JSON file containing apartment data.

        Returns:
        -------
        Dict[str, Apartment]
            Dictionary of apartment instances keyed by apartment key.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of apartments"
        return {key: Apartment(**apartment) for key, apartment in data.items()}


class Tenant(BaseModel):
    """A tenant model in the apartment management system.

    Attributes
    ----------
    name : str
        Full name of the tenant.
    apartment : str
        Key of the apartment where the tenant resides.
    room : str
        Identifier of the room occupied by the tenant.
    rent_pln : float
        Monthly rent amount in PLN.
    deposit_pln : float
        Security deposit amount in PLN.
    date_agreement_from : str
        Start date of the rental agreement (format: YYYY-MM-DD).
    date_agreement_to : str
        End date of the rental agreement (format: YYYY-MM-DD).

    """

    name: str
    apartment: str
    room: str
    rent_pln: float
    deposit_pln: float
    date_agreement_from: str
    date_agreement_to: str

    @staticmethod
    def from_json_file(file_path: str) -> dict[str, "Tenant"]:
        """Load tenants from a JSON file and return a dictionary of Tenant instances.

        Args:
        ----
        file_path : str
            Path to the JSON file containing tenant data.

        Returns:
        -------
        Dict[str, Tenant]
            Dictionary of tenant instances keyed by tenant identifier.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of tenants"
        return {key: Tenant(**tenant) for key, tenant in data.items()}


class TenantBlacklistEntry(BaseModel):
    """A blacklist entry for a tenant in the apartment management system.

    Attributes
    ----------
    tenant : str
        Name of the blacklisted tenant.
    reason : str
        Reason for blacklisting the tenant.

    """

    tenant: str
    reason: str

    @staticmethod
    def from_json_file(file_path: str) -> list["TenantBlacklistEntry"]:
        """Load tenant blacklist entries from a JSON file.

        Args:
        ----
        file_path : str
            Path to the JSON file containing blacklist entries.

        Returns:
        -------
        List[TenantBlacklistEntry]
            List of blacklist entry instances.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of blacklist entries"
        return [TenantBlacklistEntry(**entry) for entry in data]


class Transfer(BaseModel):
    """A transfer model representing a financial transaction in the apartment management system.

    Attributes
    ----------
    amount_pln : float
        Amount of the transfer in PLN (positive for income, negative for refunds).
    date : str
        Date when the transfer was made (format: YYYY-MM-DD).
    settlement_year : int | None
        Year for which this transfer is settled.
    settlement_month : int | None
        Month for which this transfer is settled (1-12).
    tenant : str
        Identifier of the tenant making or receiving the transfer.
    type : str | None
        Type of transfer (e.g., 'deposit', 'rent', 'refund').

    """

    amount_pln: float
    date: str
    settlement_year: int | None
    settlement_month: int | None
    tenant: str
    type: str | None = None

    @staticmethod
    def from_json_file(file_path: str) -> list["Transfer"]:
        """Load transfers from a JSON file and return a list of Transfer instances.

        Args:
        ----
        file_path : str
            Path to the JSON file containing transfer data.

        Returns:
        -------
        List[Transfer]
            List of transfer instances.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of transfers"
        return [Transfer(**transfer) for transfer in data]


class Bill(BaseModel):
    """A bill model representing a financial obligation in the apartment management system.

    Attributes
    ----------
    amount_pln : float
        Amount of the bill in PLN.
    date_due : str
        Due date for the bill payment (format: YYYY-MM-DD).
    apartment : str
        Key of the apartment associated with this bill.
    settlement_year : int
        Year for which this bill is settled.
    settlement_month : int
        Month for which this bill is settled (1-12).
    type : str
        Type of bill (e.g., 'utilities', 'maintenance', 'rent').

    """

    amount_pln: float
    date_due: str
    apartment: str
    settlement_year: int
    settlement_month: int
    type: str

    @staticmethod
    def from_json_file(file_path: str) -> list["Bill"]:
        """Load bills from a JSON file and return a list of Bill instances.

        Args:
        ----
        file_path : str
            Path to the JSON file containing bill data.

        Returns:
        -------
        List[Bill]
            List of bill instances.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of bills"
        return [Bill(**bill) for bill in data]


class ApartmentSettlement(BaseModel):
    """An apartment settlement model representing the financial summary for an apartment
    in a given month and year.

    Attributes
    ----------
    key : str
        Unique identifier for the settlement (format: apartment-year-month).
    apartment : str
        Key of the apartment for this settlement.
    month : int
        Month of the settlement (1-12).
    year : int
        Year of the settlement.
    total_due_pln : float
        Total amount due for the apartment in this period.
    total_transfers_pln : float
        Total amount transferred/paid for the apartment in this period.
    balance_pln : float
        Balance (total_transfers_pln - total_due_pln).

    """

    key: str
    apartment: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0


class TenantSettlement(BaseModel):
    """A tenant settlement model representing the financial summary for a tenant
    in a given month and year.

    Attributes
    ----------
    tenant : str
        Name of the tenant for this settlement.
    apartment_settlement : str
        Key of the associated apartment settlement.
    month : int
        Month of the settlement (1-12).
    year : int
        Year of the settlement.
    total_due_pln : float
        Total amount due from the tenant in this period.
    total_transfers_pln : float
        Total amount transferred/paid by the tenant in this period.
    balance_pln : float
        Balance (total_transfers_pln - total_due_pln).

    """

    tenant: str
    apartment_settlement: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0


class ApartmentEvent(BaseModel):
    """An apartment event model representing an event or issue related to an apartment.

    Attributes
    ----------
    date : str
        Date when the event occurred (format: YYYY-MM-DD).
    apartment : str
        Key of the apartment associated with this event.
    amount_pln : float | None
        Cost or financial impact of the event in PLN, if applicable.
    tenant : str | None
        Name of the tenant involved in the event, if applicable.
    description : str
        Detailed description of the event or issue.
    solved : bool
        Whether the event has been resolved.

    """

    date: str
    apartment: str
    amount_pln: float | None = None
    tenant: str | None = None
    description: str
    solved: bool = False

    @staticmethod
    def from_json_file(file_path: str) -> list["ApartmentEvent"]:
        """Load apartment events from a JSON file.

        Args:
        ----
        file_path : str
            Path to the JSON file containing apartment event data.

        Returns:
        -------
        List[ApartmentEvent]
            List of apartment event instances.

        """
        data = None
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of apartment events"
        return [ApartmentEvent(**event) for event in data]
