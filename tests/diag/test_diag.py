import json

from conduit.data import new_article, new_user
from conduit.pages import LoginPage
from conduit.settings import settings


def test_diag(api, browser):
    out = {}
    u = api.register_and_login(new_user(settings.password))
    t0 = u.token
    out["me_t0"] = api.current_user(t0).status
    slug = api.create_article(t0, new_article()).json()["article"]["slug"]
    out["get_t0"] = api.get_article(slug, t0).status
    out["get_none"] = api.get_article(slug, None).status
    other = api.register_and_login(new_user(settings.password))
    out["other_get"] = api.get_article(slug, other.token).status
    out["get_after_other_register"] = api.get_article(slug, t0).status
    out["other_put"] = api.update_article(other.token, slug, body="x").status
    out["get_after_put"] = api.get_article(slug, t0).status
    out["other_del"] = api.delete_article(other.token, slug).status
    out["get_after_del"] = api.get_article(slug, t0).status
    out["me_t0_after"] = api.current_user(t0).status
    lg = api.login(u.email, u.password)
    t1 = lg.json()["user"]["token"]
    out["api_login_same_token"] = t1 == t0
    out["me_t0_after_api_login"] = api.current_user(t0).status
    ctx = browser.new_context(base_url=settings.ui_url)
    page = ctx.new_page()
    LoginPage(page).open().sign_in(u.email, u.password)
    page.wait_for_timeout(3000)
    st = ctx.storage_state()
    out["ls_keys"] = [i["name"] for o in st["origins"] for i in o["localStorage"]]
    out["cookies"] = [c["name"] for c in st["cookies"]]
    out["me_t0_after_ui_login"] = api.current_user(t0).status
    out["me_t1_after_ui_login"] = api.current_user(t1).status
    out["create_t0_after_ui"] = api.create_article(t0, new_article()).status
    print("DIAG " + json.dumps(out))
    ctx.close()
