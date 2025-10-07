import requests

class PetFriends:
    def __init__(self):
        self.base_url = "https://petfriends.skillfactory.ru/"

    def get_api_key(self, email: str, password: str):
        headers = {
            'email': email,
            'password': password
        }
        response = requests.get(self.base_url + 'api/key', headers=headers)
        return response.status_code, response.json()

    def get_list_of_pets(self, auth_key: dict, filter: str = ''):
        headers = {'auth_key': auth_key['key']}
        params = {'filter': filter}
        response = requests.get(self.base_url + 'api/pets', headers=headers, params=params)
        return response.status_code, response.json()

    def add_new_pet_with_photo(self, auth_key: dict, name: str, animal_type: str, age: str, pet_photo: str):
        headers = {'auth_key': auth_key['key']}
        files = {'pet_photo': open(pet_photo, 'rb')}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        response = requests.post(self.base_url + 'api/pets', headers=headers, data=data, files=files)
        return response.status_code, response.json()

    def delete_pet(self, auth_key: dict, pet_id: str):
        headers = {'auth_key': auth_key['key']}
        response = requests.delete(self.base_url + f'api/pets/{pet_id}', headers=headers)
        return response.status_code, response.text

    def update_pet_info(self, auth_key: dict, pet_id: str, name: str, animal_type: str, age: str):
        headers = {'auth_key': auth_key['key']}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        response = requests.put(self.base_url + f'api/pets/{pet_id}', headers=headers, data=data)
        return response.status_code, response.json()

    # 🔷 Метод №1 по заданию 24.7.2 — добавить питомца без фото
    def create_pet_simple(self, auth_key: dict, name: str, animal_type: str, age: str):
        headers = {'auth_key': auth_key['key']}
        data = {'name': name, 'animal_type': animal_type, 'age': age}
        response = requests.post(self.base_url + 'api/create_pet_simple', headers=headers, data=data)
        return response.status_code, response.json()

    # 🔷 Метод №2 по заданию 24.7.2 — добавить фото к питомцу
    def add_pet_photo(self, auth_key: dict, pet_id: str, pet_photo: str):
        headers = {'auth_key': auth_key['key']}
        files = {'pet_photo': open(pet_photo, 'rb')}
        response = requests.post(self.base_url + f'api/pets/set_photo/{pet_id}', headers=headers, files=files)
        return response.status_code, response.json()
