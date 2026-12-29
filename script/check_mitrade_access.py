"""Kiểm tra xem Playwright có truy cập được Mitrade không, hay bị chặn/xác thực bot.

Script CHỈ phát hiện và báo cáo. Nó không cố vượt qua CAPTCHA hay các cơ chế
chống bot: không dùng stealth, không giả fingerprint, không tự giải captcha.

Cách chạy:
  python script/check_mitrade_access.py              # headless
  python script/check_mitrade_access.py --headed     # mở trình duyệt thật để xem
  python script/check_mitrade_access.py --url https://www.mitrade.com/

Kiểm tra trạng thái ĐÃ ĐĂNG NHẬP (bạn tự đăng nhập bằng tay, script chỉ lưu session):
  python script/check_mitrade_access.py --login        # B1: mở trình duyệt, bạn tự login rồi nhấn Enter
  python script/check_mitrade_access.py --use-session  # B2: chạy kiểm tra với session đã lưu

File session (cookie + localStorage) tương đương quyền truy cập tài khoản.
Không commit, không chia sẻ. Mặc định file nằm trong /media/ (đã có trong .gitignore).

Lần đầu cần cài trình duyệt cho Playwright:
  playwright install chromium
"""

import argparse
import json
import os
from datetime import datetime

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

DEFAULT_URL = "https://www.barchart.com/futures/quotes/RMH27/options/mar-27?futuresOptionsView=merged&moneyness=allRows"
DEFAULT_OUTPUT_DIR = "D:/PER_WORKSPACE/scan_document/media/mitrade_check"
DEFAULT_STATE_PATH = os.path.join(DEFAULT_OUTPUT_DIR, "mitrade_session_state.json")

# Selector của màn hình đăng nhập: còn thấy thì nghĩa là CHƯA đăng nhập
LOGIN_SCREEN_SELECTORS = [
    "input[type='password']",
    "button:has-text('Google')",
    "text=/sign in with google/i",
    "text=/log in to mitrade/i",
]

# Dấu hiệu của các dịch vụ chống bot / CAPTCHA phổ biến
# (tìm trong HTML, URL request, iframe, cookie)
BOT_PROTECTION_SIGNATURES = {
    "cloudflare_challenge": [
        "challenges.cloudflare.com",
        "cf-chl",
        "cf_chl_opt",
        "challenge-platform",
        "just a moment...",
        "attention required! | cloudflare",
        "checking your browser",
    ],
    "cloudflare_turnstile": ["cf-turnstile", "turnstile/v0"],
    "google_recaptcha": ["google.com/recaptcha", "g-recaptcha", "recaptcha/api"],
    "hcaptcha": ["hcaptcha.com", "h-captcha"],
    "geetest": ["geetest", "gt4.js", "gcaptcha4"],
    "tencent_captcha": ["turing.captcha.qcloud.com", "captcha.qq.com", "tcaptcha"],
    "netease_captcha": ["dun.163.com", "necaptcha", "nos.netease.com/captcha"],
    "aliyun_captcha": ["aliyuncaptcha", "captcha-open.aliyuncs.com", "nocaptcha"],
    "datadome": ["datadome", "captcha-delivery.com"],
    "perimeterx": ["px-captcha", "perimeterx", "/px/client"],
    "akamai_bot_manager": ["_abck", "bm_sz", "akam/"],
    "generic_block_text": [
        "access denied",
        "are you a robot",
        "verify you are human",
        "unusual traffic",
        "request blocked",
    ],
}

# Cookie đặc trưng của các hệ thống chống bot
BOT_PROTECTION_COOKIES = {
    "cf_clearance": "cloudflare_challenge_passed",
    "__cf_bm": "cloudflare_bot_management",
    "_abck": "akamai_bot_manager",
    "bm_sz": "akamai_bot_manager",
    "datadome": "datadome",
    "_px3": "perimeterx",
    "_pxvid": "perimeterx",
}

# Selector cho thấy trang đã tải bình thường (form đăng nhập / giao diện app)
NORMAL_PAGE_SELECTORS = [
    "input[type='password']",
    "input[type='email']",
    "input[name*='account' i]",
    "input[placeholder*='mail' i]",
    "button:has-text('Log in')",
    "button:has-text('Login')",
    "button:has-text('Đăng nhập')",
    "canvas",
]


def _find_signatures(text, source_name):
  """Tìm các dấu hiệu chống bot trong một chuỗi text."""
  found = []
  lowered = (text or "").lower()
  for provider, patterns in BOT_PROTECTION_SIGNATURES.items():
    for pattern in patterns:
      if pattern in lowered:
        found.append({"provider": provider, "pattern": pattern, "source": source_name})
  return found


def _any_visible(page, selectors):
  """Trả về danh sách selector đang hiển thị trên trang."""
  visible = []
  for selector in selectors:
    try:
      if page.locator(selector).first.is_visible(timeout=1000):
        visible.append(selector)
    except PlaywrightError:
      pass
  return visible


def save_mitrade_session(url=DEFAULT_URL, state_path=DEFAULT_STATE_PATH):
  """Mở trình duyệt có giao diện để BẠN tự đăng nhập, sau đó lưu session.

  Script không nhập mật khẩu và không xử lý captcha. Mọi bước đăng nhập
  (Google, 2FA, captcha nếu có) đều do bạn tự làm trên cửa sổ trình duyệt.
  Khi đã vào được giao diện trade, quay lại console và nhấn Enter.

  Returns:
    str | None: Đường dẫn file session đã lưu, hoặc None nếu bị huỷ.
  """
  os.makedirs(os.path.dirname(state_path), exist_ok=True)

  with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=60_000)

    print("=" * 70)
    print("Hãy tự đăng nhập Mitrade trên cửa sổ trình duyệt vừa mở.")
    print("Nếu Google báo 'This browser or app may not be secure', hãy dùng")
    print("email/mật khẩu Mitrade hoặc quét QR bằng app Mitrade thay cho Google.")
    print("=" * 70)
    answer = input("Đã vào được giao diện trade? Nhấn Enter để lưu session (gõ 'q' để huỷ): ")

    if answer.strip().lower() == "q":
      print("Đã huỷ, không lưu session.")
      context.close()
      browser.close()
      return None

    still_login_screen = _any_visible(page, LOGIN_SCREEN_SELECTORS)
    if still_login_screen:
      print(f"Cảnh báo: vẫn thấy phần tử đăng nhập {still_login_screen}, session có thể chưa hợp lệ.")

    context.storage_state(path=state_path)
    context.close()
    browser.close()

  print(f"Đã lưu session vào: {state_path}")
  print("KHÔNG chia sẻ hoặc commit file này.")
  return state_path


def check_mitrade_access(
    url=DEFAULT_URL,
    headless=True,
    wait_seconds=10,
    timeout_seconds=45,
    output_dir=DEFAULT_OUTPUT_DIR,
    storage_state_path=None,
):
  """Mở Mitrade bằng Playwright (Chromium) và báo cáo có bị chặn/xác thực bot không.

  Args:
    url: Trang cần kiểm tra.
    headless: True = chạy ẩn; False = hiện trình duyệt.
    wait_seconds: Thời gian chờ sau khi tải để JS/challenge kịp hiển thị.
    timeout_seconds: Timeout tối đa khi điều hướng.
    output_dir: Thư mục lưu screenshot, HTML và report JSON.
    storage_state_path: File session do `save_mitrade_session` tạo ra.
      Nếu truyền vào, trang sẽ được mở ở trạng thái đã đăng nhập.

  Returns:
    dict: Kết quả kiểm tra, gồm `verdict` là một trong các giá trị
      "ACCESSIBLE", "BOT_CHALLENGE_DETECTED", "BLOCKED", "UNCLEAR", "ERROR".
  """
  os.makedirs(output_dir, exist_ok=True)
  timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
  mode = "headless" if headless else "headed"

  result = {
      "url": url,
      "mode": mode,
      "checked_at": datetime.now().isoformat(timespec="seconds"),
      "http_status": None,
      "final_url": None,
      "page_title": None,
      "server_headers": {},
      "navigator_webdriver": None,
      "session_used": bool(storage_state_path),
      "login_screen_elements": [],
      "logged_in_guess": None,
      "signatures_found": [],
      "bot_cookies_found": [],
      "captcha_iframes": [],
      "normal_page_elements": [],
      "failed_requests": [],
      "screenshot": None,
      "html_dump": None,
      "verdict": None,
      "notes": [],
  }

  request_urls = []

  with sync_playwright() as p:
    browser = p.chromium.launch(headless=headless)
    context_kwargs = {"viewport": {"width": 1440, "height": 900}, "locale": "en-US"}
    if storage_state_path:
      if not os.path.exists(storage_state_path):
        browser.close()
        raise FileNotFoundError(
            f"Không thấy file session {storage_state_path}. Chạy với --login trước."
        )
      context_kwargs["storage_state"] = storage_state_path
    context = browser.new_context(**context_kwargs)
    page = context.new_page()

    page.on("request", lambda req: request_urls.append(req.url))
    page.on(
        "requestfailed",
        lambda req: result["failed_requests"].append(
            {"url": req.url[:200], "error": req.failure}
        ),
    )

    try:
      # 1. Điều hướng
      response = page.goto(
          url, wait_until="domcontentloaded", timeout=timeout_seconds * 1000
      )
      if response is not None:
        result["http_status"] = response.status
        headers = response.headers
        for key in ("server", "cf-ray", "cf-mitigated", "x-cache", "via", "x-datadome"):
          if key in headers:
            result["server_headers"][key] = headers[key]

      # 2. Chờ cho JS / challenge (nếu có) hiển thị
      try:
        page.wait_for_load_state("networkidle", timeout=wait_seconds * 1000)
      except PlaywrightTimeoutError:
        result["notes"].append("Trang chưa networkidle (bình thường với web app realtime).")
      page.wait_for_timeout(wait_seconds * 1000)

      result["final_url"] = page.url
      result["page_title"] = page.title()
      result["navigator_webdriver"] = page.evaluate("() => navigator.webdriver")

      # 3. Tìm dấu hiệu chống bot trong HTML, title, URL request
      html = page.content()
      result["signatures_found"] += _find_signatures(html, "html")
      result["signatures_found"] += _find_signatures(result["page_title"], "title")
      for req_url in set(request_urls):
        result["signatures_found"] += _find_signatures(req_url, f"request:{req_url[:120]}")

      # 4. Iframe captcha
      for frame in page.frames:
        if frame.url and _find_signatures(frame.url, "iframe"):
          result["captcha_iframes"].append(frame.url[:200])

      # 5. Cookie chống bot
      for cookie in context.cookies():
        if cookie["name"] in BOT_PROTECTION_COOKIES:
          result["bot_cookies_found"].append(
              {"name": cookie["name"], "meaning": BOT_PROTECTION_COOKIES[cookie["name"]]}
          )

      # 6. Các phần tử cho thấy trang tải bình thường
      result["normal_page_elements"] = _any_visible(page, NORMAL_PAGE_SELECTORS)

      # 6b. Đoán trạng thái đăng nhập
      result["login_screen_elements"] = _any_visible(page, LOGIN_SCREEN_SELECTORS)
      result["logged_in_guess"] = not result["login_screen_elements"]
      if storage_state_path and result["login_screen_elements"]:
        result["notes"].append(
            "Đã nạp session nhưng vẫn thấy màn hình đăng nhập: session hết hạn "
            "hoặc Mitrade không chấp nhận session ở trình duyệt tự động."
        )

      # 7. Lưu bằng chứng
      screenshot_path = os.path.join(output_dir, f"mitrade_{mode}_{timestamp}.png")
      page.screenshot(path=screenshot_path, full_page=True)
      result["screenshot"] = screenshot_path

      html_path = os.path.join(output_dir, f"mitrade_{mode}_{timestamp}.html")
      with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
      result["html_dump"] = html_path

    except PlaywrightTimeoutError:
      result["verdict"] = "ERROR"
      result["notes"].append(f"Timeout sau {timeout_seconds}s khi mở trang.")
    except PlaywrightError as e:
      result["verdict"] = "ERROR"
      result["notes"].append(f"Lỗi Playwright: {e}")
    finally:
      context.close()
      browser.close()

  # Bỏ trùng các signature (cùng provider + pattern)
  unique, seen = [], set()
  for sig in result["signatures_found"]:
    key = (sig["provider"], sig["pattern"])
    if key not in seen:
      seen.add(key)
      unique.append(sig)
  result["signatures_found"] = unique

  if result["verdict"] is None:
    result["verdict"] = _make_verdict(result)

  report_path = os.path.join(output_dir, f"mitrade_{mode}_{timestamp}.json")
  with open(report_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
  result["report"] = report_path

  return result


def _make_verdict(result):
  """Kết luận từ các dấu hiệu thu thập được."""
  status = result["http_status"] or 0
  # Akamai/Cloudflare cookie đơn thuần chỉ là bot management chạy ngầm,
  # chưa chắc đã có challenge hiển thị cho người dùng.
  challenge_providers = {
      s["provider"]
      for s in result["signatures_found"]
      if s["provider"] not in ("akamai_bot_manager", "generic_block_text")
  }
  blocked_text = any(
      s["provider"] == "generic_block_text" for s in result["signatures_found"]
  )

  if result["server_headers"].get("cf-mitigated") == "challenge":
    return "BOT_CHALLENGE_DETECTED"
  if status in (401, 403, 429, 503) and not result["normal_page_elements"]:
    return "BLOCKED"
  if result["captcha_iframes"] or (challenge_providers and not result["normal_page_elements"]):
    return "BOT_CHALLENGE_DETECTED"
  if blocked_text and not result["normal_page_elements"]:
    return "BLOCKED"
  if result["normal_page_elements"]:
    if challenge_providers:
      result["notes"].append(
          "Trang tải được nhưng có script captcha được nạp sẵn "
          "(thường chỉ hiện khi đăng nhập hoặc khi hệ thống nghi ngờ)."
      )
    return "ACCESSIBLE"
  return "UNCLEAR"


def print_report(result):
  """In kết quả ra console cho dễ đọc."""
  print("=" * 70)
  print(f"MITRADE ACCESS CHECK ({result['mode']}) - {result['checked_at']}")
  print("=" * 70)
  print(f"URL            : {result['url']}")
  print(f"Final URL      : {result['final_url']}")
  print(f"HTTP status    : {result['http_status']}")
  print(f"Title          : {result['page_title']}")
  print(f"Server headers : {result['server_headers']}")
  print(f"navigator.webdriver: {result['navigator_webdriver']}")
  print(f"Session used   : {result['session_used']}")
  print(f"Logged in?     : {result['logged_in_guess']} (login elements: {result['login_screen_elements'] or 'không'})")
  print(f"Normal elements: {result['normal_page_elements'] or 'không thấy'}")
  print(f"Captcha iframes: {result['captcha_iframes'] or 'không có'}")
  print(f"Bot cookies    : {[c['name'] for c in result['bot_cookies_found']] or 'không có'}")
  print("Signatures     :")
  if result["signatures_found"]:
    for sig in result["signatures_found"]:
      print(f"  - {sig['provider']:<22} '{sig['pattern']}'  ({sig['source'][:60]})")
  else:
    print("  không có")
  for note in result["notes"]:
    print(f"Note           : {note}")
  print(f"Screenshot     : {result['screenshot']}")
  print(f"Report JSON    : {result.get('report')}")
  print("-" * 70)
  print(f"==> VERDICT: {result['verdict']}")
  print("=" * 70)


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Kiểm tra truy cập Mitrade bằng Playwright")
  parser.add_argument("--url", default=DEFAULT_URL)
  parser.add_argument("--headed", action="store_true", help="Hiện trình duyệt")
  parser.add_argument("--wait", type=int, default=10, help="Giây chờ sau khi tải trang")
  parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
  parser.add_argument("--login", action="store_true", help="Tự đăng nhập bằng tay và lưu session")
  parser.add_argument("--use-session", action="store_true", help="Kiểm tra bằng session đã lưu")
  parser.add_argument("--state-path", default=DEFAULT_STATE_PATH)
  args = parser.parse_args()

  if args.login:
    save_mitrade_session(url=args.url, state_path=args.state_path)
  else:
    report = check_mitrade_access(
        url=args.url,
        headless=not args.headed,
        wait_seconds=args.wait,
        output_dir=args.output_dir,
        storage_state_path=args.state_path if args.use_session else None,
    )
    print_report(report)
