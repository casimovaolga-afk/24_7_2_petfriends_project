import requests
import pytest
import os

# ---- УЧЁТНЫЕ ДАННЫЕ ДЛЯ ТЕСТИРОВАНИЯ ----
VALID_EMAIL = "casimovaol@mail.ru"
VALID_PASSWORD = "404Error"

BASE_URL = "https://petfriends.skillfactory.ru/"


class PetFriends:
    def __init__(self):
        self.base_url = BASE_URL

    def _get_json(self, response):
        try:
            return response.json()
        except:
            return response.text

    def get_api_key(self, email, password):
        headers = {'email': email, 'password': password}
        res = requests.get(self.base_url + "api/key", headers=headers)
        return res.status_code, self._get_json(res)

    def get_list_of_pets(self, auth_key, filter=""):
        headers = {'auth_key': auth_key['key']}
        params = {'filter': filter}
        res = requests.get(self.base_url + "api/pets", headers=headers, params=params)
        return res.status_code, self._get_json(res)

    def add_new_pet_with_photo(self, auth_key, name, animal_type, age, pet_photo):
        headers = {'auth_key': auth_key['key']}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        files = {'pet_photo': open(pet_photo, 'rb')}
        res = requests.post(self.base_url + "api/pets", headers=headers, data=data, files=files)
        return res.status_code, self._get_json(res)

    def create_pet_simple(self, auth_key, name, animal_type, age):
        headers = {'auth_key': auth_key['key']}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        res = requests.post(self.base_url + "api/create_pet_simple", headers=headers, data=data)
        return res.status_code, self._get_json(res)

    def add_pet_photo(self, auth_key, pet_id, pet_photo):
        headers = {'auth_key': auth_key['key']}
        files = {'pet_photo': open(pet_photo, 'rb')}
        res = requests.post(self.base_url + f"api/pets/set_photo/{pet_id}", headers=headers, files=files)
        return res.status_code, self._get_json(res)

    def delete_pet(self, auth_key, pet_id):
        headers = {'auth_key': auth_key['key']}
        res = requests.delete(self.base_url + f"api/pets/{pet_id}", headers=headers)
        return res.status_code, self._get_json(res)

    def update_pet_info(self, auth_key, pet_id, name, animal_type, age):
        headers = {'auth_key': auth_key['key']}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        res = requests.put(self.base_url + f"api/pets/{pet_id}", headers=headers, data=data)
        return res.status_code, self._get_json(res)


pf = PetFriends()


# ---------- ТЕСТЫ ----------

def test_get_api_key_success():
    status, result = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    assert status == 200
    assert 'key' in result


def test_get_api_key_invalid_password():
    status, result = pf.get_api_key(VALID_EMAIL, "wrongpass")
    assert status == 403


def test_create_pet_simple_valid_data():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    status, result = pf.create_pet_simple(auth_key, "Мурка", "кошка", "2")
    assert status == 200
    assert result['name'] == "Мурка"


def test_create_pet_simple_empty_name():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    status, result = pf.create_pet_simple(auth_key, "", "собака", "3")
    assert status in [200, 400]


def test_get_all_pets():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    status, result = pf.get_list_of_pets(auth_key)
    assert status == 200
    assert 'pets' in result


def test_add_pet_with_photo():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    photo = "dog.jpg"
    if not os.path.exists(photo):
        pytest.skip("Файл dog.jpg не найден")
    status, result = pf.add_new_pet_with_photo(auth_key, "Шарик", "пёс", "5", photo)
    assert status == 200
    assert 'pet_photo' in result


def test_add_pet_photo():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    if not pets['pets']:
        pf.create_pet_simple(auth_key, "БезФото", "мышь", "1")
        _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    pet_id = pets['pets'][0]['id']
    photo = "dog.jpg"
    if not os.path.exists(photo):
        pytest.skip("Файл dog.jpg не найден")
    status, result = pf.add_pet_photo(auth_key, pet_id, photo)
    assert status == 200
    assert 'pet_photo' in result


def test_delete_pet():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    if not pets['pets']:
        pf.create_pet_simple(auth_key, "Удалим", "собака", "4")
        _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    pet_id = pets['pets'][0]['id']
    status, _ = pf.delete_pet(auth_key, pet_id)
    assert status == 200


def test_update_pet_info():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    if not pets['pets']:
        pf.create_pet_simple(auth_key, "ДляОбновления", "собака", "3")
        _, pets = pf.get_list_of_pets(auth_key, "my_pets")
    pet_id = pets['pets'][0]['id']
    status, result = pf.update_pet_info(auth_key, pet_id, "Рекс", "волк", "6")
    assert status == 200
    assert result['name'] == "Рекс"


def test_create_pet_invalid_age():
    _, auth_key = pf.get_api_key(VALID_EMAIL, VALID_PASSWORD)
    status, result = pf.create_pet_simple(auth_key, "Баг", "кот", "-10")
    assert status in [200, 400]
