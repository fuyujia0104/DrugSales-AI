"""应用业务逻辑服务"""
from app.services.drug_service import get_drug_shelf_life, get_drug_shelf_life_and_desc, get_ai_purchase_suggestion
from app.services.sales_service import (
    remove_test_drugs, 
    complete_drugs_info, 
    update_sales_dates_to_2024, 
    fill_missing_drug_shelf_life_ai,
    create_default_admin,
    create_default_roles
)

__all__ = [
    'get_drug_shelf_life', 
    'get_drug_shelf_life_and_desc', 
    'get_ai_purchase_suggestion',
    'remove_test_drugs', 
    'complete_drugs_info', 
    'update_sales_dates_to_2024', 
    'fill_missing_drug_shelf_life_ai',
    'create_default_admin',
    'create_default_roles'
]
