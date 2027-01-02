#!/usr/bin/env python3
"""Capture README screenshots against a running local server."""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8000'
OUT = Path(__file__).resolve().parents[1] / 'docs' / 'screenshots'
VIEWPORT = {'width': 1440, 'height': 900}


def shot(page, name, full_page=True):
    path = OUT / name
    page.screenshot(path=str(path), full_page=full_page)
    print(f'wrote {path.name} ({path.stat().st_size // 1024} KB)')


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport=VIEWPORT, device_scale_factor=1)
        page = context.new_page()

        # Guest: home (all products) + login + register
        page.goto(f'{BASE}/', wait_until='networkidle')
        page.wait_for_selector('.product-card')
        shot(page, '01-home-catalog.png')

        page.goto(f'{BASE}/login/', wait_until='networkidle')
        page.wait_for_selector('.login-card')
        shot(page, '02-login.png')

        page.goto(f'{BASE}/register/', wait_until='networkidle')
        page.wait_for_selector('.login-card')
        shot(page, '03-register.png')

        # Customer: Emily
        page.goto(f'{BASE}/login/', wait_until='networkidle')
        page.fill('input[name="username"]', 'emily.brooks@gmail.com')
        page.fill('input[name="password"]', 'test123')
        page.click('button[type="submit"]')
        page.wait_for_url('**/orders/**')

        page.goto(f'{BASE}/orders/', wait_until='networkidle')
        page.wait_for_selector('.page-header')
        shot(page, '04-orders-list.png')

        page.goto(f'{BASE}/orders/6/', wait_until='networkidle')
        page.wait_for_selector('.detail-card')
        shot(page, '05-order-detail.png')

        page.click('#help-open')
        page.wait_for_selector('#chat-box.visible')
        shot(page, '06-order-chat.png', full_page=False)

        # Cart with an item
        page.goto(f'{BASE}/', wait_until='networkidle')
        page.locator('form[action*="/cart/add/"]').first.locator('button').click()
        page.wait_for_url('**/')
        page.goto(f'{BASE}/cart/', wait_until='networkidle')
        page.wait_for_selector('.summary-card')
        shot(page, '07-cart-checkout.png')

        # Staff: admin
        page.goto(f'{BASE}/logout/', wait_until='networkidle')
        # LogoutView is POST-only; do it via form on any page
        page.goto(f'{BASE}/', wait_until='networkidle')
        if page.locator('button:has-text("Logout")').count():
            page.locator('form[action*="logout"]').evaluate('f => f.submit()')
            page.wait_for_load_state('networkidle')

        page.goto(f'{BASE}/login/', wait_until='networkidle')
        page.fill('input[name="username"]', 'admin')
        page.fill('input[name="password"]', 'test123')
        page.click('button[type="submit"]')
        page.wait_for_url('**/orders/**')

        page.goto(f'{BASE}/support/dashboard/', wait_until='networkidle')
        page.wait_for_selector('table')
        shot(page, '08-support-dashboard.png')

        page.goto(f'{BASE}/support/conversation/12/', wait_until='networkidle')
        page.wait_for_selector('text=Conversation #12')
        shot(page, '09-conversation-agent-logs.png', full_page=False)

        browser.close()


if __name__ == '__main__':
    main()
