from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import DosingSystem, MonitoringSystem, ConventionalSystem, ControlPanel
import json

# Function to broadcast data
def broadcast_data(model_name, instance_data):
    channel_layer = get_channel_layer()
    data = {
        "message": f"New data available from {model_name}",
        "data": instance_data,
    }
    async_to_sync(channel_layer.group_send)(
        "live_data_group",
        {
            "type": "send_live_data",
            "data": data,
        }
    )

@receiver(post_save, sender=DosingSystem)
def dosing_system_data(sender, instance, created, **kwargs):
    if created:
        instance_data = {
            "farm_id": instance.farm_id,
            "device_id": instance.device_id,
            "imei_or_apikey": instance.imei_or_apikey,
            "hours": instance.hours,
            "minutes": instance.minutes,
            "day": instance.day,
            "month": instance.month,
            "potential_of_hydrogen": instance.potential_of_hydrogen,
            "total_dissolved_solids": instance.total_dissolved_solids,
            "water_temperature": instance.water_temperature,
            "water_level": instance.water_level,
            "error_codes": instance.error_codes,
            "timestamp": instance.timestamp.isoformat(),
        }
        broadcast_data("DosingSystem", instance_data)

@receiver(post_save, sender=MonitoringSystem)
def monitoring_system_data(sender, instance, created, **kwargs):
    if created:
        instance_data = {
            "farm_id": instance.farm.id,
            "device_id": instance.device.id,
            "owner_id": instance.owner.id,
            "hours": instance.hours,
            "minutes": instance.minutes,
            "day": instance.day,
            "month": instance.month,
            "average_humidity": instance.average_humidity,
            "average_temperature": instance.average_temperature,
            "average_light": instance.average_light,
            "humidity_sensor_readings": instance.humidity_sensor_readings,
            "temperature_sensor_readings": instance.temperature_sensor_readings,
            "external_temperature": instance.external_temperature,
            "external_humidity": instance.external_humidity,
            "error_codes": instance.error_codes,
            "timestamp": instance.timestamp.isoformat(),
        }
        broadcast_data("MonitoringSystem", instance_data)

@receiver(post_save, sender=ConventionalSystem)
def conventional_system_data(sender, instance, created, **kwargs):
    if created:
        instance_data = {
            "farm_id": instance.farm.id,
            "device_id": instance.device.id,
            "device_location": instance.device_location,
            "hours": instance.hours,
            "minutes": instance.minutes,
            "day": instance.day,
            "month": instance.month,
            "wind_direction": instance.wind_direction,
            "wind_speed": instance.wind_speed,
            "solar_radiation": instance.solar_radiation,
            "air_humidity": instance.air_humidity,
            "barometric_pressure": instance.barometric_pressure,
            "rain_gauge": instance.rain_gauge,
            "air_temperature": instance.air_temperature,
            "npk": instance.npk,
            "moisture": instance.moisture,
            "electrical_conductivity": instance.electrical_conductivity,
            "ph": instance.ph,
            "salinity": instance.salinity,
            "temperature": instance.temperature,
            "error_codes": instance.error_codes,
            "timestamp": instance.timestamp.isoformat(),
        }
        broadcast_data("ConventionalSystem", instance_data)

@receiver(post_save, sender=ControlPanel)
def control_panel_data(sender, instance, created, **kwargs):
    if created:
        instance_data = {
            "farm_id": instance.farm.id,
            "device_id": instance.device.id,
            "owner_id": instance.owner.id,
            "hours": instance.hours,
            "minutes": instance.minutes,
            "day": instance.day,
            "month": instance.month,
            "fan_status": instance.fan_status,
            "water_pump_status": instance.water_pump_status,
            "misting_pump_status": instance.misting_pump_status,
            "light_status": instance.light_status,
            "error_code": instance.error_code,
            "timestamp": instance.timestamp.isoformat(),
        }
        broadcast_data("ControlPanel", instance_data)
