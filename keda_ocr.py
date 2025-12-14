from datetime import datetime
from wsgiref.handlers import format_date_time
from time import mktime
import hashlib
import base64
import hmac
from urllib.parse import urlencode
import json
import requests
import random
import io
import diy_win32

'''
1、通用文字识别,图像数据base64编码后大小不得超过10M
2、appid、apiSecret、apiKey请到讯飞开放平台控制台获取并填写到此demo中
3、支持中英文,支持手写和印刷文字。
4、在倾斜文字上效果有提升，同时支持部分生僻字的识别
'''

APPId = "481974cb"  # 控制台获取
APISecret = "ZGQ0NjJmMDgwYmUyNDM2NmE2YzM0M2Rh"  # 控制台获取
APIKey = "d2bbca6bb56460f869bfabce3f3bef84"  # 控制台获取

with open("images/keju/test-daan.png", "rb") as f:
    imageBytes = f.read()


class AssembleHeaderException(Exception):
    def __init__(self, msg):
        self.message = msg


class Url:
    def __init__(self, host, path, schema):
        self.host = host
        self.path = path
        self.schema = schema
        pass


# calculate sha256 and encode to base64
def sha256base64(data):
    sha256 = hashlib.sha256()
    sha256.update(data)
    digest = base64.b64encode(sha256.digest()).decode(encoding='utf-8')
    return digest


def parse_url(requset_url):
    stidx = requset_url.index("://")
    host = requset_url[stidx + 3:]
    schema = requset_url[:stidx + 3]
    edidx = host.index("/")
    if edidx <= 0:
        raise AssembleHeaderException("invalid request url:" + requset_url)
    path = host[edidx:]
    host = host[:edidx]
    u = Url(host, path, schema)
    return u


# build websocket auth request url
def assemble_ws_auth_url(requset_url, method="POST", api_key="", api_secret=""):
    u = parse_url(requset_url)
    host = u.host
    path = u.path
    now = datetime.now()
    date = format_date_time(mktime(now.timetuple()))
    # print(date)
    # date = "Thu, 12 Dec 2019 01:57:27 GMT"
    signature_origin = "host: {}\ndate: {}\n{} {} HTTP/1.1".format(host, date, method, path)
    # print(signature_origin)
    signature_sha = hmac.new(api_secret.encode('utf-8'), signature_origin.encode('utf-8'),
                             digestmod=hashlib.sha256).digest()
    signature_sha = base64.b64encode(signature_sha).decode(encoding='utf-8')
    authorization_origin = "api_key=\"%s\", algorithm=\"%s\", headers=\"%s\", signature=\"%s\"" % (
        api_key, "hmac-sha256", "host date request-line", signature_sha)
    authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
    # print(authorization_origin)
    values = {
        "host": host,
        "date": date,
        "authorization": authorization
    }

    return requset_url + "?" + urlencode(values)


def send_request(image_bytes):
    url = 'https://api.xf-yun.com/v1/private/sf8e6aca1'

    body = {
        "header": {
            "app_id": APPId,
            "status": 3
        },
        "parameter": {
            "sf8e6aca1": {
                "category": "ch_en_public_cloud",
                "result": {
                    "encoding": "utf8",
                    "compress": "raw",
                    "format": "json"
                }
            }
        },
        "payload": {
            "sf8e6aca1_data_1": {
                "encoding": "jpg",
                "image": str(base64.b64encode(image_bytes), 'UTF-8'),
                "status": 3
            }
        }
    }

    request_url = assemble_ws_auth_url(url, "POST", APIKey, APISecret)

    headers = {'content-type': "application/json", 'host': 'api.xf-yun.com', 'app_id': APPId}
    # print(request_url)
    response = requests.post(request_url, data=json.dumps(body), headers=headers)
    # print(response)
    # print(response.content)

    # print("resp=>" + response.content.decode())
    temp_result = json.loads(response.content.decode())

    final_result_str = base64.b64decode(temp_result['payload']['result']['text']).decode()
    final_result_str = final_result_str.replace(" ", "").replace("\n", "").replace("\t", "").strip()
    final_result_json = json.loads(final_result_str)
    # print("text字段Base64解码后=>" + final_result_str)
    # print(final_result_json)

    return final_result_json


def screenshot_and_ocr(hwnd, region=None):
    """
        使用 科大 进行 OCR 识别

        Args:
            region: 截图区域 (left, top, width, height)
        """
    try:
        # 截图
        # screenshot = pyautogui.screenshot(region=region)
        screenshot = diy_win32.capture_window_region(hwnd, region)

        # 将 PIL Image 转换为 OpenCV 格式
        img_byte_arr = io.BytesIO()

        screenshot.save(img_byte_arr, format='PNG')

        # 文字识别
        img_bytes = img_byte_arr.getvalue()
        img_byte_arr.close()

        return send_request(img_bytes)

    except Exception as e:
        print(f"识别失败: {e}")
        return ""


def get_question(hwnd, region=None):
    result_json = screenshot_and_ocr(hwnd, region)
    text = ""
    for page in result_json["pages"]:
        for line in page["lines"]:
            text = text + line["content"]
    print(text)
    return text


def get_answer_index(hwnd, region, answer_str):
    result_json = screenshot_and_ocr(hwnd, region)
    index = 0
    content_list = []
    for page in result_json["pages"]:
        for line in page["lines"]:
            index = index + 1
            content_list.append(line["content"])
            if line["content"] == answer_str:
                return index
    print(answer_str, content_list)
    return random.randrange(1, 5)

# send_request(imageBytes)
