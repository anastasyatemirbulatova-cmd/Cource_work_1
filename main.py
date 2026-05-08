import json
import io
import logging
import os
from typing import Dict, Any

from dotenv import load_dotenv
import requests

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class IpifyAPI:

    @staticmethod
    def get_ip() -> str:
        response = requests.get('https://api.ipify.org?format=json', timeout=10)
        response.raise_for_status()
        return response.json()['ip']


class IpinfoAPI:

    @staticmethod
    def get_geo(ip: str) -> Dict[str, Any]:
        response = requests.get(f'https://ipinfo.io/{ip}/json', timeout=10)
        response.raise_for_status()
        return response.json()


class YandexDiskAPI:

    BASE_URL = 'https://cloud-api.yandex.net/v1/disk'

    def __init__(self, token: str):
        self.headers = {'Authorization': f'OAuth {token}'}

    def create_folder(self, path: str) -> None:
        response = requests.put(f'{self.BASE_URL}/resources?path={path}',
                                headers=self.headers, timeout=10)
        response.raise_for_status()

    def upload_json(self, data: Dict[str, Any], disk_path: str) -> None:
        upload_url_resp = requests.get(
            f'{self.BASE_URL}/resources/upload?path={disk_path}&overwrite=true',
            headers=self.headers, timeout=10
        )
        upload_url = upload_url_resp.json()['href']

        json_bytes = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
        json_buffer = io.BytesIO(json_bytes)

        requests.put(upload_url, files={'file': ('ip_data.json', json_buffer, 'application/json')},
                     timeout=30)


def main() -> None:
    token = os.getenv('YANDEX_DISK_TOKEN')
    if not token:
        logger.error('YANDEX_DISK_TOKEN не найден')
        return

    try:
        ip = IpifyAPI.get_ip()
        geo = IpinfoAPI.get_geo(ip)
        data = {'ip': ip, 'geo': geo}

        disk = YandexDiskAPI(token)
        disk.create_folder('ip_info')
        disk.upload_json(data, 'ip_info/ip_data.json')

        logger.info('Готово!')
    except Exception as e:
        logger.error(f'Ошибка: {e}')


if __name__ == '__main__':
    main()