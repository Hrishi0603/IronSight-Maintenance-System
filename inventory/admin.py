from django.contrib import admin
from .models import (
    EquipmentCategory,
    Equipment,
    Part,
    MaintenanceRecord,
    PartUsage,
    PreventiveMaintenance
)

admin.site.register(EquipmentCategory)
admin.site.register(Equipment)
admin.site.register(Part)
admin.site.register(MaintenanceRecord)
admin.site.register(PartUsage)
admin.site.register(PreventiveMaintenance)

# Register your models here.
