from src.models import Apartment, Bill, Parameters, Tenant, Transfer, ApartmentSettlement, TenantSettlement


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True
    
    def get_apartment_costs(self, apartment_key, year = None, month = None):
        if apartment_key not in self.apartments:
            return None
        lacznie = 0
        for bill in self.bills: 
            if month != bill.settlement_month and month != None:
                continue
            if apartment_key != bill.apartment:
                continue
            if year != bill.settlement_year and year != None:
                continue
            lacznie += bill.amount_pln 
        return lacznie
    
    def create_apartment_settlement(self, apartment_key, year, month):
        bills_sum = self.get_apartment_costs(apartment_key, year, month)
        
        if bills_sum is None:
            return None
            
        return ApartmentSettlement(
            apartment=apartment_key, 
            month=month,
            year=year, 
            total_rent_pln=0.0, 
            total_bills_pln=bills_sum, 
            total_due_pln=bills_sum
        )
    
    def create_tenant_settlements(self, rozliczenie_m):
        najemcy = [n for n in self.tenants.values() if n.apartment == rozliczenie_m.apartment]
        
        if not najemcy:
            return []
            
        rachunki_na_osobe = rozliczenie_m.total_bills_pln / len(najemcy)
        
        return [
            TenantSettlement(
                tenant=najemca.name, 
                apartment_settlement=rozliczenie_m.apartment,
                month=rozliczenie_m.month,
                year=rozliczenie_m.year,
                rent_pln=0.0, 
                bills_pln=rachunki_na_osobe,
                total_due_pln=rachunki_na_osobe, 
                balance_pln=0.0
            ) for najemca in najemcy
        ]