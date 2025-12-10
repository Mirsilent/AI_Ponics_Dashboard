from rest_framework import serializers
from .models import CustomUser,Farm,Device,DosingSystem,MonitoringSystem,ConventionalSystem,ControlPanel,Todo,Team,TeamMember,Plan,Transaction
from django.contrib.auth import authenticate

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password', 'role', 'first_name', 'last_name']

    

    def create(self, validated_data):
        username = validated_data['username']
        roles = validated_data['role']

        # Convert role to a list if it's a single string
        if isinstance(roles, str):
            roles = [roles.lower()]

        # Ensure roles are lowercase and unique
        roles = [role.lower() for role in roles]
        roles = list(set(roles))

        try:
            # Check if the user already exists
            existing_user = CustomUser.objects.get(username=username)
            
            # If user exists, update roles (add the new ones if they are not already in the list)
            for role in roles:
                if role not in existing_user.role:
                    existing_user.role.append(role)

            # Handle the logic for updating the plan_id based on the roles
            if 'team member' in existing_user.role:
                if 'regular' in existing_user.role:
                    existing_user.plan_id = 1
                elif 'standard' in existing_user.role:
                    existing_user.plan_id = 2
                elif 'premium' in existing_user.role:
                    existing_user.plan_id = 3

            existing_user.save()
            return existing_user

        except CustomUser.DoesNotExist:
            # If the user does not exist, create a new user
            user = CustomUser.objects.create_user(
                username=validated_data['username'],
                email=validated_data['email'],
                password=validated_data['password'],
                role=roles,
                first_name=validated_data['first_name'],
                last_name=validated_data['last_name']
            )

            # Automatically set the plan based on the role
            if 'regular' in roles:
                user.plan_id = 1
            elif 'standard' in roles:
                user.plan_id = 2
            elif 'premium' in roles:
                user.plan_id = 3

            user.save()
            return user

    def validate(self, data):
        # Check if first name and last name are provided
        if not data.get('first_name'):
            raise serializers.ValidationError({"first_name": "This field is required."})
        if not data.get('last_name'):
            raise serializers.ValidationError({"last_name": "This field is required."})

        # Extract role from the validated data
        role = data.get('role')

        # If role is a string, convert it to a list
        if isinstance(role, str):
            role = [role]

        # Ensure roles are lowercase and unique
        role = [r.lower() for r in role]
        role = list(set(role))

        # Now that we've checked for basic validity, proceed to check user existence
        try:
            existing_user = CustomUser.objects.get(username=data['username'])
            # If the user exists, validate role combinations
            if 'team member' in role:
                valid_combinations = [
                    ['regular', 'team member'],
                    ['standard', 'team member'],
                    ['premium', 'team member']
                ]
                if sorted(role) not in valid_combinations:
                    raise serializers.ValidationError("Invalid role combination.")
            return data  # Proceed to save or update
        except CustomUser.DoesNotExist:
            # If user doesn't exist, it's a new registration
            return data  # Proceed to user creation






    
class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = '__all__'

class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials')
        return user
    
# class FarmSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Farm
#         fields = ['id', 'owner', 'name', 'reg_date', 'location', 'farm_area', 'crops', 'description', 'images', 'operational_status']
#         read_only_fields = ['id', 'reg_date']  # Set fields that shouldn't be user-inputted

#     def create(self, validated_data):
#         return Farm.objects.create(**validated_data)
    
class FarmSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')  # Mark owner as read-only
    
    class Meta:
        model = Farm
        fields = ['id', 'owner', 'name', 'reg_date', 'location', 'farm_area', 'crops', 'description', 'images', 'operational_status']
        read_only_fields = ['id', 'reg_date']  # Set fields that shouldn't be user-inputted

class DeviceSerializer(serializers.ModelSerializer):
    owner = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Device
        fields = '__all__'
        read_only_fields = ['owner']

    def create(self, validated_data):
        request = self.context['request']
        farm_id = validated_data.get("farm").id

        # Ensure the farm belongs to the user
        try:
            farm = Farm.objects.get(id=farm_id, owner=request.user)
        except Farm.DoesNotExist:
            raise serializers.ValidationError({"farm": "Farm does not exist or you do not have permission to access it."})

        validated_data["owner"] = request.user
        validated_data["farm"] = farm
        return super().create(validated_data)


    
# class DeviceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Device
#         fields = ['device_id', 'imei_or_api_key', 'name', 'device_type', 'parameters', 'farm','water_tank_size']  # List the fields you want to include
#         read_only_fields = ['device_id']  # Make device_id read-only

class DosingSystemDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = DosingSystem
        fields = [
            'farm_id', 'device_id', 'imei_or_apikey', 'hours', 'minutes', 
            'day', 'month', 'potential_of_hydrogen', 'total_dissolved_solids',
            'water_temperature', 'water_level', 'error_codes', 'timestamp'
        ]
        read_only_fields = ['farm_id', 'device_id', 'timestamp']

class MonitoringSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitoringSystem
        fields = '__all__'

class ConventionalSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConventionalSystem
        fields = '__all__'

class ControlPanelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ControlPanel
        fields = '__all__'


class DozingSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = DosingSystem
        fields = '__all__'

class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = ['id', 'created_by', 'created_at', 'due_date', 'priority', 'task_description','status']
        read_only_fields = ['id', 'created_by', 'created_at']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

# class OwnerSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Owner
#         fields = '__all__'

from rest_framework import serializers

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = '__all__'

    def validate(self, attrs):
        # Get the plan name (if available)
        name = attrs.get('name')

        if name.lower() == 'free':  # Convert the name to lowercase before comparison
            # Ensure that 'billing_cycle' is not provided for the free plan
            if attrs.get('billing_cycle') is not None:
                raise serializers.ValidationError("Free plan should not have a billing cycle.")

            # Ensure 'can_create_teams' is False and 'max_team_members' is null for the free plan
            attrs['can_have_controlpanel'] = False
            attrs['can_create_teams'] = False
            attrs['max_team_members'] = None
            attrs['price'] = None

        return attrs


class FarmSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Farm
        fields = ["id", "owner", "name", "reg_date", "location", "farm_area","area_unit", "farm_type", "crops", "farm_description","crop_description", "images", "operational_status"]
        read_only_fields = ["id", "reg_date"]

    # def validate(self, attrs):
    #     # Restrict "open farm" from having a control panel
    #     farm_type = attrs.get("farm_type", "").lower()
    #     if farm_type == "open farm" and self.context["request"].user.plan.name.lower() != "free":
    #         raise serializers.ValidationError(
    #             "Open farms cannot have a control panel, even for premium users."
    #         )
    #     return attrs
# class FarmSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Farm
#         fields = '__all__'

# class FarmSerializer(serializers.ModelSerializer):
#     owner = serializers.ReadOnlyField(source="owner.username")

#     class Meta:
#         model = Farm
#         fields = ["id", "owner", "name", "reg_date", "location", "farm_area", "crops", "description", "images", "operational_status"]
#         read_only_fields = ["id", "reg_date"]



# class DeviceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Device
#         fields = '__all__'

class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        # fields = ["device_id", "imei_or_api_key", "name", "device_type", "parameters", "farm", "water_tank_size"]
        #fields = '__all__'
        fields = [
            "device_id",
            "farm",
            "imei_or_api_key",
            "name",
            "device_type",
            "parameters",
            "water_tank_size",
            "num_fans",
            "num_cooling_pumps",
            "num_misting_pumps",
            "num_water_supply_pumps",
            "num_lights",
            "num_humidity_sensors",
            "num_temperature_sensors",
        ]
        read_only_fields = ["device_id"]
        # exclude = ['owner'] 
        # read_only_fields = ["device_id"]


class DosingSystemDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = DosingSystem
        fields = '__all__'

class MonitoringSystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitoringSystem
        fields = '__all__'

from rest_framework import serializers
from .models import Team, TeamMember, CustomUser, Farm

class TeamSerializer(serializers.ModelSerializer):
    farms = serializers.PrimaryKeyRelatedField(
        queryset=Farm.objects.all(),
        many=True  # Accept multiple farms
    )

    class Meta:
        model = Team
        fields = ["id", "name", "description", "farms", "manager", "created_at"]



class TeamMemberSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())  # Link to CustomUser
    team = serializers.PrimaryKeyRelatedField(queryset=Team.objects.all())  # Link to Team
    profile_photo = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = TeamMember
        fields = ['id', 'user', 'team', 'role', 'joined_date', 'is_active', 'is_approved_by_admin', 'profile_photo']
        extra_kwargs = {
            'role': {'required': False},
            'is_active': {'read_only': True},
            'joined_date': {'read_only': True},
            'is_approved_by_admin': {'read_only': True},  # Read-only to avoid direct modification
        }


from rest_framework import serializers
from .models import Team

class TeamManagerSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source='manager.username')  # Manager's username

    class Meta:
        model = Team
        fields = ['manager_name']  # Only return the manager's name
