"""Manager class for handling apartment management operations."""

from datetime import datetime

from src.models import (
    Apartment,
    ApartmentEvent,
    ApartmentSettlement,
    Bill,
    Parameters,
    Tenant,
    TenantBlacklistEntry,
    TenantSettlement,
    Transfer,
)


class Manager:
    """Manager class responsible for loading data and providing methods
    to manage apartments, tenants, transfers, bills, and apartment events.

    Attributes:
    ----------
    parameters : Parameters
        Configuration parameters for the apartment management system.
    apartments : dict
        Dictionary of apartments loaded from JSON file, keyed by apartment key.
    tenants : dict
        Dictionary of tenants loaded from JSON file, keyed by tenant identifier.
    transfers : list
        List of financial transfers loaded from JSON file.
    bills : list
        List of bills loaded from JSON file.
    tenants_blacklist : list
        List of blacklisted tenant entries loaded from JSON file.
    apartment_events : list
        List of apartment events loaded from JSON file.

    Example:
    -------
    >>> parameters = Parameters()
    >>> manager = Manager(parameters)
    >>> annual_balance = manager.get_annual_balance(2023)

    """

    def __init__(self, parameters: Parameters) -> None:
        """Initialize the Manager with configuration parameters and load data.

        Args:
        ----
        parameters : Parameters
            Configuration parameters for the apartment management system.

        Example:
        -------
        >>> parameters = Parameters(
        ...     apartments_json_path="data/apartments.json",
        ...     tenants_json_path="data/tenants.json"
        ... )
        >>> manager = Manager(parameters)

        """
        self.parameters = parameters

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
        self.tenants_blacklist = []
        self.apartment_events = []

        self.load_data()

    def load_data(self) -> None:
        """Load data from JSON files specified in the parameters.

        This method loads apartments, tenants, transfers, bills, and tenants blacklist
        from their respective JSON files. Called automatically during initialization.

        Example:
        -------
        >>> parameters = Parameters()
        >>> manager = Manager(parameters)
        >>> len(manager.apartments) > 0
        True

        """
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)
        self.tenants_blacklist = TenantBlacklistEntry.from_json_file(
            self.parameters.tenants_blacklist_json_path,
        )

    def load_additional_data(self) -> None:
        """Load additional data such as apartment events from JSON files.

        This method is used to load supplementary data that may not be required
        for basic operations.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> manager.load_additional_data()
        >>> len(manager.apartment_events) >= 0
        True

        """
        self.apartment_events = ApartmentEvent.from_json_file(
            self.parameters.apartment_events_json_path,
        )

    def generate_apartment_events_report(
        self,
        apartment_key: str,
        only_unsolved: bool = True,
    ) -> list[ApartmentEvent]:
        """Generate a report of apartment events for a given apartment key.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.
        only_unsolved : bool, optional
            If True, return only unsolved events. Default is True.

        Returns:
        -------
        List[ApartmentEvent]
            List of apartment events matching the criteria.

        Raises:
        ------
        ValueError
            If the apartment key does not exist.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> manager.load_additional_data()
        >>> events = manager.generate_apartment_events_report("apt_001")
        >>> all(event.apartment == "apt_001" for event in events)
        True

        """
        if apartment_key not in self.apartments:
            raise ValueError("Apartment key does not exist")
        return [
            event
            for event in self.apartment_events
            if event.apartment == apartment_key
            and (not event.solved or not only_unsolved)
        ]

    def check_tenants_apartment_keys(self) -> bool:
        """Check if all tenants have valid apartment keys that exist in the apartments data.

        Returns:
        -------
        bool
            True if all tenants have valid apartment keys, False otherwise.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> manager.check_tenants_apartment_keys()
        True

        """
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True

    def get_apartment(self, apartment_key: str) -> Apartment | None:
        """Get an apartment by its key.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.

        Returns:
        -------
        Apartment | None
            The apartment instance if found, None otherwise.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> apartment = manager.get_apartment("apt_001")
        >>> apartment.key if apartment else None
        'apt_001'

        """
        return self.apartments.get(apartment_key, None)

    def get_apartment_costs(
        self,
        apartment_key: str,
        year: int | None = None,
        month: int | None = None,
    ) -> float | None:
        """Calculate the total costs for a given apartment, optionally filtered by year/month.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.
        year : int | None, optional
            The year to filter by. If None, all years are included.
        month : int | None, optional
            The month to filter by (1-12). If None, all months are included.

        Returns:
        -------
        float | None
            Total costs in PLN, or None if the apartment key does not exist.

        Raises:
        ------
        ValueError
            If month is not between 1 and 12.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> costs = manager.get_apartment_costs("apt_001", year=2023, month=1)
        >>> costs is not None
        True

        """
        if month is not None and (month < 1 or month > 12):
            raise ValueError("Month must be between 1 and 12")
        if apartment_key not in self.apartments:
            return None
        total_cost = 0.0
        for bill in self.bills:
            if (
                bill.apartment == apartment_key
                and (year is None or bill.settlement_year == year)
                and (month is None or bill.settlement_month == month)
            ):
                total_cost += bill.amount_pln
        return total_cost

    def get_settlement(
        self,
        apartment_key: str,
        year: int,
        month: int,
    ) -> ApartmentSettlement | None:
        """Get the apartment settlement for a given apartment key, year, and month.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.
        year : int
            The year for the settlement.
        month : int
            The month for the settlement (1-12).

        Returns:
        -------
        ApartmentSettlement | None
            The apartment settlement instance, or None if the apartment key does not exist.

        Raises:
        ------
        ValueError
            If month is not between 1 and 12.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> settlement = manager.get_settlement("apt_001", 2023, 1)
        >>> settlement.month if settlement else None
        1

        """
        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12")
        if apartment_key not in self.apartments:
            return None
        total_cost = self.get_apartment_costs(apartment_key, year, month)
        if total_cost is None:
            return None

        return ApartmentSettlement(
            key=f"{apartment_key}-{year}-{month}",
            apartment=apartment_key,
            year=year,
            month=month,
            total_due_pln=total_cost,
        )

    def create_tenants_settlements(
        self,
        apartment_settlement: ApartmentSettlement,
    ) -> list[TenantSettlement] | None:
        """Create tenant settlements based on the apartment settlement.

        This method distributes the apartment's total costs equally among all tenants
        residing in the apartment.

        Args:
        ----
        apartment_settlement : ApartmentSettlement
            The apartment settlement to base tenant settlements on.

        Returns:
        -------
        List[TenantSettlement] | None
            List of tenant settlement instances, empty list if no tenants in apartment,
            or None if the apartment does not exist.

        Raises:
        ------
        ValueError
            If month in apartment_settlement is not between 1 and 12.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> apt_settlement = manager.get_settlement("apt_001", 2023, 1)
        >>> if apt_settlement:
        ...     tenant_settlements = manager.create_tenants_settlements(apt_settlement)
        ...     all(ts.year == 2023 for ts in tenant_settlements)
        True

        """
        if apartment_settlement.month < 1 or apartment_settlement.month > 12:
            raise ValueError("Month must be between 1 and 12")
        if apartment_settlement.apartment not in self.apartments:
            return None
        tenants_in_apartment = [
            tenant
            for tenant in self.tenants.values()
            if tenant.apartment == apartment_settlement.apartment
        ]
        if not tenants_in_apartment:
            return []

        return [
            TenantSettlement(
                tenant=tenant.name,
                apartment_settlement=apartment_settlement.key,
                month=apartment_settlement.month,
                year=apartment_settlement.year,
                total_due_pln=apartment_settlement.total_due_pln
                / len(tenants_in_apartment),
            )
            for tenant in tenants_in_apartment
        ]

    def get_debtors(self, apartment_key: str, year: int, month: int) -> list[str]:
        """Get a list of tenant names (debtors) for a given apartment key, year, and month.

        A debtor is a tenant who has not paid the full amount due for the specified period.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.
        year : int
            The year for the settlement.
        month : int
            The month for the settlement (1-12).

        Returns:
        -------
        List[str]
            List of tenant names who are debtors for the specified period.

        Raises:
        ------
        ValueError
            If month is not between 1 and 12.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> debtors = manager.get_debtors("apt_001", 2023, 1)
        >>> isinstance(debtors, list)
        True

        """
        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12")
        output = []
        settlement = self.get_settlement(apartment_key, year, month)
        tenant_settlements = self.create_tenants_settlements(settlement)

        for tenant_settlement in tenant_settlements:
            tenant_transfers = [
                transfer
                for transfer in self.transfers
                if self.tenants[transfer.tenant].name == tenant_settlement.tenant
                and transfer.settlement_year == year
                and transfer.settlement_month == month
            ]
            total_paid = sum(
                transfer.amount_pln
                for transfer in tenant_transfers
                if transfer.settlement_year == year
                and transfer.settlement_month == month
            )
            if total_paid < tenant_settlement.total_due_pln:
                output.append(tenant_settlement.tenant)
        return output

    def calculate_tax(self, year: int, month: int, tax_rate: float) -> float:
        """Calculate the tax amount based on the total income from transfers.

        Args:
        ----
        year : int
            The year for which to calculate the tax.
        month : int
            The month for which to calculate the tax (1-12).
        tax_rate : float
            The tax rate as a decimal (e.g., 0.19 for 19%).

        Returns:
        -------
        float
            The calculated tax amount in PLN, rounded to the nearest integer.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> tax = manager.calculate_tax(2023, 1, 0.19)
        >>> tax >= 0
        True

        """
        total_income = sum(
            transfer.amount_pln
            for transfer in self.transfers
            if transfer.settlement_year == year and transfer.settlement_month == month
        )
        return round(total_income * tax_rate, 0)

    def check_deposits(self) -> float:
        """Check if the total deposits from tenants cover the total due amounts.

        Returns:
        -------
        float
            The difference between total deposits received and total deposits due.
            Positive value means more deposits received than due, negative means shortfall.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> balance = manager.check_deposits()
        >>> isinstance(balance, float)
        True

        """
        total_deposits = 0.0
        total_due = 0.0
        for tenant in self.tenants.values():
            total_deposits += sum(
                transfer.amount_pln
                for transfer in self.transfers
                if self.tenants[transfer.tenant].name == tenant.name
                and transfer.type == "deposit"
            )
            total_due += tenant.deposit_pln

        return total_deposits - total_due

    def get_annual_balance(self, year: int) -> float:
        """Calculate the annual balance for a given year based on transfers and bills.

        Args:
        ----
        year : int
            The year for which to calculate the balance.

        Returns:
        -------
        float
            The annual balance (total income minus total expenses) in PLN.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> balance = manager.get_annual_balance(2023)
        >>> isinstance(balance, float)
        True

        """
        total_income = sum(
            transfer.amount_pln
            for transfer in self.transfers
            if transfer.settlement_year == year
        )
        total_due = sum(
            bill.amount_pln for bill in self.bills if bill.settlement_year == year
        )
        return total_income - total_due

    def has_any_bills(self, apartment_key: str, year: int, month: int) -> bool:
        """Check if there are any bills for a given apartment key, year, and month.

        Args:
        ----
        apartment_key : str
            The unique identifier of the apartment.
        year : int
            The year to check for bills.
        month : int
            The month to check for bills (1-12).

        Returns:
        -------
        bool
            True if there are any bills for the specified parameters, False otherwise.

        Raises:
        ------
        ValueError
            If month is not between 1 and 12 or if apartment key does not exist.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> has_bills = manager.has_any_bills("apt_001", 2023, 1)
        >>> isinstance(has_bills, bool)
        True

        """
        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12")
        if apartment_key not in self.apartments:
            raise ValueError("Apartment key does not exist")
        return any(
            bill
            for bill in self.bills
            if bill.apartment == apartment_key
            and bill.settlement_year == year
            and bill.settlement_month == month
        )

    def check_transfers_amount_range(self) -> bool:
        """Check if all transfers have amounts within the specified range in parameters.

        Returns:
        -------
        bool
            True if all transfers are within the allowed range, False otherwise.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> valid = manager.check_transfers_amount_range()
        >>> isinstance(valid, bool)
        True

        """
        for transfer in self.transfers:
            if (
                transfer.amount_pln > self.parameters.max_transfer_pln
                or transfer.amount_pln < -self.parameters.max_refund_pln
            ):
                return False
        return True

    def check_tenant_blacklist(self, tenant_name: str) -> bool:
        """Check if a tenant is in the blacklist.

        Args:
        ----
        tenant_name : str
            Name of the tenant to check.

        Returns:
        -------
        bool
            True if the tenant is in the blacklist, False otherwise.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> is_blacklisted = manager.check_tenant_blacklist("John Doe")
        >>> isinstance(is_blacklisted, bool)
        True

        """
        return any(
            entry for entry in self.tenants_blacklist if entry.tenant == tenant_name
        )

    def check_transfers_tenant(self) -> bool:
        """Check if all transfers are associated with valid tenants and their agreement dates.

        This method verifies that:
        1. All transfers reference existing tenants.
        2. The settlement year of each transfer falls within the tenant's agreement period.

        Returns:
        -------
        bool
            True if all transfers are valid, False otherwise.

        Example:
        -------
        >>> manager = Manager(Parameters())
        >>> valid = manager.check_transfers_tenant()
        >>> isinstance(valid, bool)
        True

        """
        for transfer in self.transfers:
            if transfer.tenant not in self.tenants:
                return False
            if (
                transfer.settlement_year is not None
                and transfer.settlement_month is not None
            ):
                agreement_from = self.tenants[transfer.tenant].date_agreement_from
                agreement_from = datetime.strptime(agreement_from, "%Y-%m-%d").date()
                agreement_to = self.tenants[transfer.tenant].date_agreement_to
                agreement_to = datetime.strptime(agreement_to, "%Y-%m-%d").date()
                if (transfer.settlement_year < agreement_from.year) or (
                    transfer.settlement_year > agreement_to.year
                ):
                    return False

        return True
