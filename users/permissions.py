from rest_framework import permissions
from django.core.exceptions import PermissionDenied
from .models import CustomUser, Farm, Team
from rest_framework.permissions import BasePermission

from rest_framework import permissions
from django.core.exceptions import PermissionDenied
from .models import CustomUser, Farm, Team
from rest_framework.permissions import BasePermission

class IsAdmin(permissions.BasePermission):
    """
    Custom permission to grant access only to users with the role 'admin'.
    """
    def has_permission(self, request, view):
        # Check if 'admin' is in the user's role list
        return request.user.is_authenticated and 'admin' in request.user.role


class IsPremiumUser(permissions.BasePermission):
    """
    Custom permission to only allow premium users to create a team.
    """
    def has_permission(self, request, view):
        allowed_roles = ['premium', 'standard', 'admin']
        user = request.user
        if not any(role in allowed_roles for role in request.user.role) or not user.is_active_subscription:
            raise PermissionDenied("Only premium users with an active subscription can create a team.")
        return True


class IsFarmOwner(permissions.BasePermission):
    """
    Custom permission to ensure the user owns the farm when creating a team.
    """
    def has_permission(self, request, view):
        user = request.user
        farm_id = request.data.get("farm")  # Farm id from the request data
        if farm_id:
            farm = Farm.objects.get(id=farm_id)
            if farm.owner != user:
                raise PermissionDenied("You can only create a team for farms that you own.")
        return True


class IsTeamOwner(permissions.BasePermission):
    """
    Custom permission to allow only team owners to add or manage team members.
    """
    def has_permission(self, request, view):
        team_id = view.kwargs.get('team_id')
        if team_id:
            team = Team.objects.get(id=team_id)
            if request.user != team.owner:
                raise PermissionDenied("Only the team owner can manage team members.")
        return True


class CanInviteMember(permissions.BasePermission):
    """
    Allow inviting new users to the team.
    """
    def has_permission(self, request, view):
        # Check if the user is a premium, standard, or admin with an active subscription
        allowed_roles = ['premium', 'standard', 'admin']
        if not any(role in allowed_roles for role in request.user.role) or not request.user.is_active_subscription:
            raise PermissionDenied("Only premium, standard, or admin users with active subscriptions can invite members.")

        # Check if the team ID is provided in the request and exists
        team_id = view.kwargs.get('team_id')  # Assume `team_id` is passed in the URL
        if not team_id:
            raise PermissionDenied("Team ID is required to invite members.")

        team = Team.objects.filter(id=team_id).first()
        if not team:
            raise PermissionDenied("The team you're trying to invite members to does not exist.")

        # Check if the user is the owner of the team
        if team.owner != request.user:
            raise PermissionDenied("You do not have permission to invite members to this team.")

        return True


class CanAddFarm(BasePermission):
    """
    Custom permission to restrict farm creation based on the user's plan
    and enforce additional farm-specific rules.
    """
    def has_permission(self, request, view):
        user = request.user
        if not user.plan:
            raise PermissionDenied("You do not have a plan assigned.")

        # Fetch user's farms count
        user_farms_count = user.farm_set.count()

        # Check limits based on the plan
        if user.plan.name.lower() == 'free' and user_farms_count >= 1:
            raise PermissionDenied("Free plan allows only 1 farm.")
        elif user.plan.name.lower() == 'standard' and user_farms_count >= 3:
            raise PermissionDenied("Standard plan allows only 3 farms.")
        elif user.plan.name.lower() == 'premium' and user_farms_count >= 5:
            raise PermissionDenied("Premium plan allows only 5 farms.")

        # Check for "open farm" restrictions
        if request.data.get("farm_type") == "open farm" and user.plan.name.lower() != "free":
            raise PermissionDenied("Open farms cannot have a control panel, regardless of the user's plan.")

        return True


class CanAddDevice(BasePermission):
    """
    Custom permission to restrict device creation based on the user's plan.
    """
    def has_permission(self, request, view):
        user = request.user
        farm_id = request.data.get("farm")
        type = request.data.get("device_type")

        # Ensure the farm exists and belongs to the user
        try:
            farm = user.farm_set.get(id=farm_id)
        except Farm.DoesNotExist:
            raise PermissionDenied("Farm does not exist or you do not have permission to access it.")

        # Count devices per category for the farm
        device_counts = {
            "dosing_system": farm.device_set.filter(device_type="dosing").count(),
            "monitoring_system": farm.device_set.filter(device_type="monitoring").count(),
            "conventional_system": farm.device_set.filter(device_type="conventional").count(),
        }

        # Check limits based on the user's plan
        if 'free' in user.plan.name.lower(): 
            if device_counts["dosing_system"] >= 1 or device_counts["monitoring_system"] >= 1 or device_counts["conventional_system"] >= 1:
                raise PermissionDenied("Free plan allows only one device of each type (minimum=0, maximum=1).")
        elif 'standard' in user.plan.name.lower():
            if device_counts["dosing_system"] >= 3 and type == 'dosing':
                raise PermissionDenied("Standard plan can have max 3 dosing systems.")
            if device_counts["monitoring_system"] >= 1 and type == 'monitoring':
                raise PermissionDenied("Farm can have only 1 monitoring system.")
            if device_counts["conventional_system"] >= 3 and type == 'conventional':
                raise PermissionDenied("Standard plan can have max 3 conventional systems.")
        elif 'premium' in user.plan.name.lower():
            if device_counts["dosing_system"] >= 3 and type == 'dosing':
                raise PermissionDenied("Premium plan can have max 3 dosing systems.")
            if device_counts["monitoring_system"] >= 1 and type == 'monitoring':
                raise PermissionDenied("Farm can have only 1 monitoring system.")
            if device_counts["conventional_system"] >= 3 and type == 'conventional':
                raise PermissionDenied("Premium plan can have max 3 conventional systems.")

        return True


class IsManagerOrTeamOwner(BasePermission):
    """
    Custom permission to allow only managers or team owners to manage team members.
    """
    def has_permission(self, request, view):
        team_id = view.kwargs.get('team_id')
        team = Team.objects.filter(id=team_id).first()

        if not team:
            raise PermissionDenied("Team does not exist.")

        if request.user == team.owner:
            return True  # Owners can manage everything

        # Check if the user is a manager of the team
        if any(role == 'manager' for role in team.members.filter(user=request.user).values_list('role', flat=True)):
            return True  # Managers can manage team members

        return False


from rest_framework.permissions import BasePermission

class IsUniqueFarmForTeam(BasePermission):
    """
    Custom permission to ensure only one team can work on a farm.
    """
    message = "A team is already working on this farm. Please choose a different farm."

    def has_permission(self, request, view):
        # Get the farm ID from the request data
        farm_id = request.data.get("farm")
        
        if not farm_id:
            self.message = "Farm ID is required to create a team."
            return False  # Deny permission if farm ID is not provided

        # Check if any existing team is associated with the farm
        if Team.objects.filter(farm_id=farm_id).exists():
            return False  # Deny if a team is already working on the farm

        return True  # Allow if no team is working on the farm

class IsFarmUniqueToTeam(BasePermission):
    """
    Ensure a farm is not already managed by another team.
    """
    message = "One or more farms in the list are already being managed by other teams."

    def has_permission(self, request, view):
        farm_ids = request.data.get("farms", [])
        
        if not farm_ids:
            self.message = "You must provide a list of farms."
            return False

        # Check if any farm is already managed by another team
        for farm_id in farm_ids:
            if Team.objects.filter(farms__id=farm_id).exists():
                return False

        return True

class IsTeamOwnerSameAsFarmOwners(BasePermission):
    """
    Ensure the team owner is the same as the farm owners.
    """
    message = "All farms must have the same owner as the team owner."

    def has_permission(self, request, view):
        user = request.user
        farm_ids = request.data.get("farms", [])
        farms = Farm.objects.filter(id__in=farm_ids)

        # Ensure all farms have the same owner
        for farm in farms:
            if farm.owner != user:
                return False

        return True

class IsTeamOwnerOrManager(BasePermission):
    """
    Allow only the team owner or manager to update a team.
    """
    message = "You must be the owner or manager of this team to update it."

    def has_object_permission(self, request, view, obj):
        return request.user == obj.owner or request.user == obj.manager


class IsTeamOwnerForDelete(BasePermission):
    """
    Allow only the team owner to delete a team.
    """
    message = "Only the owner of the team can delete it."

    def has_object_permission(self, request, view, obj):
        return request.user == obj.owner

