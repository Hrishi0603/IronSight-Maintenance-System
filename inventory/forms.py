# inventory/forms.py

from django import forms
from django.forms import inlineformset_factory
from .models import Equipment, EquipmentAttribute, MaintenanceRecord, PartUsage, Part

# --- FORM FOR THE MAIN EQUIPMENT MODEL ---
class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = '__all__'

# --- FORMSET FOR CUSTOM ATTRIBUTES LINKED TO EQUIPMENT ---
EquipmentAttributeFormSet = inlineformset_factory(
    Equipment,
    EquipmentAttribute,
    fields=('name', 'value'),
    extra=1,
    can_delete=True,
    widgets={
        'name': forms.TextInput(attrs={'class': 'form-control'}),
        'value': forms.TextInput(attrs={'class': 'form-control'}),
    }
)

# --- FORMSET FOR PARTS USED, LINKED TO A MAINTENANCE RECORD ---
PartUsageFormSet = inlineformset_factory(
    MaintenanceRecord,
    PartUsage,
    fields=('part', 'quantity_used'),
    extra=1, # Start with one empty form
    can_delete=True,
    widgets={
        'part': forms.Select(attrs={'class': 'form-select'}),
        'quantity_used': forms.NumberInput(attrs={'class': 'form-control', 'value': 1}),
    }
)

# --- NEW: CUSTOM FORM FOR MAINTENANCE RECORDS ---
class MaintenanceRecordForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRecord
        fields = ['equipment', 'technicians', 'external_technicians', 'maintenance_type', 'problem_description', 'corrective_action', 'notes']

        # This is where we specify the widget
        widgets = {
            'technicians': forms.CheckboxSelectMultiple,
        }

class PartForm(forms.ModelForm):
    class Meta:
        model = Part
        fields = [
            'item_code', 'name', 'description', 'stock_quantity', 
            'reorder_level', 'supplier', 'price', 'compatible_equipment'
        ]

        # Use the checkbox widget for the compatible_equipment field
        widgets = {
            'compatible_equipment': forms.CheckboxSelectMultiple,
        }