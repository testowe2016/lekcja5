from src.models import Apartment
from src.manager import Manager
from src.models import Parameters
from src.models import ApartmentSettlement
from src.models import TenantSettlement

def test_load_data():
    parameters = Parameters()
    manager = Manager(parameters)
    assert isinstance(manager.apartments, dict)
    assert isinstance(manager.tenants, dict)
    assert isinstance(manager.transfers, list)
    assert isinstance(manager.bills, list)

    for apartment_key, apartment in manager.apartments.items():
        assert isinstance(apartment, Apartment)
        assert apartment.key == apartment_key

def test_tenants_in_manager():
    parameters = Parameters()
    manager = Manager(parameters)
    assert len(manager.tenants) > 0
    names = [tenant.name for tenant in manager.tenants.values()]
    for tenant in ['Jan Nowak', 'Adam Kowalski', 'Ewa Adamska']:
        assert tenant in names

def test_if_tenants_have_valid_apartment_keys():
    parameters = Parameters()
    manager = Manager(parameters)
    assert manager.check_tenants_apartment_keys() == True

    manager.tenants['tenant-1'].apartment = 'invalid-key'
    assert manager.check_tenants_apartment_keys() == False
    
def test_apartment_bills():
    parameters = Parameters()
    manager = Manager(parameters)
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 2) == 0.0
    assert manager.get_apartment_costs('apart-niepolanka', 2025, 1) == None
    
def test_create_apartment_settlement():
    parameters = Parameters()
    manager = Manager(parameters)
    
    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    
    assert settlement is not None
    assert settlement.apartment == 'apart-polanka'
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_due_pln == 910.0 
    

    empty_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 2)
    
    assert empty_settlement is not None
    assert empty_settlement.total_bills_pln == 0.0
    assert empty_settlement.total_due_pln == 0.0
    assert empty_settlement.total_rent_pln == 0.0

def test_create_tenant_settlements():
    # parameters = Parameters()
    manager = Manager(Parameters()) 

    rozliczenie_m = manager.create_apartment_settlement('apart-polanka', 2025, 1)

    rozliczenia_3 = manager.create_tenant_settlements(rozliczenie_m)
    
    assert len(rozliczenia_3) == 3
    assert rozliczenia_3[0].bills_pln == 910.0 / 3
    assert rozliczenia_3[1].bills_pln == 910.0 / 3
    assert rozliczenia_3[2].bills_pln == 910.0 / 3
    assert rozliczenia_3[0].total_due_pln == 910.0 / 3

    manager.tenants = {'tenant-1': manager.tenants['tenant-1']}
    rozliczenia_1 = manager.create_tenant_settlements(rozliczenie_m)
    
    assert len(rozliczenia_1) == 1
    assert rozliczenia_1[0].tenant == 'Jan Nowak'
    assert rozliczenia_1[0].bills_pln == 910.0
    assert rozliczenia_1[0].total_due_pln == 910.0

    manager.tenants = {}
    rozliczenia_0 = manager.create_tenant_settlements(rozliczenie_m)
    
    assert len(rozliczenia_0) == 0
    assert isinstance(rozliczenia_0, list)
