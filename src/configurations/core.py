import os
import dotenv

dotenv.load_dotenv()

class Config:
    def __init__(self) -> None:

        #secrets (no need to change)
        self.api_id = os.getenv("API_ID")
        self.api_hash = os.getenv("API_HASH")
        self.bot_token = os.getenv("BOT_TOKEN")

        #ids and links (things to change)
        self.channel_link = ""
        self.staff_group_id = 0
        self.bot_id = 0
        self.bot_username = ""

        #no need to change
        self.pending_submissions = {}
        self.user_state = {}
        self.info_msg_id = None

        self.mini_app_v = 1 #mini app version
        #DevNote: if you change mini app code, the changes will not be applied directly in 
        # telegram cause telegram caches the site code so if site url is same telegram
        # uses already chached code chnage this variable to see chnages in telegram
        # bumb it to 2 or get it back to 1 put any anumber different from current

        self.mini_app_url = f"https://<your-github-acc-name>.github.io/template-web-app/?v={self.mini_app_v}" #if u host on github pages
        self.file_server_url = "" #url for backend
