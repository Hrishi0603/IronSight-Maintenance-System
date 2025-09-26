# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone # <-- THIS IS THE CRITICAL FIX


class EquipmentCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Equipment Categories"

    def __str__(self):
        return self.name

class Equipment(models.Model):
    name = models.CharField(max_length=200)
    equipment_id = models.CharField(max_length=50, unique=True, help_text="Unique identifier for the equipment (e.g., asset tag)")
    category = models.ForeignKey(EquipmentCategory, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=100)
    manufacturer = models.CharField(max_length=100, blank=True)
    model_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True, unique=True, null=True)
    installation_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True, help_text="Is the equipment currently in service?")

    def __str__(self):
        return f"{self.name} ({self.equipment_id})"

    def get_absolute_url(self):
        return reverse('equipment-detail', kwargs={'pk': self.pk})

class Part(models.Model):
    item_code = models.CharField(max_length=50, unique=True, help_text="Unique code for the part")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5, help_text="Get an alert when stock falls to this level")
    supplier = models.CharField(max_length=150, blank=True)
    compatible_equipment = models.ManyToManyField(Equipment, blank=True, related_name='parts_list')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Price per unit")


    def __str__(self):
        return f"{self.name} ({self.item_code})"

class MaintenanceRecord(models.Model):
    MAINTENANCE_TYPE_CHOICES = (
        ('Preventive', 'Preventive'),
        ('Corrective', 'Corrective'),
        ('Emergency', 'Emergency'),
    )
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='maintenance_records')
    technicians = models.ManyToManyField(User, blank=True, verbose_name="Internal Technicians")
    external_technicians = models.CharField(
        max_length=255, 
        blank=True, 
        help_text="e.g., Name, Company"
    )
    
    maintenance_type = models.CharField(max_length=50, choices=MAINTENANCE_TYPE_CHOICES)
    problem_description = models.TextField(help_text="Describe the issue or reason for maintenance.")
    corrective_action = models.TextField(help_text="Describe the work that was performed.")
    # date_performed = models.DateTimeField(auto_now_add=True)
    date_performed = models.DateTimeField(default=timezone.now)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Total cost of parts used for this job")


    notes = models.TextField(blank=True)
    parts_used = models.ManyToManyField(Part, through='PartUsage', blank=True)

    def __str__(self):
        return f"{self.maintenance_type} on {self.equipment.name} at {self.date_performed.strftime('%Y-%m-%d')}"

class PartUsage(models.Model):
    maintenance_record = models.ForeignKey(MaintenanceRecord, on_delete=models.CASCADE)
    part = models.ForeignKey(Part, on_delete=models.CASCADE)
    quantity_used = models.PositiveIntegerField()

    class Meta:
        unique_together = ('maintenance_record', 'part')

class PreventiveMaintenance(models.Model):
    FREQUENCY_CHOICES = (
        ('Weekly', 'Weekly'),
        ('Monthly', 'Monthly'),
        ('Quarterly', 'Quarterly'),
        ('Annually', 'Annually'),
    )
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='pm_schedules')
    task_description = models.CharField(max_length=255)
    frequency = models.CharField(max_length=50, choices=FREQUENCY_CHOICES)
    next_due_date = models.DateField()
    last_completed_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"PM for {self.equipment.name}: {self.task_description}"
    

class EquipmentAttribute(models.Model):
    equipment = models.ForeignKey(Equipment, related_name='custom_attributes', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, help_text="e.g., Voltage, Weight, Color")
    value = models.CharField(max_length=255, help_text="e.g., 240V, 50kg, Blue")

    class Meta:
        # Ensures you can't have two attributes with the same name for the same piece of equipment
        unique_together = ('equipment', 'name')

    def __str__(self):
        return f"{self.name}: {self.value}"