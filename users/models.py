from django.db import models
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings

def validate_unsigned(value):
    if value < 0:
        raise ValidationError(f'{value} is negative. This field must be unsigned.')

class UnsignedFloatField(models.FloatField):
    def validate(self, value, model_instance):
        if value < 0:
            raise ValidationError(f'{value} is negative. Unsigned fields must have non-negative values.')
        super().validate(value, model_instance)

class Plan(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField()
    max_farms = models.PositiveIntegerField(default=0)
    max_devices_per_farm = models.PositiveIntegerField(default=0)
    max_dosingsystem_per_farm = models.PositiveIntegerField(default=0)
    max_monitoringsystem_per_farm = models.PositiveIntegerField(default=0)
    max_conventionalsystem_per_farm = models.PositiveIntegerField(default=0)
    can_have_controlpanel = models.BooleanField(default=False)
    max_team_members = models.PositiveIntegerField(default=0, null=True)  # Make it nullable
    can_create_teams = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, null=True,validators=[validate_unsigned])
    billing_cycle = models.CharField(max_length=20, choices=[('monthly', 'Monthly'), ('yearly', 'Yearly')], default=None,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} Plan"

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30, blank=False)  # Make first name required
    last_name = models.CharField(max_length=30, blank=False)  # Make last name required
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    is_active_subscription = models.BooleanField(default=True)
    last_payment_date = models.DateTimeField(null=True, blank=True)
    registered_date = models.DateTimeField(default=timezone.now)

    ROLE_CHOICES = (
        ('regular', 'Regular User'),
        ('standard', 'Standard User'),
        ('premium', 'Premium User'),
        ('team member', 'Team Member'),
    )
    role = models.JSONField(default=["regular"])# Store roles as a list

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_permissions_set',
        blank=True
    )

    # def save(self, *args, **kwargs):
    #     # Check if the user is being updated (i.e., has a primary key)
    #     is_new_user = not self.pk  # `self.pk` is `None` for new users
        
    #     if not is_new_user:
    #         if isinstance(self.role, list):
    #             existing_roles = self.role
    #         else:
    #             existing_roles = [self.role] if self.role else []

    #         # Ensure that 'team member' is combined with valid roles:
    #         if 'team member' in existing_roles:
    #             if not any(role in ['regular', 'standard', 'premium'] for role in existing_roles):
    #                 raise ValueError("Invalid role combination. A 'team member' must have one of 'regular', 'standard', or 'premium' role.")
            
    #         elif any(role in ['regular', 'standard', 'premium'] for role in existing_roles):
    #             pass  # No further checks needed for valid primary roles

    #         # Check for invalid role changes:
    #         if 'premium' in existing_roles and any(role in ['regular', 'standard'] for role in existing_roles):
    #             raise ValueError("A 'premium' role cannot coexist with 'regular' or 'standard'.")
            
    #         if 'standard' in existing_roles and any(role in ['premium', 'regular'] for role in existing_roles):
    #             raise ValueError("A 'standard' role cannot coexist with 'premium' or 'regular'.")
            
    #         if 'regular' in existing_roles and any(role in ['premium', 'standard'] for role in existing_roles):
    #             raise ValueError("A 'regular' role cannot coexist with 'premium' or 'standard'.")

    #         # Check that no conflicting role combinations are set
    #         if any(role in ['regular', 'standard', 'premium'] for role in existing_roles) and 'team member' not in existing_roles:
    #             raise ValueError("A 'team member' must be added to a 'regular', 'standard', or 'premium' role.")

    #         # Assign plan based on primary role (not 'team member')
    #         primary_role = next((role for role in existing_roles if role != 'team member'), None)
    #         if primary_role == 'regular':
    #             self.plan_id = 1
    #         elif primary_role == 'standard':
    #             self.plan_id = 2
    #         elif primary_role == 'premium':
    #             self.plan_id = 3
    #         elif primary_role is None:  # Invalid combination
    #             raise ValueError("Role must include either 'regular', 'standard', or 'premium'.")

    #     # Proceed with saving the instance
    #     super().save(*args, **kwargs)

    def save(self, *args, **kwargs):
        if isinstance(self.role, list):
            roles = self.role
        else:
            roles = [self.role] if self.role else []

        # Ensure all roles are valid
        valid_roles = {"team member", "regular", "standard", "premium"}
        if not set(roles).issubset(valid_roles):
            raise ValueError(f"Invalid role(s) provided. Allowed roles are: {valid_roles}.")

        # Validate role combinations
        if len(roles) > 1:
            # Valid combinations: [team member, regular], [team member, standard], [team member, premium]
            if len(roles) == 2:
                if "team member" not in roles or not any(role in roles for role in {"regular", "standard", "premium"}):
                    raise ValueError("Invalid role combination. Only ['team member', 'regular'], ['team member', 'standard'], or ['team member', 'premium'] are allowed.")
            else:
                raise ValueError("Invalid role combination. Only one primary role and 'team member' are allowed.")

        # Assign plan based on primary role (ignoring 'team member')
        primary_role = next((role for role in roles if role != "team member"), None)
        if primary_role == "regular":
            self.plan_id = 1
        elif primary_role == "standard":
            self.plan_id = 2
        elif primary_role == "premium":
            self.plan_id = 3
        elif primary_role is None:  # No primary role, only "team member"
            self.plan_id = None

        # Proceed with saving the instance
        super().save(*args, **kwargs)


    def __str__(self):
        return self.username


class AdminLog(models.Model):
    admin = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    action = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

class Farm(models.Model):
    CROP_CHOICES = [
        ('herbs', 'Herbs'),
        ('vegs', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('leafy greens', 'Leafy Greens'),
        ('mix', 'Mix'),
        ('custom', 'Custom'),
    ]
    
    FARM_TYPE_CHOICES = [
        ('Open Farm','open farm'),
        ('Greenhouse','greenhouse'),
    ]
    
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=255,unique=True)
    reg_date = models.DateField(auto_now_add=True)
    location = models.CharField(max_length=255)
    farm_area = models.DecimalField(max_digits=10, decimal_places=2,validators=[validate_unsigned])
    area_unit = models.CharField(max_length=20, default='sq')
    farm_type = models.CharField(max_length=20, choices=FARM_TYPE_CHOICES, default='greenhouse')
    crops = models.CharField(max_length=20, choices=CROP_CHOICES, default='mix')
    crop_description = models.TextField(blank=True, null=True)
    farm_description = models.TextField(blank=True, null=True)
    images = models.ImageField(upload_to='farm_images/', blank=True, null=True)
    operational_status = models.CharField(max_length=20, choices=[('active', 'Active'), ('inactive', 'Inactive')])

    def __str__(self):
        return (
            f"{self.name} - Owner: {self.owner.username}, Crops: {self.get_crops_display()}, "
            f"Type: {self.get_farm_type_display()}, Status: {self.operational_status}"
        )

class Device(models.Model):
    DEVICE_TYPES = [
        ('monitoring','Monitoring System'),
        ( 'dosing','Dosing System'),
        ('conventional','Conventional System'),
    ]
    
    AIR_PARAMETERS = [
        ('wind_direction', 'Wind Direction'),
        ('wind_speed', 'Wind Speed'),
        ('solar_radiation', 'Solar Radiation'),
        ('air_humidity', 'Air Humidity'),
        ('barometric_pressure', 'Barometric Pressure'),
        ('rain_gauge', 'Rain Gauge'),
        ('air_temperature', 'Air Temperature'),
    ]

    SOIL_PARAMETERS = [
        ('npk', 'NPK (Nitrogen, Phosphorous and Potassium)'),
        ('moisture', 'Moisture'),
        ('electrical_conductivity', 'Electrical Conductivity'),
        ('ph', 'pH'),
        ('salinity', 'Salinity'),
        ('temperature', 'Temperature'),
    ]

    device_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)  # Unique identifier for each device
    farm = models.ForeignKey('Farm', on_delete=models.CASCADE)  # Farm to which the device belongs
    owner = models.ForeignKey('CustomUser', on_delete=models.CASCADE, related_name='devices')
    imei_or_api_key = models.CharField(max_length=255, unique=True)  # IMEI or API Key for the device
    name = models.CharField(max_length=255)  # Device name
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES)  # Type of device
    parameters = models.JSONField(blank=True, null=True)  # Parameters or sensors (only for conventional systems)
    water_tank_size = UnsignedFloatField(null=True, blank=True)  # Size of water tank in liters (only for dosing systems)

    # Fields for monitoring system control panel
    num_fans = models.PositiveIntegerField(null=True, blank=True)  # No. of fans, applicable for monitoring system
    num_cooling_pumps = models.PositiveIntegerField(null=True, blank=True)  # No. of cooling pumps, applicable for monitoring system
    num_misting_pumps = models.PositiveIntegerField(null=True, blank=True)
    num_water_supply_pumps = models.PositiveIntegerField(null=True, blank=True)  # No. of water supply pumps, applicable for monitoring system
    num_lights = models.PositiveIntegerField(null=True, blank=True)  # No. of lights, applicable for monitoring system
    num_humidity_sensors = models.PositiveIntegerField(null=True, blank=True)  # No. of humidity sensors, applicable for monitoring system
    num_temperature_sensors = models.PositiveIntegerField(null=True, blank=True)  # No. of temperature sensors, applicable for monitoring system

    def __str__(self):
        return f"Device {self.name} ({self.device_type}) - Farm: {self.farm.name}"

    def save(self, *args, **kwargs):
        # Ensure that parameters are only set for conventional systems
        if self.device_type != 'conventional':
            self.parameters = None
        
        # Ensure water_tank_size is only set for dosing systems
        if self.device_type != 'dosing':
            self.water_tank_size = None

        # Ensure monitoring-specific fields are only set for monitoring systems
        if self.device_type != 'monitoring':
            self.num_fans = None
            self.num_cooling_pumps = None
            self.num_water_supply_pumps = None
            self.num_misting_pumps = None
            self.num_lights = None
            self.num_humidity_sensors = None
            self.num_temperature_sensors = None

        super().save(*args, **kwargs)

    def validate_parameters(self):
        """
        This method ensures only valid air and soil parameters are added to the 'parameters' field.
        """
        if self.device_type == 'conventional' and self.parameters:
            # Validate air and soil parameters
            air_params = self.parameters.get("air", [])
            soil_params = self.parameters.get("soil", [])

            # Check if parameters are valid
            for param in air_params:
                if param not in dict(self.AIR_PARAMETERS):
                    raise ValueError(f"Invalid air parameter: {param}")
            for param in soil_params:
                if param not in dict(self.SOIL_PARAMETERS):
                    raise ValueError(f"Invalid soil parameter: {param}")

class DosingSystem(models.Model):
    farm_id = models.PositiveIntegerField()  # Extracted from the database
    device_id = models.PositiveIntegerField()  # Extracted from the database
    imei_or_apikey = models.CharField(max_length=100)  # IMEI or API key from incoming string

    hours = models.PositiveIntegerField()
    minutes = models.PositiveIntegerField()
    day = models.PositiveIntegerField()
    month = models.PositiveIntegerField()

    potential_of_hydrogen = UnsignedFloatField(null=True, blank=True)  # pH
    total_dissolved_solids = UnsignedFloatField(null=True, blank=True)  # TDS
    water_temperature = UnsignedFloatField(null=True, blank=True)  # Water Temperature
    water_level = UnsignedFloatField(null=True, blank=True)  # Water Level


    error_codes = models.CharField(max_length=255, null=True, blank=True)  # Error Codes

    timestamp = models.DateTimeField(auto_now_add=True)  # Time of record creation

    def __str__(self):
        return f"Farm {self.farm_id} | Device {self.device_id} | Time {self.hours}:{self.minutes}"

class MonitoringSystem(models.Model):
    farm = models.ForeignKey('Farm', on_delete=models.CASCADE)  # Farm ID
    device = models.ForeignKey('Device', on_delete=models.CASCADE)  # Device ID
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Owner of the device

    hours = models.PositiveIntegerField()  # Hours of the data
    minutes = models.PositiveIntegerField()  # Minutes of the data
    day = models.PositiveIntegerField()  # Day of the data
    month = models.PositiveIntegerField()  # Month of the data

    # Average sensor readings
    average_humidity = UnsignedFloatField(null=True, blank=True)  # Average Humidity
    average_temperature = UnsignedFloatField(null=True, blank=True)  # Average Temperature
    average_light = UnsignedFloatField(null=True, blank=True)  # Average Light

    # Individual sensor readings (for more detailed data)
    humidity_sensor_readings = models.JSONField(null=True, blank=True)  # Humidity sensor readings (e.g., multiple sensor values)
    temperature_sensor_readings = models.JSONField(null=True, blank=True)  # Temperature sensor readings (e.g., multiple sensor values)

    # External environmental data
    external_temperature = UnsignedFloatField(null=True, blank=True)  # External Temperature
    external_humidity = UnsignedFloatField(null=True, blank=True)  # External Humidity

    # Error Codes
    error_codes = models.CharField(max_length=255, null=True, blank=True)  # Error Codes

    # Timestamp for when the record is created
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Monitoring Data for {self.device.name} at {self.hours}:{self.minutes} on {self.day}/{self.month}"

class ConventionalSystem(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE)  # Farm to which the device belongs
    device = models.ForeignKey(Device, on_delete=models.CASCADE)  # Device associated with this conventional system
    hours = models.PositiveIntegerField()  # Hours of data
    minutes = models.PositiveIntegerField()  # Minutes of data
    day = models.PositiveIntegerField()  # Day of data
    month = models.PositiveIntegerField()  # Month of data
    device_location = models.CharField(max_length=255)  # Location of the device

    # Air parameters
    wind_direction = UnsignedFloatField(null=True, blank=True)  # Wind Direction
    wind_speed = UnsignedFloatField(null=True, blank=True)  # Wind Speed
    solar_radiation = UnsignedFloatField(null=True, blank=True)  # Solar Radiation
    air_humidity = UnsignedFloatField(null=True, blank=True)  # Air Humidity
    barometric_pressure = UnsignedFloatField(null=True, blank=True)  # Barometric Pressure
    rain_gauge = UnsignedFloatField(null=True, blank=True)  # Rain Gauge
    air_temperature = UnsignedFloatField(null=True, blank=True)  # Air Temperature

    # Soil parameters
    npk = UnsignedFloatField(null=True, blank=True)  # NPK (Nitrogen, Phosphorous, Potassium)
    moisture = UnsignedFloatField(null=True, blank=True)  # Moisture
    electrical_conductivity = UnsignedFloatField(null=True, blank=True)  # Electrical Conductivity
    ph = UnsignedFloatField(null=True, blank=True)  # pH
    salinity = UnsignedFloatField(null=True, blank=True)  # Salinity
    temperature = UnsignedFloatField(null=True, blank=True)  # Temperature

    # Error Codes
    error_codes = models.CharField(max_length=255, null=True, blank=True)  # Error Codes

    def __str__(self):
        return f"Conventional System Data for Device {self.device.name} - {self.day}/{self.month}"

class ControlPanel(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE)
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    hours = models.PositiveIntegerField()
    minutes = models.PositiveIntegerField()
    day = models.PositiveIntegerField()
    month = models.PositiveIntegerField()
    fan_status = models.CharField(max_length=32, null=True, blank=True)
    water_pump_status = models.CharField(max_length=32, null=True, blank=True)
    misting_pump_status = models.CharField(max_length=32, null=True, blank=True)
    cooling_pump_status = models.CharField(max_length=32, null=True, blank=True)
    light_status = models.CharField(max_length=32, null=True, blank=True)
    error_code = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"Control Panel {self.device.id} - {self.hours}:{self.minutes}"

class Todo(models.Model):
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low')
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('done', 'Done'),
        ('expired', 'Expired'),
        ('urgent', 'Urgent'),
    ]
    
    id = models.AutoField(primary_key=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()  # Date for which the to-do is created
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    task_description = models.TextField()

    def __str__(self):
        return f"{self.task_description} ({self.priority})"

class Transaction(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="transactions")
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="transactions")  # The plan related to the transaction
    transaction_type = models.CharField(
        max_length=50,
        choices=[('payment', 'Payment'), ('refund', 'Refund')],
        default='payment'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2,validators=[validate_unsigned])  # Transaction amount
    transaction_date = models.DateTimeField(auto_now_add=True)  # Date of transaction
    status = models.CharField(
        max_length=20,
        choices=[('completed', 'Completed'), ('pending', 'Pending'), ('failed', 'Failed')],
        default='pending'
    )
    payment_method = models.CharField(
        max_length=50,
        choices=[('credit_card', 'Credit Card'), ('paypal', 'PayPal'), ('bank_transfer', 'Bank Transfer')],
        default='credit_card'
    )
    reference_id = models.CharField(max_length=100, unique=True)  # Unique transaction ID/reference

    def __str__(self):
        return f"Transaction {self.reference_id} - {self.status}"


# # 4. Owner Model
# class Owner(models.Model):
#     user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="owner_profile")
#     company_name = models.CharField(max_length=255, null=True, blank=True)  # If owner is a company
#     contact_person = models.CharField(max_length=100, null=True, blank=True)  # Primary contact person
#     contact_email = models.EmailField(null=True, blank=True)  # Email for contact
#     contact_phone = models.CharField(max_length=15, null=True, blank=True)  # Contact number
#     address = models.TextField(null=True, blank=True)  # Owner’s address
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Owner: {self.user.username}"


# 5. Team Model
# class Team(models.Model):
#     owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="teams")  # The team owner
#     farm = models.ForeignKey(Farm, on_delete=models.CASCADE)  # Farm with which the team is associated
#     manager = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)  # Team name
#     description = models.TextField(null=True, blank=True)  # Team description
#     created_at = models.DateTimeField(auto_now_add=True)

#     def save(self, *args, **kwargs):
#         # Validate if the manager has the "team member" role
#         if "team member" not in self.manager.role:  # Assuming `roles` is a list in the CustomUser model
#             raise ValueError(f"User {self.manager.username} does not have the 'team member' role and cannot be a manager.")
        
#         # Save the team instance
#         super().save(*args, **kwargs)

#         # Automatically create a TeamMember for the manager
#         TeamMember.objects.get_or_create(
#             team=self,
#             user=self.manager,
#             defaults={
#                 "role": "manager",
#                 "is_active": True,
#                 "is_approved_by_admin": True,
#             }
#         )

#     def __str__(self):
#         return f"Team: {self.name} by {self.owner.username}"

class Team(models.Model):
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="teams")  # The team owner
    farms = models.ManyToManyField(Farm, related_name="teams")  # Farms managed by the team
    manager = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)  # Team name
    description = models.TextField(null=True, blank=True)  # Team description
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Validate if the manager has the "team member" role
        if "team member" not in self.manager.role:  # Assuming `roles` is a list in the CustomUser model
            raise ValueError(f"User {self.manager.username} does not have the 'team member' role and cannot be a manager.")
        
        # Save the team instance
        super().save(*args, **kwargs)

        # Automatically create a TeamMember for the manager
        TeamMember.objects.get_or_create(
            team=self,
            user=self.manager,
            defaults={
                "role": "manager",
                "is_active": True,
                "is_approved_by_admin": True,
            }
        )

    def __str__(self):
        return f"Team: {self.name} by {self.owner.username}"



class TeamMember(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="members")  # Team association
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="team_memberships")  # User associated with the team
    role = models.CharField(
        max_length=50,
        choices=[('operator', 'Operator'), ('manager', 'Manager')],
        default='operator'
    )  # Role in the team
    joined_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=False)
    is_approved_by_admin = models.BooleanField(default=False)  # Default false for manager-added members
    profile_photo = models.ImageField(upload_to="team_member_photos/", null=True, blank=True)
    operator_role_description = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} in {self.team.name} as {self.role}"

