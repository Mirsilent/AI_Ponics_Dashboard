from django.urls import path
from .views import ( 
    UserRegistrationView, 
    UserLoginView,
    FarmListCreateView, 
    FarmRetrieveUpdateDeleteView,
    DeviceListCreateView,
    DosingSystemDataView,
    MonitoringSystemDataView,
    ConventionalSystemDataView,
    ControlPanelDataView,
    ControlPanelListCreateView,
    MonitoringSystemListCreateView,
    ConventionalSystemListCreateView,
    DozingSystemListCreateView,
    TodoListCreateView,
    TokenRefreshView,
    TransactionDetailView,
    TransactionListCreateView,
    PlanDetailView,
    PlanListCreateView,
    TeamDetailView,
    TeamListCreateView,
    # OwnerDetailView,
    # OwnerListCreateView,
    TeamMemberDetailView,
    TeamMemberListCreateView,
    InviteMemberView,
    UpdateMemberRoleView,
    FarmDevicesView, 
    DeviceDetailView,
    UserFarmListView,
    TeamCreateView,
    TeamManagersView
    )


urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('register/<int:user_id>/', UserRegistrationView.as_view(), name='register_update'),  # for updating an existing user
    path('login/', UserLoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('create-farms/', FarmListCreateView.as_view(), name='farm-registration'),
    path('farms/<int:pk>/', FarmRetrieveUpdateDeleteView.as_view(), name='farm-detail'),
    path('farms/<int:farm_id>/devices/', FarmDevicesView.as_view(), name='farm-devices'),
    path('device/', DeviceListCreateView.as_view(), name='device-registration'),
    path('todos/', TodoListCreateView.as_view(), name='todo-list-create'),
    #send data
    path('dosing-system-data/', DosingSystemDataView.as_view(), name='dosing-data'),
    path('monitoring-system-data/', MonitoringSystemDataView.as_view(), name='monitoring-data'),
    path('conventional-system-data/', ConventionalSystemDataView.as_view(), name='conventional-data'),
    path('control-panel-data/', ControlPanelDataView.as_view(), name='control-panel'),
    #get data
    path('farm/<int:farm_id>/device/<int:id>/', DeviceDetailView.as_view(), name='device-detail'),
    path('farm/my-farms/', UserFarmListView.as_view(), name='user-farm-list'),
    path('control-panel/', ControlPanelListCreateView.as_view(), name='control-panel-list-create'),
    path('dosing-system/', DozingSystemListCreateView.as_view(), name='dosing-system-list-create'),
    path('monitoring-system/', MonitoringSystemListCreateView.as_view(), name='monitoring-system-list-create'),
    path('conventional-system/', ConventionalSystemListCreateView.as_view(), name='conventional-system-list-create'),
    # Transaction URLs
    path('transactions/', TransactionListCreateView.as_view(), name='transaction-list-create'),
    path('transactions/<int:pk>/', TransactionDetailView.as_view(), name='transaction-detail'),

    # Team URLs
    path('teams/', TeamCreateView.as_view(), name='team-list-create'),
    path('teams/<int:pk>/', TeamDetailView.as_view(), name='team-detail'),

    # Team Member URLs
    path('teams/<int:team_id>/members/', TeamMemberListCreateView.as_view(), name='team-member-list-create'),
    path('teams/<int:team_id>/members/<int:pk>/', TeamMemberDetailView.as_view(), name='team-member-detail'),
    path('teams/<int:team_id>/invite/', InviteMemberView.as_view(), name='invite-member'),
    path('teams/<int:team_id>/update-role/', UpdateMemberRoleView.as_view(), name='update-member-role'),
    path('teams/team-managers/', TeamManagersView.as_view(), name='team-managers'),

    # Plan URLs
    path('add-plans/', PlanListCreateView.as_view(), name='plan-list-create'),
    path('plans/<int:pk>/', PlanDetailView.as_view(), name='plan-detail'),
]


