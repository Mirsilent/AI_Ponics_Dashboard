from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CustomUser,Farm,Device,ConventionalSystem,ControlPanel,DosingSystem,MonitoringSystem,Todo
from .serializers import UserRegistrationSerializer, CustomUserSerializer,UserLoginSerializer, FarmSerializer, DeviceSerializer,ConventionalSystemSerializer,ControlPanelSerializer,DozingSystemSerializer,MonitoringSystemSerializer,TodoSerializer
from rest_framework.permissions import IsAuthenticated 
from rest_framework.exceptions import ValidationError


from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import serializers

class UserRegistrationView(APIView):
    def post(self, request, user_id=None):
        if user_id:
            # Update user, but only modify the role
            user = CustomUser.objects.get(id=user_id)

            # Get the new roles from the request data
            new_roles = request.data.get('role', None)
            if new_roles:
                # Ensure new roles is a list if it's a single string
                if isinstance(new_roles, str):
                    new_roles = [new_roles]
                
                # Get the current roles of the user
                current_roles = user.role

                # Combine the current roles with new roles without duplicates
                combined_roles = list(set(current_roles + new_roles))

                # Validate combinations
                if 'team member' in combined_roles:
                    # Check if the user already has a main role and if the new role is allowed
                    if any(role in ['regular', 'standard', 'premium'] for role in current_roles):
                        # If the user has a main role (regular, standard, premium), ensure they add team member
                        if 'team member' not in current_roles:
                            combined_roles.append('team member')
                    else:
                        raise serializers.ValidationError("Invalid role combination for 'team member'.")

                # if any(role in ['regular', 'standard', 'premium'] for role in current_roles):
                #     # If the current role is one of these, the user cannot downgrade to regular from premium
                #     if 'regular' in new_roles and 'premium' in current_roles:
                #         raise serializers.ValidationError("Cannot downgrade from 'premium' to 'regular'.")
                #     if 'team member' in current_roles and 'premium' in new_roles:
                #         raise serializers.ValidationError("Cannot downgrade from 'team member' to 'premium'.")

                # Ensure the updated role is valid and no invalid combinations are present
                if not any(role in ['regular', 'standard', 'premium'] for role in combined_roles):
                    raise serializers.ValidationError("Role must include one of 'regular', 'standard', or 'premium'.")

                # Save the combined roles
                user.role = combined_roles

                # Assign the appropriate plan_id based on the combination of roles
                if 'team member' in user.role:
                    if 'regular' in user.role:
                        user.plan_id = 1
                    elif 'standard' in user.role:
                        user.plan_id = 2
                    elif 'premium' in user.role:
                        user.plan_id = 3
                else:
                    # Assign plan_id based on the primary role (excluding 'team member')
                    primary_role = next((role for role in user.role if role != 'team member'), None)
                    if primary_role == 'regular':
                        user.plan_id = 1
                    elif primary_role == 'standard':
                        user.plan_id = 2
                    elif primary_role == 'premium':
                        user.plan_id = 3

                user.save()
                return Response({'status': 'success', 'user': UserRegistrationSerializer(user).data}, status=status.HTTP_200_OK)
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'status': 'success', 'user': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




# class UserRegistrationView(APIView):
#     def post(self, request, user_id=None):
#         if user_id:
#             # Update user, but only modify the role
#             user = CustomUser.objects.get(id=user_id)

#             # Get the new roles from the request
#             new_roles = request.data.get('role', None)
#             if new_roles:
#                 # Ensure the new roles are in list format and convert to lowercase
#                 if isinstance(new_roles, str):
#                     new_roles = [new_roles]

#                 # Convert all roles to lowercase to maintain uniformity
#                 new_roles = [role.lower() for role in new_roles]

#                 # Append the new roles to the existing roles, avoiding duplicates
#                 user.role = list(set(user.role + new_roles))

#                 # Save the updated user
#                 user.save()

#             return Response({'status': 'success', 'user': UserRegistrationSerializer(user).data}, status=status.HTTP_200_OK)

#         # If user_id is not provided, create a new user
#         serializer = UserRegistrationSerializer(data=request.data)
#         if serializer.is_valid():
#             user = serializer.save()
#             return Response({'status': 'success', 'user': serializer.data}, status=status.HTTP_200_OK)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UserLoginView(generics.GenericAPIView):
#     serializer_class = UserLoginSerializer

#     def post(self, request):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.validated_data
#         refresh = RefreshToken.for_user(user)
#         return Response({
#             'refresh': str(refresh),
#             'access': str(refresh.access_token),
#         })
# views.py
from django.conf import settings
from datetime import datetime, timedelta
from django.utils import timezone

class UserLoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        refresh = RefreshToken.for_user(user)
        
        # Set the tokens as HTTP-only cookies
        response = Response({
            'message': 'Login successful',
            'access': str(refresh.access_token),
            'refresh' : str(RefreshToken.for_user(user))
        })
        response.set_cookie(
            key='access',
            value=str(refresh.access_token),
            httponly=True,
            secure=False,  # Only send cookie over HTTPS
            expires=timezone.now() + timedelta(minutes=15)  # Short-lived access token
        )
        response.set_cookie(
            key='refresh',
            value=str(refresh),
            httponly=True,
            secure=False,
            expires=timezone.now() + timedelta(days=7)  # Longer-lived refresh token
        )
        return response

    
# List Farms / Create Farm
from .permissions import CanAddFarm

class FarmListCreateView(generics.ListCreateAPIView):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer
    permission_classes = [IsAuthenticated, CanAddFarm]  

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


# Retrieve, Update, Delete Farm
class FarmRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Ensure that users can only interact with their own farms
        return Farm.objects.filter(owner=self.request.user)

from rest_framework.views import APIView
class FarmDevicesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, farm_id):
        try:
            # Get the farm
            farm = Farm.objects.get(id=farm_id)

            # Check if the requesting user is the owner of the farm
            if farm.owner != request.user:
                return Response(
                    {"detail": "You do not have permission to access this farm's devices."},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Retrieve devices of the farm
            devices = Device.objects.filter(farm=farm)
            serializer = DeviceSerializer(devices, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Farm.DoesNotExist:
            return Response(
                {"detail": "Farm not found."},
                status=status.HTTP_404_NOT_FOUND
            )

    
# List and Create Device
from .permissions import CanAddDevice

class DeviceListCreateView(generics.ListCreateAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated, CanAddDevice]

    def perform_create(self, serializer):
        # Ensure the farm exists and belongs to the request user
        farm_id = self.request.data.get("farm")
        try:
            farm = Farm.objects.get(id=farm_id, owner=self.request.user)
        except Farm.DoesNotExist:
            raise ValidationError({"farm": "Farm does not exist or you do not have permission to access it."})
        
        # Save the device with the related farm and the request user as the owner
        print(self.request.user)
        serializer.save(farm=farm, owner=self.request.user)



# Retrieve, Update, Delete Device
class DeviceRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import DosingSystemDataSerializer,TodoSerializer
from .utils import parse_and_save_dosing_data,parse_and_save_monitoring_data,parse_and_save_conventional_data

class DosingSystemDataView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        data_string = request.data.get('data_string')

        if not data_string:
            return Response({"error": "No data string provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Parse the string to extract IMEI/API key
            components = data_string.split('$')
            if len(components) < 1:
                raise ValueError("Invalid data string format")
            
            imei_or_apikey = components[0]

            # Check if the device exists and belongs to a farm owned by the user
            try:
                device = Device.objects.get(imei_or_api_key=imei_or_apikey)
                farm = device.farm  # Assuming the `Device` model has a `farm` ForeignKey
            except Device.DoesNotExist:
                return Response({"error": "Device not found"}, status=status.HTTP_404_NOT_FOUND)

            # Check ownership of the farm
            if farm.owner != request.user:
                return Response(
                    {"error": "You do not have permission to send data for this device"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            # Check if the device type is 'dosing'
            if device.device_type != 'dosing':
                return Response(
                    {"error": "The device in the request is not a dosing device"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Parse the data and save it
            dosing_data = parse_and_save_dosing_data(data_string)

            # Serialize and return the saved data
            serializer = DosingSystemDataSerializer(dosing_data)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .serializers import MonitoringSystemSerializer

class MonitoringSystemDataView(APIView):
    permission_classes = [IsAuthenticated]  # Protect the endpoint

    def post(self, request):
        data_string = request.data.get('data_string')

        if not data_string:
            return Response({"error": "No data string provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Parse the string to extract IMEI/API key
            components = data_string.split('$')
            if len(components) < 1:
                raise ValueError("Invalid data string format")
            
            imei_or_apikey = components[0]

            # Check if the device exists and belongs to a farm owned by the user
            try:
                device = Device.objects.get(imei_or_api_key=imei_or_apikey)
                farm = device.farm  # Assuming the `Device` model has a `farm` ForeignKey
            except Device.DoesNotExist:
                return Response({"error": "Device not found"}, status=status.HTTP_404_NOT_FOUND)

            # Check ownership of the farm
            if farm.owner != request.user:
                return Response(
                    {"error": "You do not have permission to send data for this device"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            # Check if the device type is 'monitoring'
            if device.device_type != 'monitoring':
                return Response(
                    {"error": "The device in the request is not a monitoring device"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Call the parse_and_save_monitoring_data function to handle the parsing
            monitoring_data = parse_and_save_monitoring_data(data_string, request.user)

            # Use the serializer to return the saved data
            serializer = MonitoringSystemSerializer(monitoring_data)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ConventionalSystemDataView(APIView):
    permission_classes = [IsAuthenticated]  # Protect the endpoint

    def post(self, request):
        data_string = request.data.get('data_string')

        if not data_string:
            return Response({"error": "No data string provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
             # Parse the string to extract IMEI/API key
            components = data_string.split('$')
            if len(components) < 1:
                raise ValueError("Invalid data string format")
            
            imei_or_apikey = components[0]

            # Check if the device exists and belongs to a farm owned by the user
            try:
                device = Device.objects.get(imei_or_api_key=imei_or_apikey)
                farm = device.farm  # Assuming the `Device` model has a `farm` ForeignKey
            except Device.DoesNotExist:
                return Response({"error": "Device not found"}, status=status.HTTP_404_NOT_FOUND)

            # Check ownership of the farm
            if farm.owner != request.user:
                return Response(
                    {"error": "You do not have permission to send data for this device"},
                    status=status.HTTP_403_FORBIDDEN,
                )
             # Check if the device type is 'conventional'
            if device.device_type != 'conventional':
                return Response(
                    {"error": "The device in the request is not a conventional device"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Call the parse_and_save_monitoring_data function to handle the parsing
            conventional_data = parse_and_save_conventional_data(data_string, request.user)

            # Use the serializer to return the saved data
            serializer = ConventionalSystemSerializer(conventional_data)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        

from .utils import parse_and_save_control_panel_data  # We'll define this function next

class ControlPanelDataView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data_string = request.data.get('data_string')

        if not data_string:
            return Response({"error": "No data string provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Call the parse_and_save_control_panel_data function to handle the parsing
            control_panel_data = parse_and_save_control_panel_data(data_string, request.user)

            # Serialize the data to return it as a response
            serializer = ControlPanelSerializer(control_panel_data)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ControlPanelListCreateView(generics.ListCreateAPIView):
    queryset = ControlPanel.objects.all()
    serializer_class = ControlPanelSerializer

class DozingSystemListCreateView(generics.ListCreateAPIView):
    queryset = DosingSystem.objects.all()
    serializer_class = DozingSystemSerializer

class MonitoringSystemListCreateView(generics.ListCreateAPIView):
    queryset = MonitoringSystem.objects.all()
    serializer_class = MonitoringSystemSerializer

class ConventionalSystemListCreateView(generics.ListCreateAPIView):
    queryset = ConventionalSystem.objects.all()
    serializer_class = ConventionalSystemSerializer

class TodoListCreateView(generics.ListCreateAPIView):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

# views.py
from rest_framework_simplejwt.tokens import RefreshToken
from .utils import generate_access_token, decode_token

class TokenRefreshView(APIView):
    def post(self, request):
        refresh_token = request.data.get("refresh_token")
        if not refresh_token:
            return Response({"error": "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)

        decoded_data = decode_token(refresh_token)
        if not decoded_data:
            return Response({"error": "Invalid or expired refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

        user_id = decoded_data.get("user_id")
        access_token = generate_access_token(user_id)

        return Response({"access_token": access_token}, status=status.HTTP_200_OK)
    # def post(self, request):
    #     refresh_token = request.COOKIES.get('refresh')
    #     if not refresh_token:
    #         return Response({"error": "Refresh token is missing"}, status=status.HTTP_401_UNAUTHORIZED)
        
    #     try:
    #         refresh = RefreshToken(refresh_token)
    #         access_token = refresh.access_token
    #         response = Response({"message": "Token refreshed"})
    #         response.set_cookie(
    #             key='access',
    #             value=str(access_token),
    #             httponly=True,
    #             secure=True,
    #             expires=timezone.now() + timedelta(minutes=15)
    #         )
    #         return response
    #     except Exception as e:
    #         return Response({"error": "Invalid or expired refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from .models import CustomUser, Transaction, Team, TeamMember, Plan, Farm, Device, DosingSystem, MonitoringSystem
from .serializers import (TransactionSerializer, 
                          TeamSerializer, TeamMemberSerializer, PlanSerializer)



# Transactions
class TransactionListCreateView(generics.ListCreateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

# Owner Profile
# class OwnerListCreateView(generics.ListCreateAPIView):
#     queryset = Owner.objects.all()
#     serializer_class = OwnerSerializer
#     permission_classes = [IsAuthenticated]

# class OwnerDetailView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Owner.objects.all()
#     serializer_class = OwnerSerializer
#     permission_classes = [IsAuthenticated]

# Plans
from .permissions import IsAdmin
class PlanListCreateView(generics.ListCreateAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated,IsAdmin]

    def perform_create(self, serializer):
    # You can customize the creation process if needed
        serializer.save()

class PlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated]

# Teams and Team Members
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Team, TeamMember, Farm
from .serializers import TeamSerializer, TeamMemberSerializer
from .permissions import IsPremiumUser, IsFarmOwner, IsTeamOwner, CanInviteMember,IsManagerOrTeamOwner,IsUniqueFarmForTeam,IsFarmUniqueToTeam,IsTeamOwnerForDelete,IsTeamOwnerSameAsFarmOwners,IsTeamOwnerOrManager
from rest_framework.exceptions import PermissionDenied

class TeamListCreateView(generics.ListCreateAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, IsPremiumUser, IsFarmOwner, IsUniqueFarmForTeam]  # Permissions

    def perform_create(self, serializer):
        user = self.request.user
        farm_id = self.request.data.get("farm")

        farm = Farm.objects.get(id=farm_id)

        if farm.owner != user:
            raise PermissionDenied("You can only create a team for farms you own.")

        # Set the team owner to the premium user creating it
        serializer.save(owner=user)

#updated team views
class TeamCreateView(generics.CreateAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, IsFarmUniqueToTeam, IsTeamOwnerSameAsFarmOwners]

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(owner=user)

class TeamUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, IsTeamOwnerOrManager]

    def perform_update(self, serializer):
        serializer.save()


class TeamDeleteView(generics.DestroyAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, IsTeamOwnerForDelete]


        
class TeamDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, IsTeamOwner]  # Only team owner can update or delete the team


class TeamMemberListCreateView(generics.ListCreateAPIView):
    queryset = TeamMember.objects.all()
    serializer_class = TeamMemberSerializer
    permission_classes = [IsAuthenticated, IsManagerOrTeamOwner]

    def perform_create(self, serializer):
        user = self.request.user
        team_id = self.request.data.get("team")
        team = Team.objects.get(id=team_id)

        if team.owner == user:
            # Team owner adds members with `is_approved_by_admin=True`
            serializer.save(is_approved_by_admin=True)
        elif team.members.filter(user=user, role='manager').exists():
            # Managers add members with `is_approved_by_admin=False`
            serializer.save(is_approved_by_admin=False)
            self.send_approval_email(team, user)
        else:
            raise PermissionDenied("You do not have permission to add members to this team.")

    def send_approval_email(self, team, manager):
        owner_email = team.owner.email
        subject = "Approval Required: New Team Member Added"
        message = f"""
        Hello {team.owner.username},

        The manager {manager.username} has added a new member to your team "{team.name}". 
        Please log in to approve or reject this member.

        Regards,
        Team Management System
        """
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [owner_email])



class TeamMemberDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TeamMember.objects.all()
    serializer_class = TeamMemberSerializer
    permission_classes = [IsAuthenticated, IsManagerOrTeamOwner]

    def perform_update(self, serializer):
        user = self.request.user
        member = self.get_object()
        if member.team.owner == user:
            serializer.save(is_approved_by_admin=True)  # Owner updates are approved
        elif member.team.members.filter(user=user, role='manager').exists():
            serializer.save(is_approved_by_admin=False)  # Manager updates require approval
            self.send_approval_email(member.team, user)
        else:
            raise PermissionDenied("You do not have permission to update this member.")

class ApproveMemberView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        member_id = kwargs.get('member_id')
        member = TeamMember.objects.get(id=member_id)

        if member.team.owner != request.user:
            raise PermissionDenied("Only the team owner can approve members.")

        member.is_approved_by_admin = True
        member.save()
        return Response({"message": "Member approved successfully."})


from rest_framework.views import APIView
from rest_framework.response import Response
from .permissions import CanInviteMember
from django.core.mail import send_mail 

class InviteMemberView(APIView):
    permission_classes = [CanInviteMember]

    def post(self, request, *args, **kwargs):
        team_id = kwargs.get('team_id')
        email = request.data.get('email')

        # Validate email
        if not email:
            raise ValidationError({"error": "Email is required."})

        # Check if the team exists
        team = Team.objects.filter(id=team_id).first()
        if not team:
            raise ValidationError({"error": "The team does not exist."})

        # Check if the user being invited already exists in the system
        invited_user = CustomUser.objects.filter(email=email).first()
        if invited_user:
            # Check if the user is already part of the team
            if team.members.filter(user=invited_user).exists():
                return Response({"message": "The user is already a member of the team."}, status=400)

            # Email content for existing users
            subject = f"Invitation to Join Team: {team.name}"
            message = f"""
            Hi {invited_user.username},

            You have been invited to join the team "{team.name}" as a member. 
            Please log in to your account to accept the invitation.

            Team Owner: {team.owner.username}

            Regards,
            Team Owner
            """
        else:
            # Email content for new users
            subject = f"Invitation to Join Team: {team.name}"
            message = f"""
            Hi,

            You have been invited to join the team "{team.name}" as a member. 
            Please sign up using this email address to accept the invitation.

            Team Owner: {team.owner.username}

            Regards,
            Team Owner
            """

        # Send email
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
        except Exception as e:
            raise ValidationError({"error": f"Failed to send the invitation email: {str(e)}"})

        return Response({"message": f"Invitation sent to {email} for team {team.name}."})
    

#to update user role
class UpdateMemberRoleView(APIView):
    permission_classes = [IsAuthenticated, IsTeamOwner]

    def post(self, request, *args, **kwargs):
        team_id = kwargs.get('team_id')
        member_id = request.data.get('member_id')
        new_role = request.data.get('role')

        if new_role not in ['viewer', 'editor']:
            raise ValidationError("Invalid role. Choose 'viewer' or 'editor'.")

        team = Team.objects.get(id=team_id)
        member = team.members.filter(id=member_id).first()

        if not member:
            raise ValidationError("Member not found in the team.")
        
        member.role = new_role
        member.save()
        return Response({"message": f"Role updated to {new_role}."})



from rest_framework.generics import RetrieveAPIView,ListAPIView
from rest_framework.exceptions import PermissionDenied
from .models import Device, Farm
from .serializers import DeviceSerializer
from rest_framework.permissions import IsAuthenticated

class DeviceDetailView(RetrieveAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        farm_id = self.kwargs.get('farm_id')
        device_id = self.kwargs.get('id')
        user = self.request.user

        # Check if the farm belongs to the user
        try:
            farm = Farm.objects.get(id=farm_id, owner=user)
        except Farm.DoesNotExist:
            raise PermissionDenied("You do not have permission to access this farm.")

        # Check if the device belongs to the farm
        try:
            device = Device.objects.get(farm=farm, id=device_id)
        except Device.DoesNotExist:
            raise PermissionDenied("Device not found for this farm.")
        
        return device

class UserFarmListView(ListAPIView):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Return only the farms that belong to the authenticated user
        return Farm.objects.filter(owner=self.request.user)
    

from .serializers import TeamManagerSerializer

class TeamManagersView(APIView):
    permission_classes = [IsAuthenticated]  # Ensure the user is authenticated

    def get(self, request):
        # Filter teams where the requesting user is the owner
        teams = Team.objects.filter(owner=request.user)
        
        # Serialize the data
        serializer = TeamManagerSerializer(teams, many=True)
        
        # Return the manager names
        return Response(serializer.data)
