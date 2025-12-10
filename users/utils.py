from .models import DosingSystem,Device,MonitoringSystem,ConventionalSystem,Farm,ControlPanel

def parse_and_save_dosing_data(data_string):
    # Step 1: Split the string using $ to extract the main components
    components = data_string.split('$')

    if len(components) < 6:
        raise ValueError("Incomplete data string")

    # Step 2: Extract the fixed parts (IMEI/API Key, Hours, Minutes, Day, Month)
    imei_or_apikey = components[0]
    hours = int(components[1])
    minutes = int(components[2])
    day = int(components[3])
    month = int(components[4])

    # Step 3: Initialize all optional fields to None
    potential_of_hydrogen = None
    total_dissolved_solids = None
    water_temperature = None
    water_level = None
    error_codes = None

    # Step 4: Parse the dynamic part (may or may not have PH, TDS, Water Temp, Water Level, Error Codes)
    for component in components[5:]:
        if '!' in component:
            # pH Value
            potential_of_hydrogen = float(component.replace('!', ''))
        elif '#' in component:
            # TDS Value
            total_dissolved_solids = float(component.replace('#', ''))
        elif '%' in component:
            # Water Temperature Value
            water_temperature = float(component.replace('%', ''))
        elif '&' in component:
            # Water Level Value
            water_level = float(component.replace('&', ''))
        elif '_' in component:
            # Error Codes
            error_codes = component.replace('_', '')

    # Step 5: Fetch the farm_id and device_id using the IMEI or API Key from the database
    try:
        # Assume there is a model Device that stores IMEI/API Key and FarmID/DeviceID relationship
        device = Device.objects.get(imei_or_api_key=imei_or_apikey)
        farm_id = device.farm_id
        device_id = device.id
    except Device.DoesNotExist:
        raise ValueError(f"Device with IMEI/API Key '{imei_or_apikey}' not found")

    # Step 6: Save the data in the DosingSystemData model
    dosing_data = DosingSystem.objects.create(
        farm_id=farm_id,
        device_id=device_id,
        imei_or_apikey=imei_or_apikey,
        hours=hours,
        minutes=minutes,
        day=day,
        month=month,
        potential_of_hydrogen=potential_of_hydrogen,
        total_dissolved_solids=total_dissolved_solids,
        water_temperature=water_temperature,
        water_level=water_level,
        error_codes=error_codes,
    )
    return dosing_data


def parse_and_save_monitoring_data(data_string, user):
    """
    Parse the incoming string and save it to the MonitoringSystem model.
    String format: IMEIorAPIkey$Hour$Minutes$Day$Month$AverageHumidity!$AverageTemperature@$AverageLight#$ExternalTemperature%$ExternalHumidity&$ec_
    """
    try:
        # Step 1: Split the string by the $ delimiter
        data_parts = data_string.split('$')

        imei_or_api_key = data_parts[0]
        hours = int(data_parts[1])
        minutes = int(data_parts[2])
        day = int(data_parts[3])
        month = int(data_parts[4])
        
        # Step 2: Parse optional data using the special identifiers
        average_humidity = None
        average_temperature = None
        average_light = None
        external_temperature = None
        external_humidity = None
        error_codes = None

        for part in data_parts[5:]:
            if '!' in part:
                average_humidity = float(part.replace('!', ''))
            elif '@' in part:
                average_temperature = float(part.replace('@', ''))
            elif '#' in part:
                average_light = float(part.replace('#', ''))
            elif '%' in part:
                external_temperature = float(part.replace('%', ''))
            elif '&' in part:
                external_humidity = float(part.replace('&', ''))
            elif '_' in part:
                error_codes = part.replace('_', '')

        # Step 3: Fetch the farm_id and device_id using the IMEI or API Key from the database
        try:
            device = Device.objects.get(imei_or_api_key=imei_or_api_key, owner=user)
            farm_id = device.farm_id
            device_id = device.id
        except Device.DoesNotExist:
            raise ValueError(f"Device with IMEI/API Key '{imei_or_api_key}' not found or you do not have permission to access it")

        # Step 4: Save the parsed data to the MonitoringSystem model
        monitoring_data = MonitoringSystem.objects.create(
            farm_id=farm_id,
            device_id=device_id,
            owner=user,
            hours=hours,
            minutes=minutes,
            day=day,
            month=month,
            average_humidity=average_humidity,
            average_temperature=average_temperature,
            average_light=average_light,
            external_temperature=external_temperature,
            external_humidity=external_humidity,
            error_codes=error_codes
        )

        return monitoring_data

    except Exception as e:
        raise ValueError(f"Failed to parse and save monitoring data: {str(e)}")



def parse_and_save_conventional_data(data_string, user):
    """
    Parse the incoming string and save it to the ConventionalSystem model.
    String format: 
    IMEIorAPIkey$Hour$Minutes$Day$Month$DeviceLocation$WindDirection!$WindSpeed@$SolarRadiation#$AirHumidity%$BarometricPressure&$RainGauge*$AirTemperature^$NPK|$Moisture?$ElectricalConductivity+$Ph~$Salinity>$Temperature<$ec_
    """
    try:
        # Step 1: Split the string by the $ delimiter
        data_parts = data_string.split('$')

        imei_or_api_key = data_parts[0]
        hours = int(data_parts[1])
        minutes = int(data_parts[2])
        day = int(data_parts[3])
        month = int(data_parts[4])
        device_location = data_parts[5]

        wind_direction = None
        wind_speed = None
        solar_radiation = None
        air_humidity = None
        barometric_pressure = None
        rain_gauge = None
        air_temperature = None

        npk = None
        soil_moisture = None
        electrical_conductivity = None
        ph = None
        salinity = None
        soil_temperature = None

        error_codes = None

        for part in data_parts[6:]:
            if '!' in part:
                wind_direction = float(part.replace('!', ''))
                print(wind_direction)
            elif '@' in part:
                wind_speed = float(part.replace('@', ''))
            elif '#' in part:
                solar_radiation = float(part.replace('#', ''))
            elif '%' in part:
                air_humidity = float(part.replace('%', ''))
            elif '&' in part:
                barometric_pressure = float(part.replace('&', ''))
            elif '*' in part:
                rain_gauge = float(part.replace('*', ''))
            elif '^' in part:
                air_temperature = float(part.replace('^', ''))
            elif '|' in part:
                npk = part.replace('|', '')  # NPK may be a string or have special formatting
            elif '?' in part:
                soil_moisture = float(part.replace('?', ''))
            elif '+' in part:
                electrical_conductivity = float(part.replace('+', ''))
            elif '~' in part:
                ph = float(part.replace('~', ''))
            elif '>' in part:
                salinity = float(part.replace('>', ''))
            elif '<' in part:
                soil_temperature = float(part.replace('<', ''))
            elif '_' in part:
                error_codes = part.replace('_', '')

        # Step 3: Fetch the device and farm information from the database using the IMEI or API Key
        try:
            device = Device.objects.get(imei_or_api_key=imei_or_api_key, owner=user)
            if device.device_type != 'conventional':
                raise ValueError("The device is not of type 'conventional'")
            
            farm_id = device.farm_id
            device_id = device.id

            # Get the parameters (sensors) selected for the device
            selected_parameters = device.parameters

            if selected_parameters:
                if 'air' not in selected_parameters:
                    # Set all air-related fields to None if not selected
                    wind_direction = wind_speed = solar_radiation = air_humidity = barometric_pressure = rain_gauge = air_temperature = None
                if 'soil' not in selected_parameters:
                    # Set all soil-related fields to None if not selected
                    npk = moisture = electrical_conductivity = ph = salinity = soil_temperature = None

            # Air parameters
            air_params = selected_parameters.get('air', [])
            print(air_params)
            soil_params = selected_parameters.get('soil', [])
            print(soil_params)
            
        except Device.DoesNotExist:
            raise ValueError(f"Device with IMEI/API Key '{imei_or_api_key}' not found or you do not have permission to access it")
        except KeyError:
            raise ValueError("Device does not have proper air or soil parameters set")

        # Air sensors check
        if 'Wind Direction' not in air_params:
            print('hello')
            wind_direction = None
        if 'Wind Speed' not in air_params:
            wind_speed = None
        if 'Solar Radiation' not in air_params:
            solar_radiation = None
        if 'Air Humidity' not in air_params:
            air_humidity = None
        if 'Barometric Pressure' not in air_params:
            barometric_pressure = None
        if 'Rain Gauge' not in air_params:
            rain_gauge = None
        if 'Air Temperature' not in air_params:
            air_temperature = None

        # Soil sensors check
        if 'NPK' not in soil_params:
            npk = None
        if 'Moisture' not in soil_params:
            soil_moisture = None
        if 'Electrical Conductivity' not in soil_params:
            electrical_conductivity = None
        if 'Ph' not in soil_params:
            ph = None
        if 'Salinity' not in soil_params:
            salinity = None
        if 'Temperature' not in soil_params:
            soil_temperature = None



        # Step 5: Save the data into the ConventionalSystem model
        conventional_data = ConventionalSystem.objects.create(
            farm_id=farm_id,
            device_id=device_id,
            hours=hours,
            minutes=minutes,
            day=day,
            month=month,
            device_location=device_location,
            wind_direction=wind_direction,
            wind_speed=wind_speed,
            solar_radiation=solar_radiation,
            air_humidity=air_humidity,
            barometric_pressure=barometric_pressure,
            rain_gauge=rain_gauge,
            air_temperature=air_temperature,
            npk=npk,
            moisture=soil_moisture,
            electrical_conductivity=electrical_conductivity,
            ph=ph,
            salinity=salinity,
            temperature=soil_temperature,
            error_codes=error_codes
        )

        return conventional_data

    except Exception as e:
        raise ValueError(f"Failed to parse and save conventional data: {str(e)}")

def hex_to_binary(hex_value, expected_length=None):
    """
    Convert a hexadecimal string to a binary string, optionally padding to the expected length.
    """
    if not hex_value:
        return None

    # Convert to binary and remove the '0b' prefix
    binary_value = bin(int(hex_value, 16))[2:]

    # Pad with leading zeros if an expected length is provided
    if expected_length:
        binary_value = binary_value.zfill(expected_length)

    return binary_value

def parse_and_save_control_panel_data(data_string, user):
    """
    Parse the incoming string and save it to the ControlPanelData model.
    String format: IMEIorAPIkey$Hour$Minutes$Day$Month$FFFF#$PPPP@$PPPP*$PPPP&$LLLL%$ec_
    """

    try:
        # Step 1: Split the string by the $ delimiter
        data_parts = data_string.split('$')

        imei_or_api_key = data_parts[0]
        hours = int(data_parts[1])
        minutes = int(data_parts[2])
        day = int(data_parts[3])
        month = int(data_parts[4])

        fan_status_hex = None
        water_pump_status_hex = None
        cooling_pump_status_hex = None
        misting_pump_status_hex = None
        light_status_hex = None
        
        for part in data_parts[5:]:
            if '#' in part:
                fan_status_hex = part.replace('#', '')
            elif '@' in part:
                water_pump_status_hex = part.replace('@', '')
            elif '*' in part:
                misting_pump_status_hex = part.replace('*', '')
            elif '&' in part:
                cooling_pump_status_hex = part.replace('&', '')
            elif '%' in part:
                light_status_hex = part.replace('%', '')


        error_code = data_parts[10].replace('_', '')  # Remove the trailing "_"

        # Convert hexadecimal values to binary
        fan_status_binary = hex_to_binary(fan_status_hex) if fan_status_hex else None
        water_pump_status_binary = hex_to_binary(water_pump_status_hex) if water_pump_status_hex else None
        misting_pump_status_binary = hex_to_binary(misting_pump_status_hex) if misting_pump_status_hex else None
        cooling_pump_status_binary = hex_to_binary(cooling_pump_status_hex) if cooling_pump_status_hex else None
        light_status_binary = hex_to_binary(light_status_hex) if light_status_hex else None

        # Step 2: Fetch the device and farm ID using the IMEI or API Key from the database
        try:
            device = Device.objects.get(imei_or_api_key=imei_or_api_key, owner=user)
            farm = Farm.objects.get(id=device.farm_id)
            farm_id = device.farm_id
            device_id = device.id
        except Device.DoesNotExist:
            raise ValueError(f"Device with IMEI/API Key '{imei_or_api_key}' not found or you do not have permission to access it")

        # Step 3: Save the parsed data to the ControlPanelData model
        control_panel_data = ControlPanel.objects.create(
            farm_id=farm_id,
            device_id=device_id,
            owner=user,
            hours=hours,
            minutes=minutes,
            day=day,
            month=month,
            fan_status=fan_status_binary,
            water_pump_status=water_pump_status_binary,
            misting_pump_status=misting_pump_status_binary,
            cooling_pump_status=cooling_pump_status_binary,
            light_status=light_status_binary,
            error_code=error_code
        )

        return control_panel_data

    except Exception as e:
        raise ValueError(f"Failed to parse and save control panel data: {str(e)}")


from datetime import timedelta,datetime, timezone
from django.conf import settings
import jwt

def generate_access_token(user_id):
    access_token_lifetime = settings.SIMPLE_JWT.get('ACCESS_TOKEN_LIFETIME', timedelta(minutes=15))
    payload = {
        'user_id': user_id,
        'exp': datetime.now(timezone.utc) + access_token_lifetime,
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

def generate_refresh_token(user_id):
    refresh_token_lifetime = settings.SIMPLE_JWT.get('REFRESH_TOKEN_LIFETIME', timedelta(days=7))
    payload = {
        'user_id': user_id,
        'exp': datetime.now(timezone.utc) + refresh_token_lifetime,
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

def decode_token(token):
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None  # Token has expired
    except jwt.InvalidTokenError:
        return None  # Token is invalid
