
def profile_parser(root):
    control_objects = root.findall('.//control-object')

    for control_object in control_objects:

        aor_code = control_object.get('code')
        aor_name = control_object.get('name')
        aor_time_zone = control_object.get('zone')


        # Извлеките параметры
        params = control_object.find('params')
        if params is not None:
            for interval in params.findall('interval'):
                start_date = interval.get('start_date')
                end_date = interval.get('end_date')
                duration = interval.get('duration')
                volume = interval.get('volume')

        # Извлеките сертифицированные данные
        certified_volume = control_object.find('certified_volume').text
        certified_duration = control_object.find('certified_duration').text

        # Извлеките данные о regulation-object
        regulation_objects = control_object.findall('.//regulation-object')
        for regulation_object in regulation_objects:
            or_code = regulation_object.get('code')
            or_name = regulation_object.get('name')


