import json
import os
import pprint

from useful_functions.gbn_calculation.get_rmse import get_rmse_rrmse

file_path = os.path.join('C:', os.sep, 'Users', 'psolovey.GSN07', 'Desktop', 'info_center',
                                            'back', 'info_center', 'logs', 'data_by_day.json')
with open(file_path) as f:
    data = json.load(f)


# Функция для преобразования строковых ключей во вложенном словаре в числовые
def convert_keys_to_int(nested_dict):
    return {int(key): value for key, value in nested_dict.items()}

# Преобразование всех вложенных словарей
for date_key, list_of_dicts in data.items():
    new_list_of_dicts = []
    for d in list_of_dicts:
        new_list_of_dicts.append(convert_keys_to_int(d))
    data[date_key] = new_list_of_dicts


pprint.pp(get_rmse_rrmse(data, 2, 24))