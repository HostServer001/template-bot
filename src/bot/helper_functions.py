import requests
from io import BytesIO
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..configurations import config
from ..image_manipulation import make_zones
from .messages import staff_message
from .buttons import staff_primary_buttons

def upload_to_tmpfiles(file) -> str:
    """
    This function is now useless cause a flask server will be up on which will do the
    same thing what tempfiles does

    Uploads a file to tmpfiles.org and returns the download URL.

    Args:
        file: A file path (str) or bytes object representing the file to upload.

    Returns:
        str: The secure HTTPS download URL for the uploaded file.
    """
    url = "https://tmpfiles.org/api/v1/upload"

    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retry))

    if isinstance(file, bytes):
        files = {"file": ("image.jpg", file, "image/jpeg")}
    else:
        files = {"file": open(file, "rb")}

    response = session.post(url, files=files, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    response.raise_for_status()

    temp_url = response.json()["data"]["url"]
    temp_url = temp_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")
    
    return temp_url.replace("http://", "https://")

def upload_to_myserver(file, server_url: str) -> str:
    """
    Uploads a file to a custom server and returns the download URL.

    Args:
        file: A file path (str) or bytes object representing the file to upload.
        server_url (str): The base URL of the server where the file will be uploaded.

    Returns:
        str: The download URL for the uploaded file on the custom server.

    DevNote:
        The coustom server is a flask app running on railway which has two api endpoints
        one for downlaod and other for upload. Bot downloads the user sent photo uploads
        to the flask server, flask server returns a url. This url is passes to mini app 
        as image_url mini app downloads the file through download api and user are able
        see the image in mini app.

        Note image_hash is md5 hash of image_url and not of the image itself.
        This is done telegram compress files when we upload them as non-document files
        mismatch in compression can result in two different hashes.
    """
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    
    if isinstance(file, bytes):
        files = {"file": ("image.jpg", file, "image/jpeg")}
    else:
        files = {"file": open(file, "rb")}
    
    response = session.post(f"{server_url}/upload", files=files, timeout=15)
    response.raise_for_status()
    
    token = response.json()["token"]
    return f"{server_url}/download/{token}"

def get_pil_image_buffer(img:Image.Image):
    """
    Converts a PIL Image object into a BytesIO buffer for easy transmission.

    Args:
        img (Image.Image): The PIL Image object to convert.

    Returns:
        BytesIO: A buffer containing the image data in JPEG format.
    """
    buf = BytesIO()
    buf.name = "preview.jpg" #DevNote: so that tg dosent see it as doc
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf

async def send_to_staff(data, bot, sender_id, sender_entity):
    """
    Sends processed image data to a staff group for review.

    Args:
        data: The image data to be processed and sent.
        bot: The bot instance used to send the message.
        sender_id: The ID of the sender for reference.
        sender_entity: The entity information of the sender.
    """
    zoned_img = make_zones(data)
    img_buf = get_pil_image_buffer(zoned_img)
    #DevNote: above two line are how text boxes are created on demand
    # in future if want to use make_zone function the data = await template_db.get(image_hash)

    await bot.send_message(
        config.staff_group_id,
        file=img_buf,
        message=staff_message(sender_id, sender_entity, data),
        buttons=staff_primary_buttons
    )

def custom_message_parser(message):
    """
    Parses a custom message format to extract an image hash and sender ID.

    Args:
        message (str): The message text containing the image hash and sender ID.

    Returns:
        tuple: A tuple containing the image hash (str) and sender ID (int), or (None, None) if parsing fails.
    """
    # parse image_hash and sender_id from the message text
    import re
    match = re.search(r'\[(.+?)\|(\d+)\]', message)
    if not match:
        return None, None
    image_hash = match.group(1)
    sender_id = int(match.group(2))
    return image_hash, sender_id
