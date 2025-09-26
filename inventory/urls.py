# inventory/urls.py

from django.urls import path
from .views import (
    DashboardView,
    EquipmentListView,
    EquipmentDetailView,
    EquipmentCreateView,
    EquipmentUpdateView,
    EquipmentDeleteView,
    PartListView,
    PartCreateView,
    PartUpdateView, # <-- IMPORT
    PartDeleteView, # <-- IMPORT
    MaintenanceRecordCreateView,
    PreventiveMaintenanceListView,
    MaintenanceRecordListView,  # <-- 1. MAKE SURE THIS IMPORT IS HERE
    FailureAnalysisView,
    MaintenanceRecordUpdateView,
    MaintenanceRecordDeleteView,
    PreventiveMaintenanceCreateView, # <-- IMPORT
    PreventiveMaintenanceUpdateView, # <-- IMPORT
    PreventiveMaintenanceDeleteView, # <-- IMPORT
    complete_pm_view,                # <-- IMPORT 
    PartUsageAnalysisView, # <-- IMPORT THIS
    PredictiveAnalysisView, # <-- IMPORT
    CostAnalysisView, # <-- IMPORT
    SolutionFinderView, # <-- IMPORT


)

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),

    # Equipment URLs
    path('equipment/', EquipmentListView.as_view(), name='equipment-list'),
    path('equipment/<int:pk>/', EquipmentDetailView.as_view(), name='equipment-detail'),
    path('equipment/new/', EquipmentCreateView.as_view(), name='equipment-create'),
    path('equipment/<int:pk>/edit/', EquipmentUpdateView.as_view(), name='equipment-update'),
    path('equipment/<int:pk>/delete/', EquipmentDeleteView.as_view(), name='equipment-delete'),

    # Part URLs
    path('parts/', PartListView.as_view(), name='part-list'),
    path('parts/new/', PartCreateView.as_view(), name='part-create'),
    
    # Maintenance URLs
    # --- 2. MAKE SURE THIS LINE IS HERE ---
    path('maintenance/', MaintenanceRecordListView.as_view(), name='maintenance-list'), 
    
    path('maintenance/new/', MaintenanceRecordCreateView.as_view(), name='maintenance-create'),

    path('maintenance/<int:pk>/edit/', MaintenanceRecordUpdateView.as_view(), name='maintenance-update'),
    path('maintenance/<int:pk>/delete/', MaintenanceRecordDeleteView.as_view(), name='maintenance-delete'),
    path('parts/', PartListView.as_view(), name='part-list'),
    path('parts/new/', PartCreateView.as_view(), name='part-create'),
    # --- ADD THESE TWO LINES ---
    path('parts/<int:pk>/edit/', PartUpdateView.as_view(), name='part-update'),
    path('parts/<int:pk>/delete/', PartDeleteView.as_view(), name='part-delete'),
    # Preventive Maintenance URLs
    path('pm/', PreventiveMaintenanceListView.as_view(), name='pm-list'),
    
    
    path('pm/', PreventiveMaintenanceListView.as_view(), name='pm-list'),
    # --- ADD THESE NEW LINES ---
    path('pm/new/', PreventiveMaintenanceCreateView.as_view(), name='pm-create'),
    path('pm/<int:pk>/edit/', PreventiveMaintenanceUpdateView.as_view(), name='pm-update'),
    path('pm/<int:pk>/delete/', PreventiveMaintenanceDeleteView.as_view(), name='pm-delete'),
    path('pm/<int:pk>/complete/', complete_pm_view, name='pm-complete'),
    path('analysis/parts/', PartUsageAnalysisView.as_view(), name='part-usage-analysis'),
    path('analysis/', FailureAnalysisView.as_view(), name='failure-analysis'),
    path('analysis/predictive/', PredictiveAnalysisView.as_view(), name='predictive-analysis'),
    path('analysis/cost/', CostAnalysisView.as_view(), name='cost-analysis'),
    path('solutions/', SolutionFinderView.as_view(), name='solution-finder'),



]