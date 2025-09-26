# inventory/views.py
from django.shortcuts import render, redirect
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db import models, transaction
from django.db.models import Q, Count, Sum # <-- THIS LINE MUST INCLUDE COUNT
from collections import Counter
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from dateutil.relativedelta import relativedelta
from datetime import date
import re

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

        # --- FAILURE ANALYSIS LOGIC ---
        # 1. Filter out preventive maintenance to focus on breakdowns
        non_preventive_records = [rec for rec in all_records if rec.maintenance_type != 'Preventive']
        
        # 2. Normalize problem descriptions for accurate counting
        normalized_problems = [rec.problem_description.strip().lower() for rec in non_preventive_records]
        
        # 3. Count the occurrences of each unique problem
        problem_counts = Counter(normalized_problems)
        
        # 4. Pass the sorted list of (problem, count) tuples to the template
        context['failure_analysis'] = problem_counts.most_common()

        # We will now always pass the full history to the template,
        # and let JavaScript handle the filtering for a faster user experience.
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


# ... (at the end of the file)

# --- RESTORE THIS VIEW IF IT WAS DELETED ---
class PredictiveAnalysisView(TemplateView):
    template_name = 'inventory/predictive_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        potential_pms = MaintenanceRecord.objects.filter(
            maintenance_type='Corrective'
        ).values(
            'equipment__id', 
            'equipment__name', 
            'problem_description', 
            'corrective_action'
        ).annotate(
            occurrence_count=Count('id')
        ).filter(
            occurrence_count__gt=1
        ).order_by('-occurrence_count')

        suggestions = []
        for item in potential_pms:
            existing_pm_exists = PreventiveMaintenance.objects.filter(
                equipment_id=item['equipment__id'],
                task_description__icontains=item['corrective_action']
            ).exists()
            if not existing_pm_exists:
                suggestions.append(item)

        context['pm_suggestions'] = suggestions
        return context

# --- ENSURE PreventiveMaintenanceCreateView IS CORRECT ---
class PreventiveMaintenanceCreateView(CreateView):
    model = PreventiveMaintenance
    template_name = 'inventory/generic_form.html'
    fields = ['equipment', 'task_description', 'frequency', 'next_due_date']
    success_url = reverse_lazy('pm-list')

    # This method is crucial for the feature to work
    def get_initial(self):
        initial = super().get_initial()
        equipment_id = self.request.GET.get('equipment')
        task_description = self.request.GET.get('task')
        if equipment_id:
            initial['equipment'] = equipment_id
        if task_description:
            initial['task_description'] = task_description
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Add New PM Schedule'
        return context

# --- REPLACE your existing FailureAnalysisView with this ---
class FailureAnalysisView(TemplateView):
    template_name = 'inventory/failure_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # --- Keyword Analysis Logic (always runs) ---
        STOP_WORDS = set(['a', 'an', 'the', 'is', 'was', 'be', 'to', 'of', 'in', 'it', 'and', 'or', 'for', 'on', 'with', 'as', 'by', 'at', 'from'])
        records = MaintenanceRecord.objects.exclude(maintenance_type='Preventive')
        all_words = []
        for desc in records.values_list('problem_description', flat=True):
            words = re.findall(r'\b\w+\b', desc.lower())
            all_words.extend([word for word in words if word not in STOP_WORDS and len(word) > 2])
        keyword_counts = Counter(all_words)
        context['top_keywords'] = keyword_counts.most_common(30)

        # --- Main Analysis Logic ---
        selected_keyword = self.request.GET.get('keyword')
        if selected_keyword:
            # If a keyword is selected, show equipment summary for that keyword
            context['selected_keyword'] = selected_keyword
            filtered_records = records.filter(problem_description__icontains=selected_keyword)
            equipment_summary = filtered_records.values(
                'equipment__id', 'equipment__name'
            ).annotate(
                occurrence_count=Count('id')
            ).order_by('-occurrence_count')
            context['analysis_results'] = equipment_summary
            context['analysis_mode'] = 'keyword' # Tell the template which view we're in
        else:
            # By default, show the top full problem descriptions
            top_failures = records.values(
                'equipment__name', 'equipment__id', 'problem_description'
            ).annotate(
                occurrence_count=Count('id')
            ).order_by('-occurrence_count')[:20]
            context['analysis_results'] = top_failures
            context['analysis_mode'] = 'detail' # Tell the template which view we're in

        return context
    
class PartUsageAnalysisView(TemplateView):
    template_name = 'inventory/part_usage_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # --- DATABASE QUERY ---
        # 1. We start with the PartUsage model, which links parts to maintenance records.
        # 2. .values() groups the data by the part's name and its ID (for linking).
        # 3. .annotate() creates a new field 'total_quantity_used' by summing up the 'quantity_used' for each group.
        # 4. .order_by() sorts the results to show the most used parts first.
        most_used_parts = PartUsage.objects.values(
            'part__name', 'part__id', 'part__item_code'
        ).annotate(
            total_quantity_used=Count('quantity_used')
        ).order_by(
            '-total_quantity_used'
        )[:20] # Get the top 20 most used parts

        context['most_used_parts'] = most_used_parts
        
        return context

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
    

# --- UPDATE PreventiveMaintenanceCreateView ---
class PreventiveMaintenanceCreateView(CreateView):
    model = PreventiveMaintenance
    template_name = 'inventory/generic_form.html'
    fields = ['equipment', 'task_description', 'frequency', 'next_due_date']
    success_url = reverse_lazy('pm-list')

    # Add this method to pre-fill the form
    def get_initial(self):
        initial = super().get_initial()
        equipment_id = self.request.GET.get('equipment')
        task_description = self.request.GET.get('task')
        if equipment_id:
            initial['equipment'] = equipment_id
        if task_description:
            initial['task_description'] = task_description
        return initial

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

# ... (at the end of the file)

# --- NEW: PREDICTIVE ANALYSIS VIEW ---
class PredictiveAnalysisView(TemplateView):
    template_name = 'inventory/predictive_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # --- THE PREDICTIVE QUERY ---
        # Find groups of identical corrective maintenance jobs on the same equipment
        potential_pms = MaintenanceRecord.objects.filter(
            maintenance_type='Corrective'
        ).values(
            'equipment__id', 
            'equipment__name', 
            'problem_description', 
            'corrective_action'
        ).annotate(
            occurrence_count=Count('id')
        ).filter(
            occurrence_count__gt=1 # Only show problems that have happened more than once
        ).order_by('-occurrence_count')

        # Now, for each suggestion, check if a similar PM already exists
        suggestions = []
        for item in potential_pms:
            # Check if a PM schedule with this task already exists for this equipment
            existing_pm_exists = PreventiveMaintenance.objects.filter(
                equipment_id=item['equipment__id'],
                task_description__icontains=item['corrective_action'] # Check if action is in a task
            ).exists()
            
            # Only add it to the suggestion list if a PM does NOT already exist
            if not existing_pm_exists:
                suggestions.append(item)

        context['pm_suggestions'] = suggestions
        return context
    
# ... (at the end of the file)

# --- NEW: KEYWORD-BASED FAILURE ANALYSIS VIEW ---
class ProblemKeywordAnalysisView(TemplateView):
    template_name = 'inventory/problem_keyword_analysis.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Common words to ignore in the analysis
        STOP_WORDS = set([
            'a', 'an', 'the', 'is', 'was', 'be', 'to', 'of', 'in', 'it', 
            'and', 'or', 'for', 'on', 'with', 'as', 'by', 'at', 'from'
        ])

        # Get all non-preventive maintenance records
        records = MaintenanceRecord.objects.exclude(maintenance_type='Preventive')

        # --- Keyword Analysis ---
        all_words = []
        # Use regex to split descriptions into words, removing punctuation
        for desc in records.values_list('problem_description', flat=True):
            words = re.findall(r'\b\w+\b', desc.lower())
            # Add words to the list if they are not stop words and are long enough
            all_words.extend([word for word in words if word not in STOP_WORDS and len(word) > 2])
        
        keyword_counts = Counter(all_words)
        context['top_keywords'] = keyword_counts.most_common(25) # Top 25 keywords

        # --- Filtering by Keyword ---
        selected_keyword = self.request.GET.get('keyword')
        if selected_keyword:
            context['selected_keyword'] = selected_keyword
            # Find all records where the problem description contains the keyword
            filtered_records = records.filter(problem_description__icontains=selected_keyword)
            
            # Group these filtered records by equipment to see which machines are most affected
            equipment_summary = filtered_records.values(
                'equipment__id', 'equipment__name'
            ).annotate(
                keyword_count=Count('id')
            ).order_by('-keyword_count')
            
            context['equipment_summary'] = equipment_summary

        return context
    
class CostAnalysisView(TemplateView):
    template_name = 'inventory/cost_analysis.html'

# In your CostAnalysisView class...

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # --- THIS IS THE CORRECTED QUERY ---
        # 1. Start with MaintenanceRecord, which has the cost data directly.
        # 2. .values() groups the records by the equipment they belong to.
        # 3. .annotate() sums up the 'total_cost' for each of these equipment groups.
        # 4. .order_by() sorts the groups to show the most expensive first.
        # 5. We also select the equipment name and ID so we can use them in the template.
        equipment_costs = MaintenanceRecord.objects.values(
            'equipment__name', 
            'equipment__id'
        ).annotate(
            total_parts_cost=Sum('total_cost')
        ).filter(
            total_parts_cost__gt=0
        ).order_by(
            '-total_parts_cost'
        )

        context['equipment_costs'] = equipment_costs
        return context
    
# ... (at the end of the file)

# --- NEW: SOLUTION FINDER / KNOWLEDGE BASE VIEW ---
class SolutionFinderView(TemplateView):
    template_name = 'inventory/solution_finder.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the search query from the URL
        query = self.request.GET.get('q')
        context['query'] = query

        if query:
            # Find all records where the problem description contains the search query
            relevant_records = MaintenanceRecord.objects.filter(
                problem_description__icontains=query
            ).exclude(maintenance_type='Preventive')

            # --- ANALYSIS ---
            # Now, from those relevant records, count the occurrences of each corrective action
            # We normalize the text for more accurate counting
            normalized_actions = [
                rec.corrective_action.strip().lower() for rec in relevant_records
            ]
            action_counts = Counter(normalized_actions)

            # Pass the sorted list of (action, count) tuples to the template
            context['solutions'] = action_counts.most_common()

        return context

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
