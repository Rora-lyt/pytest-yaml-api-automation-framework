import pytest
import requests
from debug_talk import DubugTalk
from common.yaml_util import clear_extract_file
from common.yaml_util import write_extract_file

@pytest.fixture(scope='session',autouse=True)
def clear_extract():
    clear_extract_file()

@pytest.fixture(scope='session',autouse=True)
def test_get_Authorization():
    base_url = DubugTalk().get_base_url('cms_url')
    url = base_url+'/api/v1/auth/requesttoken'
    json = ""
    res = requests.post(url,json=json)
    data = {'Authorization': 'Bearer '+res.text}
    write_extract_file(data)