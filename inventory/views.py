# inventory/views.py
from django.shortcuts import render, redirect
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db import models, transaction
from django.db.models import Q, Count # <-- THIS LINE MUST INCLUDE COUNT
from collections import Counter
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from dateutil.relativedelta import relativedelta
from datetime import date


from .models import (
    Equipment, Part, MaintenanceRecord, PreventiveMaintenance, 
    EquipmentAttribute, PartUsage
)
from .forms import (
    EquipmentForm, EquipmentAttributeFormSet, PartUsageFormSet, 
    MaintenanceRecordForm, PartForm
)

# --- DASHBOARD ---
class DashboardView(TemplateView):
    template_name = 'inventory/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # --- Card 1: Upcoming Preventive Maintenance ---
        today = date.today()
        next_week = today + timedelta(days=7)
        context['upcoming_pms'] = PreventiveMaintenance.objects.filter(
            next_due_date__gte=today,
            next_due_date__lte=next_week
        ).order_by('next_due_date')

        # --- Card 2: Low Stock Parts (we'll keep this one) ---
        context['low_stock_parts'] = Part.objects.filter(stock_quantity__lte=models.F('reorder_level'))

        # --- Card 3: Recent Activity ---
        context['recent_maintenance'] = MaintenanceRecord.objects.order_by('-date_performed')[:5]

        # --- Card 4: Equipment with Most Breakdowns ---
        # We find equipment with the highest count of non-preventive maintenance records
        context['top_problem_equipment'] = Equipment.objects.annotate(
            breakdown_count=Count('maintenance_records', filter=~Q(maintenance_records__maintenance_type='Preventive'))
        ).filter(breakdown_count__gt=0).order_by('-breakdown_count')[:5]

        return context

# --- EQUIPMENT VIEWS ---
class EquipmentListView(ListView):
    model = Equipment
    template_name = 'inventory/equipment_list.html'
    context_object_name = 'equipments'

    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            return Equipment.objects.filter(
                Q(name__icontains=query) | Q(equipment_id__icontains=query) |
                Q(location__icontains=query) | Q(serial_number__icontains=query)
            )
        return Equipment.objects.all()

class EquipmentDetailView(DetailView):
    model = Equipment
    template_name = 'inventory/equipment_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get all records for this equipment, ordered by most recent
        all_records = MaintenanceRecord.objects.filter(
            equipment=self.object
        ).order_by('-date_performed')

        # Perform the failure analysis on non-preventive records
        non_preventive_records = [rec for rec in all_records if rec.maintenance_type != 'Preventive']
        normalized_problems = [rec.problem_description.strip().lower() for rec in non_preventive_records]
        problem_counts = Counter(normalized_problems)
        
        context['failure_analysis'] = problem_counts.most_common()

        # --- CORRECTED FILTERING LOGIC ---
        problem_filter = self.request.GET.get('problem_filter')
        if problem_filter:
            # Use a NEW, UNIQUE variable name: 'display_records'
            context['display_records'] = all_records.filter(problem_description__iexact=problem_filter)
            context['active_filter'] = problem_filter
        else:
            # Also use the NEW variable name here
            context['display_records'] = all_records

        return context
    
class EquipmentCreateView(CreateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'inventory/equipment_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['attributes'] = EquipmentAttributeFormSet(self.request.POST)
        else:
            data['attributes'] = EquipmentAttributeFormSet()
        data['form_title'] = 'Add New Equipment'
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        attributes = context['attributes']
        with transaction.atomic():
            self.object = form.save()
            if attributes.is_valid():
                attributes.instance = self.object
                attributes.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('equipment-detail', kwargs={'pk': self.object.pk})

class EquipmentUpdateView(UpdateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'inventory/equipment_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['attributes'] = EquipmentAttributeFormSet(self.request.POST, instance=self.object)
        else:
            data['attributes'] = EquipmentAttributeFormSet(instance=self.object)
        data['form_title'] = 'Update Equipment'
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        attributes = context['attributes']
        with transaction.atomic():
            self.object = form.save()
            if attributes.is_valid():
                attributes.instance = self.object
                attributes.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('equipment-detail', kwargs={'pk': self.object.pk})

class EquipmentDeleteView(DeleteView):
    model = Equipment
    template_name = 'inventory/equipment_confirm_delete.html'
    success_url = reverse_lazy('equipment-list')

# --- PART VIEWS ---
class PartListView(ListView):
    model = Part
    template_name = 'inventory/part_list.html'
    context_object_name = 'parts'

    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            return Part.objects.filter(Q(item_code__icontains=query) | Q(name__icontains=query))
        return Part.objects.all()

class PartCreateView(CreateView):
    model = Part
    form_class = PartForm # <-- USE THIS
    template_name = 'inventory/generic_form.html'
    success_url = reverse_lazy('part-list')
    # fields = ...  <-- DELETE THIS LINE
    extra_context = {'form_title': 'Add New Part'}

# --- UPDATE PartUpdateView ---
class PartUpdateView(UpdateView):
    model = Part
    form_class = PartForm # <-- USE THIS
    template_name = 'inventory/generic_form.html'
    success_url = reverse_lazy('part-list')
    # fields = ...  <-- DELETE THIS LINE
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Update Part'
        return context
    
# --- NEW: PART DELETE VIEW ---
class PartDeleteView(DeleteView):
    model = Part
    template_name = 'inventory/part_confirm_delete.html' # We'll create this template
    success_url = reverse_lazy('part-list')

# --- MAINTENANCE VIEWS ---
class MaintenanceRecordListView(ListView):
    model = MaintenanceRecord
    template_name = 'inventory/maintenance_record_list.html'
    context_object_name = 'records'
    paginate_by = 20

    def get_queryset(self):
        queryset = MaintenanceRecord.objects.all().order_by('-date_performed')
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(equipment__name__icontains=query) |
                Q(problem_description__icontains=query) |
                Q(corrective_action__icontains=query)
            )
        return queryset

# In views.py, find MaintenanceRecordCreateView and REPLACE it with this

class MaintenanceRecordCreateView(CreateView):
    model = MaintenanceRecord
    form_class = MaintenanceRecordForm # Use our custom form
    template_name = 'inventory/maintenance_record_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['parts_formset'] = PartUsageFormSet(self.request.POST)
        else:
            data['parts_formset'] = PartUsageFormSet()
        data['form_title'] = 'Create Maintenance Record'
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        parts_formset = context['parts_formset']
        
        with transaction.atomic():
            # We must save the main form first to get an ID for the parts to link to
            self.object = form.save()

            if parts_formset.is_valid():
                parts_formset.instance = self.object
                parts_formset.save()
                
                # --- COST CALCULATION & STOCK UPDATE LOGIC ---
                total_cost = 0
                parts_to_update_stock = []
                for form in parts_formset.cleaned_data:
                    if form and not form.get('DELETE', False):
                        part = form['part']
                        quantity_used = form['quantity_used']
                        
                        total_cost += part.price * quantity_used
                        
                        # Prepare part for stock deduction
                        part.stock_quantity -= quantity_used
                        parts_to_update_stock.append(part)
                
                # Update stock for all parts in a single, efficient query
                if parts_to_update_stock:
                    Part.objects.bulk_update(parts_to_update_stock, ['stock_quantity'])

                # Save the final calculated cost to the record
                self.object.total_cost = total_cost
                self.object.save()
            else:
                # This is important: if the parts form is invalid, we must
                # not save anything and show the errors to the user.
                form.add_error(None, "There was an error with the parts used. Please check the entries.")
                return self.form_invalid(form)

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy('equipment-detail', kwargs={'pk': self.object.equipment.pk})
    
# --- PREVENTIVE MAINTENANCE VIEWS ---
class PreventiveMaintenanceListView(ListView):
    model = PreventiveMaintenance
    template_name = 'inventory/pm_list.html'
    context_object_name = 'pm_schedules'


class FailureAnalysisView(TemplateView):
    template_name = 'inventory/failure_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get all non-preventive records from the entire system
        records = MaintenanceRecord.objects.exclude(maintenance_type='Preventive')

        # Normalize and count all problem descriptions
        normalized_problems = [rec.problem_description.strip().lower() for rec in records]
        problem_counts = Counter(normalized_problems)

        # Get the top 15 most common problems across all equipment
        context['top_failures'] = problem_counts.most_common(15)
        return context
    


# --- NEW: MAINTENANCE UPDATE VIEW ---
# In views.py, find MaintenanceRecordUpdateView and REPLACE it with this

class MaintenanceRecordUpdateView(UpdateView):
    model = MaintenanceRecord
    form_class = MaintenanceRecordForm # Use our custom form
    template_name = 'inventory/maintenance_record_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['parts_formset'] = PartUsageFormSet(self.request.POST, instance=self.object)
        else:
            data['parts_formset'] = PartUsageFormSet(instance=self.object)
        data['form_title'] = 'Update Maintenance Record'
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        parts_formset = context['parts_formset']
        
        with transaction.atomic():
            # The main form is already validated, so we can save it.
            self.object = form.save()

            if parts_formset.is_valid():
                parts_formset.instance = self.object
                parts_formset.save()
                
                # After saving, recalculate the cost
                total_cost = 0
                for part_usage in self.object.partusage_set.all():
                    total_cost += part_usage.part.price * part_usage.quantity_used
                
                self.object.total_cost = total_cost
                self.object.save() # Save the final cost
            else:
                # If the parts formset is invalid, re-render the form with errors
                return self.form_invalid(form)

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy('equipment-detail', kwargs={'pk': self.object.equipment.pk})


# --- NEW: MAINTENANCE DELETE VIEW ---
class MaintenanceRecordDeleteView(DeleteView):
    model = MaintenanceRecord
    template_name = 'inventory/maintenance_record_confirm_delete.html' # We'll create this template
    
    def get_success_url(self):
        # Redirect back to the equipment detail page after deletion
        return reverse_lazy('equipment-detail', kwargs={'pk': self.object.equipment.pk})
    

class PreventiveMaintenanceCreateView(CreateView):
    model = PreventiveMaintenance
    template_name = 'inventory/generic_form.html'
    fields = ['equipment', 'task_description', 'frequency', 'next_due_date']
    success_url = reverse_lazy('pm-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Add New PM Schedule'
        return context

class PreventiveMaintenanceUpdateView(UpdateView):
    model = PreventiveMaintenance
    template_name = 'inventory/generic_form.html'
    fields = ['equipment', 'task_description', 'frequency', 'next_due_date']
    success_url = reverse_lazy('pm-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Update PM Schedule'
        return context

class PreventiveMaintenanceDeleteView(DeleteView):
    model = PreventiveMaintenance
    template_name = 'inventory/pm_confirm_delete.html' # We'll create this
    success_url = reverse_lazy('pm-list')


# --- NEW: VIEW TO HANDLE THE "COMPLETE PM" ACTION ---
@login_required
def complete_pm_view(request, pk):
    if request.method == 'POST':
        # 1. Get the PM schedule object
        try:
            pm_schedule = PreventiveMaintenance.objects.get(pk=pk)
        except PreventiveMaintenance.DoesNotExist:
            messages.error(request, "PM schedule not found.")
            return redirect('pm-list')

        # 2. Create a new MaintenanceRecord from this PM
        MaintenanceRecord.objects.create(
            equipment=pm_schedule.equipment,
            maintenance_type='Preventive',
            problem_description=f"PM: {pm_schedule.task_description}",
            corrective_action="Completed as per preventive maintenance schedule.",
            # Note: We are assigning the logged-in user as the primary tech
            # For multiple, they would edit the record later.
        ).technicians.add(request.user)

        # 3. Calculate the next due date and update the schedule
        pm_schedule.last_completed_date = date.today()
        frequency = pm_schedule.frequency
        
        if frequency == 'Weekly':
            pm_schedule.next_due_date += relativedelta(weeks=1)
        elif frequency == 'Monthly':
            pm_schedule.next_due_date += relativedelta(months=1)
        elif frequency == 'Quarterly':
            pm_schedule.next_due_date += relativedelta(months=3)
        elif frequency == 'Annually':
            pm_schedule.next_due_date += relativedelta(years=1)
        
        pm_schedule.save()

        messages.success(request, f"'{pm_schedule.task_description}' for '{pm_schedule.equipment.name}' marked as complete.")
    
    return redirect('pm-list')
